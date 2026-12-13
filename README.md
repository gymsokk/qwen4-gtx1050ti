# Qwen4 on a GTX 1050 Ti

A reproducibility note on running Qwen4-35B-A3B locally as a coding assistant on a 4 GiB Pascal GPU with Strata. The model fits the system through hybrid execution, not by loading 35B parameters into VRAM. The best tested starting point for bounded Pi tasks was **32K context, Q4 KV, five CPU workers, prefill 256, 1024 MiB VRAM reserve, MTP off**.

The configuration averaged about **15.95 tok/s** in a historical short decode benchmark. It retrieved an exact identifier from **31,531 uncached input tokens** in a later direct API run at **184.2 prefill tok/s**. A separate long generation run decoded about **11.9 tok/s** and hit its 640-token cap. These are different measurements, not one uniform speed claim.

## Authorship and the coordination experiment

Local Qwen4 also planned and coordinated these publication drafts through Herdr/Pi. A **cloud GPT-6.2-sol worker wrote the initial public files**; a later **GPT-6 Astra cloud review** checked claims and added this disclosure. The operator retains publication approval. This was not an all-local writing or evaluation process.

In one 15m 37s task, Qwen produced 25 assistant responses and attempted 38 tool calls. It delivered a scoped assignment and reviewed the handoff, but needed a role correction, hit two output limits, and continued after a recorded compaction. These are an assisted case study, not a general success rate. See [authorship, exact statistics, and failures](docs/authorship-and-coordination.md).

## Other models on the same GPU

- [Bonsai 2 9B and Bonsai 2.5 27B](docs/bonsai-findings.md): 9B with MTP was the fastest tested Bonsai setup for bounded coding; 27B hybrid was much slower. Qwen4 remained the persistent local choice on the small mixed suite.
- [Inkling 2 Mini SQ-10](docs/inkling-findings.md): verified hybrid Strata setup at 16K, with 4.13–5.30 tok/s mean short decode depending on placement and routing. It passed a simple Pi fixture but timed out on two harder tasks.

## Qwen4 documentation

- [Hardware and software](docs/hardware-setup.md)
- [Optimization findings and methodology](docs/optimization-findings.md)
- [Pi integration and known issues](docs/known-issues.md)
- [Launch and benchmark commands](scripts/README.md)

This repo contains curated measurements and commands, not model weights, raw sessions, or a production-ready installer.
