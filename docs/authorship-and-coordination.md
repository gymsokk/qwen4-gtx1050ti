# Who made this, and how the local coordinator performed

## Authorship disclosure

The model discussed here also coordinated the first draft of this repository and its companion GymSokk blog post. The operator assigned local **Qwen4-35B-A3B UD-Q4_K_XL**, served by Strata through Pi, as lead. It wrote the publication plan, delegated implementation, monitored the worker, read the delivered documents, performed a narrow sensitive-path scan, and wrote a completion handoff.

The initial public Markdown, blog HTML, desktop shortcut JavaScript, and icon were **written by a cloud-backed GPT-6.2-sol Pi worker through OpenRouter**, coordinated through Herdr. They were not all written by local Qwen. A subsequent **GPT-6 Astra cloud review** checked the drafts against the experiment ledger and session records, added this disclosure and statistics, and corrected overstatements. The human operator requested the work and retains publication approval. Earlier inference experiments and their evaluation were not all conducted by the local coordinator.

This is a local-lead/cloud-worker case study, not a fully local workflow or an independent evaluation authored solely by humans. Cloud-written implementation must not be counted as local coding performance.

## One observed publication task

Window: **2026-12-13 14:21:58.620–14:37:35.563 UTC**, from the operator's publication request through Qwen's final handoff. Greetings and the later cloud review are excluded. Statistics were computed from persisted Pi JSONL events, not estimated from the terminal footer.

| Measure | Observed |
|---|---:|
| End-to-end elapsed time (including worker/wait time) | 15 min 36.943 s |
| Local assistant response records | 25 |
| Tool-call attempts | 38: 26 bash, 10 read, 2 write |
| Tool-result records marked as errors | 2: one output-truncated call rejected before execution; one 60-second wait timeout |
| Responses ending at output limit | 2 (including the rejected call) |
| Persisted compaction entries | 1 |
| Local response usage: uncached input / output / cache read | 32,431 / 7,827 / 298,820 tokens |
| Separately recorded compaction usage: input / output | 11,002 / 936 tokens |
| Combined recorded usage, including compaction | 351,016 tokens, including 8,763 output tokens |
| Worker assignments delivered | 1 scoped implementation assignment |
| Role-correction messages received | 1, relaying operator clarification |

Usage is cumulative across requests: repeated cached context is counted again. It is not unique text, context-window size, or a throughput measurement. Compaction usage is separate from the 25 assistant records. Cloud-worker tokens and subsequent review are excluded. Zero configured local API cost is not zero electricity or hardware cost. Raw sessions are withheld because they contain private workspace information; these are reviewer-derived aggregates, not a public raw-log audit. The content-free aggregation method is included in `scripts/summarize-coordination.py`: run `python3 scripts/summarize-coordination.py /path/to/private-session.jsonl`. Its default UTC bounds select this task; the script prints only counts and usage, not conversation content. The role correction and assignment counts were reviewed manually.

## What worked, and what did not

- **Planning and handoff worked after correction.** Qwen produced a plan and a bounded assignment with ownership and publication limits, received a worker handoff, read the public documents, and returned an operator summary. No commit, push, or visibility change was made in this task.
- **Identity handling failed initially.** Qwen identified its own terminal as the worker. The record does not show a successfully delivered self-assignment. A worker message explicitly clarified the roles before the successful delegation.
- **Output budgeting interrupted progress.** Two consecutive responses ended with `length`; the first attempted an incomplete bash call that Pi refused to execute, and the second emitted only a tool-call marker. A compaction entry followed, then the clarification and resumed work. This does not establish reliable autonomous recovery without help.
- **Compaction occurred, but retention was not scored.** Unlike the earlier controlled automatic-compaction probe, this session contains a persisted compaction event. Its trigger and retention of every requirement were not independently tested. One event does not qualify automatic compaction for unattended projects.
- **Review was limited.** Qwen read the documents and scanned selected path/name patterns. It did not independently rerun the worker's structural checks, exercise the website in a browser, or reproduce the benchmarks. Its “all clean” and “all work complete” wording exceeded that evidence. Neither those checks nor this review constitute a security audit.

**Assessment:** a useful assisted coordination demonstration, with identifiable local contributions and delivered drafts. It is not proof of a reliable autonomous project lead, a general success rate, or local implementation capability. It supports bounded local coordination with explicit identities, independent verification, and human publication approval.
