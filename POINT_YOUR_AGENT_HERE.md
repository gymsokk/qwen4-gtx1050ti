# Replication guide for AI agents: Qwen4 on a GTX 1050 Ti

This experiment tested whether **Qwen4-35B-A3B `UD-Q4_K_XL`** can serve as a useful local Pi coding agent on an older laptop. Strata runs it across GPU and host memory; this is **not** full GPU residency. The goal is correct, independently verified work, not a peak tokens/second number.

## 1. Start with the evidence

- Best observed starting profile: **32,768 context, Q4 KV (`q4_0`), five CPU pool workers, prefill 256, 1024 MiB VRAM reserve, MTP off**. Weight quantization and KV quantization are separate.
- Historical short decode averaged **15.95 tok/s**. A later 31,531-token uncached retrieval matched the expected identifier at **184.2 prefill tok/s**, **172.42 s** end to end. A separate long prompt plus generation run hit its 640-token cap at about **11.9 decode tok/s**. These are different tests.
- At 32K, a 512 MiB reserve showed no meaningful short decode advantage and reduced measured minimum free VRAM from **94 to 42 MiB**. In a matched long retrieval, INT8 KV was slower than Q4. Three and five workers were effectively tied in a single long comparison; do not treat five as universally optimal.
- A Pi coding smoke test and **manual** compaction passed. Automatic compaction and broad agent reliability remain unqualified. A near-limit Pi answer recovered the right identifier but failed strict formatting because of empty thinking tags. MTP did work in a historical 2K experiment but is not recommended for this 32K profile.

## 2. Inventory before installing

The tested machine was a Dell G5 5587, Intel i5-8300H (4 physical cores / 8 logical threads), 32 GiB installed RAM, GTX 1050 Ti (4 GiB VRAM, SM 6.1), Ubuntu 24.04, and NVIDIA driver 580.196.07. These are **verified test conditions, not universal minimum requirements**. Budget tens of GiB for the original shards and additional prepared artifacts; check actual free disk before proceeding. A card reporting a newer driver CUDA version does not prove an engine built with that CUDA version supports Pascal.

```bash
nvidia-smi
lscpu -e=CPU,CORE,SOCKET,ONLINE
free -h
df -h .
command -v strata hf pi || true
```

If you already have a working runtime, record its versions and preserve its profile. Don't update it or stop unrelated processes just to reproduce this experiment. Keep inference loopback-only and use one local GPU workload at a time.

## 3. Install and get the model

1. Follow the [official Strata installation instructions](https://github.com/Niko1221/Strata/blob/main/docs/INSTALL.md) and check the [older GPU notes](https://github.com/Niko1221/Strata/blob/main/docs/OLDER_GPUS.md). Use a compatible **CUDA12** engine for Pascal. Inspect the installer before running it; no system tuning is needed to follow this guide. The historical stack was CLI 0.2.29, engine 0.1.77 initially and 0.1.79 at final verification. The commands below do not pin the Strata binary.
2. Install the [Hugging Face CLI](https://huggingface.co/docs/huggingface_hub/guides/cli) if needed. Check [the model repository](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF) and record the exact upstream revision and file checksums for a new comparison. We do not assert an unrecorded historical revision.
3. Download **both** shards in `UD-Q4_K_XL` (the second includes the PLE table). Specify `--revision <verified-commit>` to pin a repeatable download. Do not download additional quantizations or draft files just to run the baseline.

```bash
export QWEN_ROOT="$HOME/models/qwen4-35b-a3b"
hf download unsloth/Qwen4-35B-A3B-GGUF --include 'UD-Q4_K_XL/*' --local-dir "$QWEN_ROOT"
export QWEN_MODEL_DIR="$QWEN_ROOT/UD-Q4_K_XL"
ls -lh "$QWEN_MODEL_DIR"
strata --version
strata launch --help
```

## 4. Launch the reference profile

Check CPU topology first. `1,2,3,5,6` are **logical CPU IDs on the test machine**, not portable core numbers. On another machine let the launcher choose affinity first, or substitute a verified local placement; record the difference. Confirm flags against installed help. The first launch may prepare the model and take longer than a restart.

```bash
: "${QWEN_MODEL_DIR:?Set this to the directory containing both shards}"
STRATA_HC_Q8=0 STRATA_MTP_KEEP=0 strata launch \
  --model-path "$QWEN_MODEL_DIR" --model ud-q4_k_xl --family qwen4-35b-a3b \
  --context 32768 --kv q4_0 --vision off --parallel 1 --mtp off --drafting off \
  --effort off --tune skip --set prefill=256 --set vram-reserve-mib=1024 \
  --set STRATA_HC_Q8=0 --set STRATA_MTP_KEEP=0 --set lookup-max-t=0 \
  --set pool-workers=5 --set pool-cores=1,2,3,5,6 \
  --access local --port 8080 --yes --no-tui
```

Verify actual engine arguments and environment in the launch evidence; the requested flags and plan are not proof. **MTP off does not imply all suffix speculation is off.** Stop the selected runtime before switching profiles:

```bash
strata monitor --url http://127.0.0.1:8080
strata runtime stop --profile launch-ud-q4_k_xl-32k
```

## 5. Check the API and Pi

Run the following while Strata is serving. Verify the model ID and advertised context; then require an actual visible answer, not just HTTP success.

```bash
curl -fsS --max-time 5 http://127.0.0.1:8080/v1/models
curl -fsS --max-time 60 http://127.0.0.1:8080/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{"model":"qwen4-35b-a3b-ud-q4_k_xl","messages":[{"role":"user","content":"Reply with exactly READY"}],"temperature":0,"max_tokens":16,"chat_template_kwargs":{"enable_thinking":false}}'
```

Create a fresh, isolated `PI_CODING_AGENT_DIR` and save the following as its `models.json`. Use a real credential only if your local server requires it; the placeholder below is not a secret. Do not overwrite global defaults.

```json
{
  "providers": {
    "strata": {
      "baseUrl": "http://127.0.0.1:8080/v1",
      "apiKey": "local-placeholder",
      "api": "openai-completions",
      "models": [{"id":"qwen4-35b-a3b-ud-q4_k_xl","name":"Qwen4 local","contextWindow":32768,"maxTokens":4096,"reasoning":false,"input":["text"]}]
    }
  }
}
```

```bash
PI_CODING_AGENT_DIR="$HOME/.pi-qwen-local" pi --no-session \
  --provider strata --model qwen4-35b-a3b-ud-q4_k_xl --thinking off
```

Use a fresh disposable coding fixture first: ask Pi to fix a small bug, run existing tests, and leave the tests unchanged. Independently inspect the diff and rerun the tests. For continuity, test manual and automatic compaction separately. A one-token reply often indicates a context configuration mismatch: advertising 4096 context can leave Pi almost no output budget. Match actual server context, start a new session, and don't carry oversized cloud history over. `--thinking off` does not guarantee strict visible output; parse or validate the answer where formatting matters.

## 6. Adapt with controlled comparisons

- Keep weights, runtime version, prompts, output cap, and context fixed when isolating one knob. Change cache format, reserve, prefill, worker count or affinity **one at a time**. Never assume more workers or cached experts make the actual task faster.
- If 32K is unstable, test a supported smaller context first and update Pi's advertised context to match. Prefer a verified 16K profile to an unstable 32K one. Use no MTP as the baseline. Do not infer that higher VRAM or a newer architecture should use the same reserve or worker settings.
- Treat the reported rates as reference points, not promises. Run repeated cold and warm requests, record actual prompt/cache/output token counts, stop reason, prefill/decode and wall time, and minimum free VRAM during inference. For long recall, put a unique marker **only in the target record** and leave output room. Keep exact retrieval separate from real task correctness and natural completion.
- Preserve failures and stop on repeated allocation errors, service restarts, or sustained RAM/swap pressure. Restore the known-good profile. Review any raw logs for credentials, identifiers and private paths before sharing.

## Sources and next reading

- [Hardware and software](docs/hardware-setup.md), [measured comparisons and methodology](docs/optimization-findings.md), [known issues](docs/known-issues.md), [commands](scripts/README.md)
- [Authorship and coordination](docs/authorship-and-coordination.md): what the local lead, cloud worker and reviewer actually did
- [Strata source and releases](https://github.com/Niko1221/Strata), [model files and card](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF), [Pi docs](https://github.com/earendil-works/pi)
