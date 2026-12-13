# Hardware and software

- Dell G5 5587, Intel Core i5-8300H (four physical cores, eight logical threads), 32 GiB installed RAM.
- NVIDIA GTX 1050 Ti, Pascal SM 6.1, 4 GiB VRAM; Ubuntu 24.04 and NVIDIA driver 580.196.07.
- [Strata](https://github.com/Niko1221/Strata) CLI 0.2.29; CUDA12 engine 0.1.77 at the initial inventory and 0.1.79 at final verification. Do not assume the launcher pins the engine version or that every historical measurement used the same build.
- [Qwen4-35B-A3B GGUF](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF), `UD-Q4_K_XL`. The two original shards include the PLE table; retain both. Prepared runtime assets require extra disk space beyond the original download.
- Pi 1.10.0 in later checks. Local API only. Run one GPU inference workload at a time.

Five workers used logical CPU IDs `1,2,3,5,6`, plus the host thread. Check topology with `lscpu -e=CPU,CORE,SOCKET,ONLINE` before copying this placement. Six logical CPUs are not six physical cores.
