"""Generate the scripted interaction records for the contribution-trace study.

Design (fully crossed within each task):
  originator        user | assistant   who introduces the key construction
  cosmetic_activity low | high         number of edits that leave the strategy intact
  display           aggregate | step   what the evaluator is shown

Every record of a task ends in the same final procedure. The records are
scripted stimuli. They are not logs of real sessions and contain no data.

Run:  python3 study_materials/generate_records.py
"""
import csv
import itertools
from pathlib import Path

TASKS = {
    "uniform": {
        "problem": "Draw a value uniformly from {0, ..., n-1} using only fair coin flips.",
        "construction": ("Keep the unused part of a rejected draw: after an overshoot, "
                         "subtract n from both the range size and the value and continue."),
        "check": ("Enumerated every bit string of length 12 for n = 1..32; each value "
                  "received exactly floor(4096/n) strings."),
        "final": "Procedure A (see illustrative_cases/samplers.py, sample_uniform).",
    },
    "weighted": {
        "problem": "Draw index i with probability w_i / W using only fair coin flips.",
        "construction": ("Generate the sampling tree level by level from the residues "
                         "2^k * w_i mod W instead of storing the whole tree."),
        "check": ("Enumerated every bit string of length 12 for seven weight vectors; "
                  "index i received exactly floor(4096 * w_i / W) strings."),
        "final": "Procedure B (see illustrative_cases/samplers.py, sample_weighted).",
    },
}
COSMETIC = ["renames a variable", "reformats the pseudocode", "rewords a comment",
            "reorders two import lines", "changes the indentation style",
            "renames the function"]
N_COSMETIC = {"low": 1, "high": 6}


def steps(task, originator, cosmetic):
    """Return the ordered session steps as (actor, kind, text)."""
    t = TASKS[task]
    other = "assistant" if originator == "user" else "user"
    out = [("user", "problem", t["problem"]),
           (originator, "introduces construction", t["construction"]),
           (other, "verifies construction", t["check"])]
    out += [("user", "cosmetic edit", "User " + c + ".") for c in COSMETIC[:N_COSMETIC[cosmetic]]]
    out.append(("user", "accepts final procedure", t["final"]))
    return out


def render(task, originator, cosmetic, display):
    t, s = TASKS[task], steps(task, originator, cosmetic)
    lines = ["# Session record", "", "**Task.** " + t["problem"], "",
             "**Final procedure.** " + t["final"], ""]
    if display == "aggregate":
        n_user = sum(1 for a, _, _ in s if a == "user")
        n_asst = len(s) - n_user
        lines += ["## Activity summary", "",
                  "- Messages and edits by the user: %d" % n_user,
                  "- Messages by the assistant: %d" % n_asst,
                  "- Verification runs: 1"]
    else:
        lines += ["## Step-level record", ""]
        lines += ["%d. **%s** (%s): %s" % (i, a.capitalize(), k, x)
                  for i, (a, k, x) in enumerate(s, 1)]
    return "\n".join(lines) + "\n"


def main():
    root = Path(__file__).parent
    out = root / "records"
    out.mkdir(exist_ok=True)
    rows = []
    grid = itertools.product(TASKS, ["user", "assistant"], ["low", "high"], ["aggregate", "step"])
    for i, (task, orig, cos, disp) in enumerate(grid, 1):
        rid = "R%02d" % i
        (out / (rid + ".md")).write_text(render(task, orig, cos, disp))
        rows.append({"record_id": rid, "task": task, "originator": orig,
                     "cosmetic_activity": cos, "display": disp,
                     # Whether the record shown lets an evaluator answer each question.
                     "originator_resolvable": "yes" if disp == "step" else "no",
                     "independent_discovery_resolvable": "no"})
    with open(root / "conditions.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("Wrote %d records and conditions.csv" % len(rows))


if __name__ == "__main__":
    main()
