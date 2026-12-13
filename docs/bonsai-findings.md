# Bonsai on the GTX 1050 Ti

**Bonsai 2 9B at 16K with MTP was the fastest tested Bonsai profile for bounded coding.** It was not selected over Qwen4 as the persistent general-purpose model. The tested 9B artifact was **PQ2_0 with an integrated Q8_0 MTP head**, not Q4_K_M. The 27B model was Bonsai **2.5** 27B, evaluated separately.

## Measured results

| Profile | Evidence |
|---|---|
| 9B, 16K FP16 KV, MTP off | About 27 decode tok/s on three capped prompts; Pi arithmetic task passed in 31 s and a two-file task in 52 s. |
| 9B, 16K FP16 KV, MTP depth 2 | 44.6–53.3 decode tok/s; 229/299 drafts accepted across three matched capped prompts, with byte-identical paired visible replies. The same Pi tasks passed in 23 s and 33 s. |
| 9B, 32K FP16 KV, MTP off | Exact recall from 28,614 uncached tokens at 150.2 prefill tok/s, 191.19 s wall, 744 MiB minimum sampled free VRAM. |
| 9B, 32K Q8 KV with MTP | Same exact recall in 210.10 s; 600 MiB minimum free versus 238 MiB with FP16 KV and MTP. No 32K Pi qualification. |
| 27B, 4K Q2_0, 28/65 GPU layers | Mean 2.73 decode tok/s versus about 2.59 in Ollama on the same GGUF. Compact PTQ1_0 was slower in the tested layouts, and matched 27B PTQ1_0 MTP did not improve mean decode. |

All 34 layers and the KV cache of the verified 9B profiles were offloaded to GPU, with about 258 MiB of model data still CPU-mapped. Drafting improved the two bounded coding fixtures but slowed long prefill. On a later unfamiliar-repository fixture, frozen Qwen4 finished in 55 s versus 75 s for 16K Bonsai MTP; Bonsai was faster on a separate debugging fixture (87 vs. 158 s). These small samples favor scoped routing over a global model ranking.

## Reproduce or adapt

Use the [PrismML llama.cpp CUDA12.4 release `prism-b12368-cefef7c`](https://github.com/PrismML-Eng/llama.cpp/releases/tag/prism-b12368-cefef7c) and [Bonsai 2 9B GGUF](https://huggingface.co/prism-ml/Ternary-Bonsai-2-9B-gguf/tree/82265ccc78ddaac4700286a35e9badcc32376dd9), file `Ternary-Bonsai-2-9B-PQ2_0-MTP-Q8_0.gguf` (SHA-256 `c79fcdfaf6b7bf47089b50dadcfd11f9ce7d3e96adf3bbefde7912e5ef69e22b`). Use the extracted binary with its CUDA libraries available. Stop other GPU workloads first. The following uses the tested server flags; provide paths appropriate to your installation.

```bash
: "${PRISM_SERVER:?Set the path to the Prism llama-server binary}"
: "${BONSAI_9B_GGUF:?Set the path to the verified 9B GGUF}"
"$PRISM_SERVER" --model "$BONSAI_9B_GGUF" --alias bonsai-2-9b \
  --host 127.0.0.1 --port 8081 --ctx-size 16384 --parallel 1 \
  --threads 4 --threads-batch 4 --fit off --gpu-layers 99 --flash-attn auto \
  --batch-size 256 --ubatch-size 128 --no-webui \
  --spec-type draft-mtp --spec-draft-n-max 2 --spec-draft-n-min 0 --spec-draft-p-min 0
```

For long prompt-heavy work, use `--ctx-size 32768` and omit the speculative flags. For the optional 32K MTP profile, add `--cache-type-k q8_0 --cache-type-v q8_0` to the drafted launch. Check startup logs for `34/34` layers offloaded, actual KV format, and `draft-mtp` only when requested. Use a fresh Pi session with `openai-completions`, model ID `bonsai-2-9b`, the actual context, and localhost `/v1`; verify a tool task independently. Stop the foreground server with Ctrl+C before switching. For the 27B control, use the [Q2_0 GGUF](https://huggingface.co/prism-ml/Ternary-Bonsai-2.5-27B-GGUF), 4096 context, 28 GPU layers, and omit drafting. It is a comparison profile, not the recommended Pi setup.
