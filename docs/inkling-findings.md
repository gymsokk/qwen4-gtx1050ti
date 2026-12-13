# Inkling 2 Mini on the GTX 1050 Ti

[Thinking Machines Lab’s Inkling 2 Mini](https://huggingface.co/strata-engine/Inkling-2-Mini-Strata) is a **26.4B-parameter MoE** with 3.4B active parameters per token, or 5.4B counting repeated computation. The model card describes a looped transformer whose middle layers run three times. The native Strata packs are **SQ-10 (10.47 GB), SQ-15 (14.35 GB), and SQ-20 (19.35 GB)**. Those are file sizes, not minimum VRAM requirements. Only SQ-10 was tested locally; the 4 GiB card depends on system RAM and hybrid execution.

## Local results

Dedicated `strata-inkling` CUDA12 engine 0.1.73 ran on the GTX 1050 Ti. The 16K exact baseline pinned about 8.60 GB of host experts and selected copying cold experts to the GPU for computation. Explicit 0.50 GiB requested expert budget placed **143 resident experts**; this count is not a measured routing hit rate.

| 16K native SQ-10 profile | Mean short decode | One simple Pi coding fixture |
|---|---:|---:|
| Exact, no resident experts | 4.13 tok/s | Pass, 90 s |
| Exact, 143 resident experts | 4.80 tok/s | Pass, 97 s |
| Turbo-max, 143 resident experts | 5.30 tok/s | Pass, 80 s |

Turbo-max skips some expert reads and changes answers; one passing fixture is not quality equivalence. Direct DSpark increased decode on the tested code prompt (4.18 → 5.28 tok/s), but slowed the tested chat prompt. Its higher synthetic result did not generalize. DFlash2 did not activate on the tested build because the required Q8 unembed screen was not active. Neither is a default recommendation.

A roughly 12.7K-input test exercised long-request handling, but the identifier also appeared in the prompt prefix. **It does not establish isolated middle-of-context recall.** In later Pi testing the Inkling profile passed an unfamiliar-repo task in 182 s but timed out on both harder tasks at 300 s; the guided patch independently passed after the timeout, without a completed handoff. The local Ollama IQ2_XXS variant decoded at 6.81–7.26 tok/s on capped prompts but returned no visible answer in that comparison and made no tools calls on the matched Pi fixture. Different quantization, templates and adapters prevent a runtime-only conclusion.

**Upstream comparison, not a local measurement:** the Strata model card reports **24.6 decode tok/s** for SQ-10 hybrid on a GTX 1080 Ti with **11 GB VRAM**. That is not a speed expectation for the GTX 1050 Ti.

## Reproduce the exact 16K baseline

Use [pinned SQ-10](https://huggingface.co/strata-engine/Inkling-2-Mini-Strata/tree/5623ceb47d7a01db827460ce1c23e7818a75661b), file `Inkling-2-Mini-SQ-10.strata` (SHA-256 `ac4d452ad03e4930abd9d46f9c5eec22b2f75a1da45a1e49bd24ccd58b065934`). Stop other local GPU workloads. Verify installed help and the dedicated CUDA12 engine:

```bash
: "${INKLING_MODEL:?Set the path to the verified SQ-10 file}"
strata launch --model-path "$INKLING_MODEL" --family inkling-2-mini --model sq-10 \
  --context 16384 --vision off --parallel 1 --backend nvidia --draft off \
  --set draft=off --set vram-experts-gb=0 --tune skip \
  --access local --port 8080 --no-tui --yes
curl -fsS http://127.0.0.1:8080/v1/models
# Stop before switching runtimes:
strata runtime stop --profile launch-sq-10-16k
```

For the resident experiment set `vram-experts-gb=0.50` and verify actual placement in the engine load log, not the monitor bar. For a separate approximation experiment add `--turbo-max`; verify actual tail skipping in the log and repeat coding checks before keeping it. Explicitly reset overrides for later exact-run comparisons. Use `inkling-2-mini-sq-10` and the verified 16K window in an isolated Pi provider. Native SQ-10 is a working alternative for bounded tasks, not the speed or reliability winner in these local comparisons.
