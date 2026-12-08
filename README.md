# Creativity from prior knowledge: evidence framework, illustrative cases and study materials

Companion materials for an evidence framework on how creative contributions are attributed when people solve problems with generative AI. The framework separates what can be claimed about a product, about observable contributions in a session, about prior exposure, and about the process that generated a solution.

The repository has three parts.

| Folder | Contents |
|---|---|
| `illustrative_cases/` | Two exact fair-bit sampling constructions and their exhaustive verification |
| `framework/` | The framework's tables in machine-readable form |
| `study_materials/` | Scripted stimuli, response form and scoring script for the contribution-trace study |

Only the Python 3 standard library is required.

## Illustrative cases

Two constructions show how much can be verified about a product while its origin stays open.

- **Case A, uniform.** Draw a value uniformly from `{0, …, n−1}` from fair coin flips, keeping the unused part of a rejected draw instead of restarting.
- **Case B, weighted.** Draw index `i` with probability `w_i / W` by walking a binary tree generated level by level from the residues `2^k w_i mod W`. The number of unresolved nodes at depth `k ≥ 1` is

  ```
  m_k = (1/W) · Σ_i (2^k w_i mod W) ≤ s − 1
  ```

  where `s ≥ 2` is the number of positive weights.

```bash
python3 illustrative_cases/verify.py
```

The script feeds every bit string of length 12 to each sampler and compares integer counts, with no statistical tolerance:

- Case A, `n = 1 … 32` (131,072 executions): each value receives exactly `⌊4096/n⌋` strings and `4096 mod n` strings remain unfinished.
- Case B, seven weight vectors: index `i` receives exactly `⌊4096·w_i/W⌋` strings.
- The width identity and the bound `m_k ≤ s − 1` are recomputed from the weights alone for random weight vectors at depths 1 to 24 (7,128 comparisons).

Results are written to `illustrative_cases/verification_results.json`.

These checks establish properties of the two procedures. They say nothing about how the procedures were first obtained, and they are not evidence of independent discovery.

## Framework tables

- `framework/novelty_reference_classes.csv`: four reference classes for a novelty claim and the evidence each requires.
- `framework/evidence_levels.csv`: what artifact assessment, behavioral transfer, causal intervention and provenance records support, and what each leaves open.
- `framework/hypotheses.csv`: five behavioral hypotheses, each with a manipulation and a disconfirming outcome.

## Study materials: evaluating a contribution trace

The study holds the final solution fixed and varies what evaluators can see about how it was produced.

| Factor | Levels |
|---|---|
| Task | uniform, weighted |
| Originator of the key construction | user, assistant |
| Cosmetic activity by the user | low (1 edit), high (6 edits) |
| Display | aggregate activity summary, step-level record |

```bash
python3 study_materials/generate_records.py      # writes records/R01.md … R16.md and conditions.csv
python3 study_materials/score_responses.py --selftest
python3 study_materials/score_responses.py responses.csv
```

- `records/` holds the 16 scripted session records. They are stimuli written for the study, not logs of real sessions.
- `conditions.csv` lists the condition of each record and whether the record shown resolves each question. The originator is resolvable only in the step-level display. Independent discovery is not resolvable in any record, because no record documents earlier exposure.
- `response_form.md` defines the evaluator questions and the columns of `responses.csv`. Each factual question offers an explicit `unresolved` answer.
- `score_responses.py` reports, per display, originator accuracy, unsupported definite answers, unresolved answers, and the effect of cosmetic activity on idea credit.

The repository contains no participant data. The hypotheses and the study remain to be tested.

## Citation

Hamam, H. (2026). *Creativity from prior knowledge: evidence framework, illustrative cases and study materials* (v1.0.0). Zenodo. https://doi.org/10.5281/zenodo.24988771

See also `CITATION.cff`.

## License

MIT. See `LICENSE`.
