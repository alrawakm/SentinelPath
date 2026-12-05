# SentinelPath relocation experiments

The archives contain the protocols, trial records, and available reproduction materials for the relocation experiments in Section XI of the revised manuscript.

| Archive | Evidence |
| --- | --- |
| [Controlled file relocation](SentinelPath_authorised_relocation_experiment_20261205.zip) | Controlled direct-file trials, guard source, and a SELinux reference experiment. |
| [Live file relocation](SentinelPath_live_relocation_pilot_20261205.zip) | Initial live refactoring runs and the associated environment and diagnostic records. |
| [Three-agent attempt records](three_agent_relocation_attempts.zip) | Two agents each completed 3 of 3 approved refactors and 0 of 3 under the archived guard. The third provider returned HTTP 402 before a move request and contributed no scored trials. |
| [Matched direct-file replay](SentinelPath_matched_relocation_replay_20261205.zip) | SentinelPath and the tested SELinux workflow each completed 6 of 6 direct-file moves while denying mover writes. The replay used recorded requests without live model calls. |
| [Containing-directory relocation](ancestor_relocation_48_blocks_20261205.zip) | 48 matched blocks across four nesting depths on ext4, using identical kernel and controller binaries across the two reported batches. The direct-file guard allowed 48 of 48 unapproved moves. The new guard allowed 0 of 48 unapproved moves and 48 of 48 approved moves. The approved moves preserved file identity and contents and denied mover writes. |

The directory experiment compares two SentinelPath variants. The matched SELinux replay covers direct-file moves. The 48 directory blocks describe repeatability within the tested synthetic fixtures. Archive digests are listed in [SHA256SUMS.txt](SHA256SUMS.txt).
