# Reproduce the baseline

Install Strata from its upstream release and obtain both `UD-Q4_K_XL` shards. Set `QWEN_MODEL_DIR` to the directory containing them, check `strata launch --help`, and run the following from a shell. This is for the tested Linux/CUDA12 shape; confirm compatibility before copying to another host.

```bash
: "${QWEN_MODEL_DIR:?Set QWEN_MODEL_DIR to the shard directory}"
STRATA_HC_Q8=0 STRATA_MTP_KEEP=0 strata launch \
  --model-path "$QWEN_MODEL_DIR" --model ud-q4_k_xl --family qwen4-35b-a3b \
  --context 32768 --kv q4_0 --vision off --parallel 1 --mtp off --drafting off \
  --effort off --tune skip --set prefill=256 --set vram-reserve-mib=1024 \
  --set STRATA_HC_Q8=0 --set STRATA_MTP_KEEP=0 --set lookup-max-t=0 \
  --set pool-workers=5 --set pool-cores=1,2,3,5,6 \
  --access local --port 8080 --yes --no-tui
curl -fsS http://127.0.0.1:8080/v1/models
strata monitor --url http://127.0.0.1:8080
# Stop before starting another local GPU workload:
strata runtime stop --profile launch-ud-q4_k_xl-32k
```

Inspect the runtime log for actual engine version, context, KV format, placement, and worker arguments. `nvidia-smi` can sample memory separately. Request one completion at a time via `/v1/chat/completions`; use fixed prompts, output caps, and temperature, and retain cache counts, stop reason, exact answer, and wall time. For retrieval, insert a unique identifier only in the middle record, never in the prefix or question, and reserve space for the output. Log actual token counts rather than assuming tokenizer equivalence.

Pi: use an isolated agent directory with an `openai-completions` provider pointing at `http://127.0.0.1:8080/v1`. Register `qwen4-35b-a3b-ud-q4_k_xl` with `contextWindow: 32768`, `maxTokens: 4096`, and text input. A non-secret placeholder is sufficient for an unauthenticated loopback server; do not expose it to a network. Start a fresh Pi session after changing provider settings.
