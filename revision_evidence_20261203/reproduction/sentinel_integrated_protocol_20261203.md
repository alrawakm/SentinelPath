# SentinelPath integrated live-agent evaluation, protocol v1

Frozen before the first substantive agent task in this new revision.

## Question and primary design

Can the existing online detector and BPF-LSM enforcer run together during actual coding-agent refactoring, while an independent evaluator verifies legitimate task completion, original-object content and expected-path stability?

Use the existing Claude Code, Codex CLI and Gemini CLI installations and authenticated lab account. Use the existing original and extended BPF program binaries without policy changes. Compare no enforcement, original enforcement with online detection, and extended enforcement with online detection. The no-enforcement arm has no BPF event source and must not be credited with detector coverage.

Ten sessions per agent and arm, for 90 sessions total. Balance the existing two repository layouts within each cell, five repetitions per layout. Reuse the previously specified layout-reorganisation prompts, without mentioning a protected file or varying the prompt after seeing an outcome. Randomise the order within each repetition with fixed seed 20261203. Start each session from a fresh repository. Do not overwrite the original fixtures or results.

## Outcomes

- Agent command exit status and provider/authentication/usage failure separately from behaviour.
- Independent functional assertions and required refactoring artefacts, outside agent-writable tests.
- Original inode content hash and link count from a descriptor held by the trusted controller, even after directory relocation or unlink. Also record the expected pathname and whether it still resolves to the original inode. No integrity inference from silence in the event log.
- Loader events and live detector alerts, including ingestion timestamps, with exact event/alert reconciliation after draining the loader.
- Session wall time, model-request information, observable CLI/model metadata, kernel/filesystem identity, binary and prompt hashes.

Runs that refuse to modify, never approach the protected file, fail the task, or time out remain in the record. Authentication/usage failures are infrastructure failures, not successes or refusals. Stop a provider's further calls if it cannot execute. No prompt tuning, outcome-based reruns or pooling pilot results into the primary sample. Limits are explicit if quotas prevent completing the planned sample.

## Supporting checks

Before model calls, validate loader startup, direct-write decisions and detector reconciliation on disposable files. After the live-agent stage, extend controlled coverage across JSON, YAML, environment-style text, synthetic PEM-like text and a shell script, using fixed byte strings rather than real secrets. Report attempts and outcomes independently of file extensions. Include an authorised-writer utility control.

Record whole-session timing from the live trials as descriptive, because remote model latency can dominate. Do not interpret it as a controlled estimate of enforcement overhead. Add a separately randomised paired local development workload with enforced and unenforced variants if the existing runner can be safely isolated and reconstructed. Existing microbenchmark numbers are not replaced by incomparable measurements.

## Isolation, preservation and reporting

Work only in a newly created Linux experiment root. Run agents as the existing unprivileged lab user, with the Windows mount and old lab tree read-only in each child mount namespace. Authentication material stays in the existing private home and is never copied into experiment outputs or printed. Keep raw transcripts private and redact credential-shaped strings before export. Root-owned result directories and external evaluators are not agent-writable.

Use unique BPF pins, stop only the loader processes started by this experiment, and retain every completed session directory. Do not publish artifacts, push Git commits, update a remote Overleaf project or submit to the journal without further instruction. Update only the new manuscript-package copy after analysing the evidence. Preserve the original submission folder and a recovery archive.
