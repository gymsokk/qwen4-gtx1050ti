# Qwen4 on a GTX 1050 Ti

A reproducibility note on running Qwen4-35B-A3B locally as a coding assistant on a 4 GiB Pascal GPU with Strata. The model fits the system through hybrid execution, not by loading 35B parameters into VRAM. The best tested starting point for bounded Pi tasks was **32K context, Q4 KV, five CPU workers, prefill 256, 1024 MiB VRAM reserve, MTP off**.

The configuration averaged about **15.95 tok/s** in a historical short decode benchmark. It retrieved an exact identifier from **31,531 uncached input tokens** in a later direct API run at **184.2 prefill tok/s**. A separate long generation run decoded about **11.9 tok/s** and hit its 640-token cap. These are different measurements, not one uniform speed claim.

## Authorship and the coordination experiment

Local Qwen4 also planned and coordinated these publication drafts through Herdr/Pi. A **cloud GPT-6.2-sol worker wrote the initial public files**; a later **GPT-6 Astra cloud review** checked claims and added this disclosure. The operator retains publication approval. This was not an all-local writing or evaluation process.

In one 15m 37s task, Qwen produced 25 assistant responses and attempted 38 tool calls. It delivered a scoped assignment and reviewed the handoff, but needed a role correction, hit two output limits, and continued after a recorded compaction. These are an assisted case study, not a general success rate. See [authorship, exact statistics, and failures](docs/authorship-and-coordination.md).

## Results on the same 4 GiB GPU

Tests ran on a GTX 1050 Ti (Pascal SM 6.1), an i5-8300H, and 32 GiB of system RAM. **Decode** is output generation speed; **prefill** is input processing speed. Wall times below measure individual requests or Pi tasks, not model startup. Most short decode probes used capped outputs, and the models did not all run identical prompts or templates. Read each group as a comparison of tested configurations, not a universal speed or quality ranking.

### Qwen4 35B-A3B — Strata CUDA12, UD-Q4_K_XL weights

All rows used 32K context, prefill 256, and MTP off. KV format is separate from weight quantization.

| KV / workers / reserve | Historical short decode | ~31.5K-token retrieval | ~25.6K prompt + generation | Min. sampled free VRAM |
|---|---:|---:|---|---:|
| Q4 / 5 / **1024 MiB** | **15.95 tok/s** | **172.42 s**, 184.2 prefill tok/s | 193.24 s, ~11.9 decode tok/s, 640-token cap | 94 MiB |
| Q4 / 5 / 512 MiB | 15.90 tok/s | 193.13 s | 193.11 s, 574 output tokens, natural stop | 42 MiB |
| INT8 / 5 / 1024 MiB | — | 193.77 s, 163.2 prefill tok/s | 208.42 s, 576 output tokens, natural stop | — |
| Q4 / 3 / 1024 MiB | — | 172.47 s | 192.59 s, 640-token cap | 94 MiB |

All four retrievals returned the exact identifier. The larger reserve gave more headroom and faster retrieval than 512 MiB, without a meaningful short-decode penalty. Three and five workers were effectively tied in one long comparison. A historical 2K MTP run reached 18.4 tok/s, but longer MTP attempts hit allocation limits. [Full methodology and Pi limitations](docs/optimization-findings.md).

### Bonsai — PrismML llama.cpp, CUDA12.4

The 9B tests used **PQ2_0 weights with an integrated Q8_0 MTP head**; target KV precision is listed separately. The 9B offloaded all 34 layers and its KV cache to the GPU, while retaining about 258 MiB of CPU-mapped model data.

| Profile | Short decode | Practical result |
|---|---:|---|
| 9B, 16K FP16 KV, MTP off | ~27 tok/s | Pi arithmetic and two-file tasks passed in 31 s and 52 s |
| 9B, 16K FP16 KV, MTP depth 2 | **44.6–53.3 tok/s** | Same tasks passed in **23 s and 33 s**; 229/299 drafts accepted across three capped prompts, paired visible outputs identical |
| 9B, 32K FP16 KV, MTP off | — | Exact 28,614-token recall; 150.2 prefill tok/s, 191.19 s, 744 MiB min. free |
| 9B, 32K FP16 KV, MTP on | — | Same exact recall in 207.20 s; 238 MiB min. free |
| 9B, 32K Q8 KV, MTP on | — | Same exact recall in 210.10 s; 600 MiB min. free |
| 27B, 4K Q2_0, 28/65 GPU layers, MTP off | 2.73 tok/s mean | Same GGUF averaged 2.59 tok/s in Ollama |
| 27B, 4K PTQ1_0, 28/66 or 34/66 GPU layers, MTP off | 2.06 / 2.32 tok/s mean | Lower memory use at matched layer count, but slower than Q2_0 at 28 layers |
| 27B, 4K PTQ1_0, 28/66 GPU layers, MTP on | 1.96 tok/s mean | Slower than matched MTP-off run despite 223/310 accepted drafts |

**Use 16K MTP for bounded coding and 32K without MTP for prompt-heavy work.** Q8 KV recovers headroom if 32K drafting is needed, but did not improve retrieval time. The 32K tests verified API recall, not Pi at 32K. [Artifact pins, flags and trade-offs](docs/bonsai-findings.md).

### Inkling 2 Mini — native Strata SQ-10, CUDA12

| 16K FP8 KV profile | Mean short decode | Simple Pi coding task |
|---|---:|---:|
| Exact, no resident experts | 4.13 tok/s | Pass, 90 s |
| Exact, 143 resident experts (0.50 GiB requested) | 4.80 tok/s | Pass, 97 s |
| Turbo-max, 143 resident experts | 5.30 tok/s | Pass, 80 s |

Turbo-max changes expert routing and can change answers. Direct DSpark helped one code prompt (4.18 → 5.28 tok/s) but slowed a chat prompt; DFlash2 did not activate. The Ollama IQ2_XXS control decoded at 6.81–7.26 tok/s but produced no visible answer on its capped prompts and did not make tool calls on the matched Pi task. The native long-request fixture exposed its identifier in the prefix, so it is **not** a valid isolated middle-of-context recall test. [Full findings and launch options](docs/inkling-findings.md).

### Actual Pi work: initial mixed suite

| Profile | Unfamiliar repository | Regression debugging | Guided implementation |
|---|---:|---:|---|
| **Qwen4 32K Q4** | **Pass, 55 s** | Pass, 158 s | Pass, 97 s |
| Bonsai 9B 16K MTP | Pass, 75 s | **Pass, 87 s** | Code passed, 87 s; wrote an extra file |
| Bonsai 9B 32K exact | Pass, 101 s | Pass, 106 s | Code passed, 140 s; wrote an extra file |
| Inkling SQ-10 16K exact, 143 residents | Pass, 182 s | Timeout at 300 s, no patch | Timeout at 300 s; saved code passed, no completed handoff |

One trial per profile and task; candidate edits were independently checked. The debug and guided patches were rescored from saved edits after the first verifier invocation rejected harness-created Git metadata. The original file-scope deviations and timeouts still count. **Keep Qwen4 loaded for mixed work on this evidence; use Bonsai 9B 16K MTP for scoped coding batches where its speed helps.** Raw decode did not predict which profile finished an unfamiliar-repository task fastest.

## Qwen4 documentation

- [Hardware and software](docs/hardware-setup.md)
- [Optimization findings and methodology](docs/optimization-findings.md)
- [Pi integration and known issues](docs/known-issues.md)
- [Launch and benchmark commands](scripts/README.md)
- [Point your agent here: step-by-step replication guide](POINT_YOUR_AGENT_HERE.md)

This repo contains curated measurements and commands, not model weights, raw sessions, or a production-ready installer.
