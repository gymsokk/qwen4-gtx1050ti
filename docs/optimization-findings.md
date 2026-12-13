# Optimization findings

## 32K comparisons

| Setting | Near-limit retrieval | Long prompt plus generation | Minimum sampled free VRAM |
|---|---:|---:|---:|
| Q4 KV, five workers, 512 MiB reserve | 193.13 s | 193.11 s, 574 generated, natural stop | 42 MiB |
| Q4 KV, five workers, 1024 MiB reserve | 172.42 s | 193.24 s, 640 generated, cap | 94 MiB |
| INT8 KV, five workers, 1024 MiB reserve | 193.77 s | 208.42 s, 576 generated, natural stop | Not tabulated here |
| Q4 KV, three workers, 1024 MiB reserve | 172.47 s | 192.59 s, 640 generated, cap | 94 MiB |

Each near-limit request used about 31.5K uncached input tokens and recovered the expected identifier. The long-generation requests used roughly 25.6K uncached input tokens. Unique prefixes avoided measured cache reuse and shifted prompt sizes by a few tokens. The 1024 MiB Q4 run processed its retrieval prompt at 184.2 tok/s; matched INT8 measured 163.2 tok/s. Comparing natural and capped answers does not isolate decode speed or answer quality. Three and five workers were effectively tied in the single matched long comparison.

In separate historical short decode testing, reserve 1024 averaged 15.95 tok/s and reserve 512 averaged 15.90 tok/s. The latter loaded 63 cached experts but did not show a short-decode advantage. Prefer 1024 for the observed headroom and retrieval latency. These are small, sequential comparisons, not a global optimization or a statistical quality ranking.

MTP reached 18.4 tok/s in one historical 2K run but longer attempts ran into allocation limits. It is disabled in the 32K recommendation. MTP off does not imply zero suffix speculation. Model weights were kept fixed during the Q4/INT8 KV comparison.

## Agent evidence

Both 32K Q4 and INT8 passed one matched arithmetic coding smoke test. Q4 passed session continuation and a manual compaction probe that preserved one critical fact. A Pi request at 28,334 uncached input tokens recovered the identifier but also exposed `<think></think>` markup, failing exact-output formatting. Direct API retrieval does not prove long-session coding reliability.
