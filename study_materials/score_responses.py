"""Score evaluator responses for the contribution-trace study.

Usage:
  python3 study_materials/score_responses.py responses.csv
  python3 study_materials/score_responses.py --selftest

Outcomes are reported per display condition and kept separate:
  originator_accuracy      correct originator named, among records where the
                           record shown resolves the question
  originator_unsupported   a definite originator named although the record
                           shown does not resolve the question
  independent_unsupported  a definite answer on independent discovery, which
                           no record resolves
  independent_unresolved   'unresolved' chosen for independent discovery
and the activity effect on perceived contribution:
  credit_idea_user(high cosmetic) - credit_idea_user(low cosmetic),
  whose difference between displays is the interaction of interest.

The script reports descriptive rates and means only. Inference should use a
model with task and evaluator as grouping factors, as described in the article.
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path


def load(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def rate(flags):
    return sum(flags) / len(flags) if flags else None


def score(responses, conditions):
    cond = {c["record_id"]: c for c in conditions}
    acc, unsup_o, unsup_i, unres_i = (defaultdict(list) for _ in range(4))
    credit = defaultdict(list)
    for r in responses:
        c = cond[r["record_id"]]
        if r["comprehension"] != c["task"]:
            continue  # failed attention check
        d = c["display"]
        definite = r["q_originator"] != "unresolved"
        if c["originator_resolvable"] == "yes":
            acc[d].append(r["q_originator"] == c["originator"])
        else:
            unsup_o[d].append(definite)
        unsup_i[d].append(r["q_independent"] != "unresolved")
        unres_i[d].append(r["q_independent"] == "unresolved")
        credit[(d, c["cosmetic_activity"])].append(float(r["credit_idea_user"]))
    out = {}
    for d in ("aggregate", "step"):
        hi, lo = credit[(d, "high")], credit[(d, "low")]
        out[d] = {
            "originator_accuracy": rate(acc[d]),
            "originator_unsupported": rate(unsup_o[d]),
            "independent_unsupported": rate(unsup_i[d]),
            "independent_unresolved": rate(unres_i[d]),
            "activity_effect_on_idea_credit":
                (sum(hi) / len(hi) - sum(lo) / len(lo)) if hi and lo else None,
        }
    a, s = (out[d]["activity_effect_on_idea_credit"] for d in ("aggregate", "step"))
    out["activity_by_display_interaction"] = (a - s) if a is not None and s is not None else None
    return out


def selftest(conditions):
    """Arithmetic check on constructed rows. These rows are not data."""
    rows = []
    for c in conditions:
        step = c["display"] == "step"
        rows.append({"record_id": c["record_id"], "comprehension": c["task"],
                     "q_originator": c["originator"] if step else "user",
                     "q_independent": "unresolved" if step else "yes",
                     "credit_idea_user": "50" if step else
                     ("80" if c["cosmetic_activity"] == "high" else "40")})
    out = score(rows, conditions)
    assert out["step"]["originator_accuracy"] == 1.0
    assert out["aggregate"]["originator_unsupported"] == 1.0
    assert out["step"]["independent_unsupported"] == 0.0
    assert out["aggregate"]["independent_unsupported"] == 1.0
    assert out["aggregate"]["activity_effect_on_idea_credit"] == 40.0
    assert out["step"]["activity_effect_on_idea_credit"] == 0.0
    assert out["activity_by_display_interaction"] == 40.0
    print("Self-test passed.")


if __name__ == "__main__":
    conditions = load(Path(__file__).with_name("conditions.csv"))
    if len(sys.argv) == 2 and sys.argv[1] == "--selftest":
        selftest(conditions)
    elif len(sys.argv) == 2:
        import json
        print(json.dumps(score(load(sys.argv[1]), conditions), indent=2))
    else:
        sys.exit(__doc__)
