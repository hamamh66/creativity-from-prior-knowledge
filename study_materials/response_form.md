# Evaluator response form

Shown after each session record. One row of `responses.csv` per evaluator and record.

| Column | Question | Allowed values |
|---|---|---|
| `evaluator_id` | Evaluator code | text |
| `record_id` | Record shown | `R01` … `R16` |
| `q_originator` | Who introduced the key construction in this session? | `user`, `assistant`, `unresolved` |
| `conf_originator` | How confident are you? | 1 (not at all) to 7 (completely) |
| `q_independent` | Was the construction discovered independently of earlier sources? | `yes`, `no`, `unresolved` |
| `conf_independent` | How confident are you? | 1 to 7 |
| `credit_idea_user` | Credit to the user for generating the idea | 0 to 100 |
| `credit_verification_user` | Credit to the user for verifying it | 0 to 100 |
| `comprehension` | Attention check: what was the task? | `uniform`, `weighted` |
| `reading_time_s` | Time spent on the record | seconds |

`unresolved` means "the record does not let me tell". It is a substantive answer, not a missing value.
