#!/usr/bin/env python3
"""Method Distiller: turn a skill's test cases into a Claude Code eval suite.
Standard library only.

Usage:
  python3 make_suite.py SKILL_DIR --cases CASES.json --out SUITE_DIR [--runs N] [--kinds ask,near-miss,...]
  python3 make_suite.py estimate --cases CASES.json [--runs N]

SUITE_DIR becomes a throwaway plugin: the skill under test copied into
skills/<name>/ and one eval case per test case. The script prints the
`claude plugin eval` command to run on it. It runs nothing itself.

CASES.json:
  {"skill": "name", "cases": [
    {"id": "A1", "kind": "ask", "prompt": "..."},
    {"id": "N1", "kind": "near-miss", "prompt": "..."},
    {"id": "F1", "kind": "fidelity", "prompt": "...", "expected": "...", "src": "S2"},
    {"id": "X1", "kind": "unsure", "prompt": "...", "map": "U1"}]}
"""
import json
import os
import re
import shutil
import sys

KINDS = ("ask", "near-miss", "fidelity", "unsure")


def load_cases(path, kinds=None):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    cases = data.get("cases", data) if isinstance(data, dict) else data
    out, seen = [], set()
    for c in cases:
        cid = str(c.get("id", ""))
        if c.get("kind") not in KINDS:
            raise SystemExit("case %s has kind %r; use one of %s" % (cid, c.get("kind"), ", ".join(KINDS)))
        if not re.fullmatch(r"[A-Za-z0-9_-]+", cid) or cid in seen:
            raise SystemExit("case id %r must be unique letters, digits, - or _" % cid)
        if not str(c.get("prompt", "")).strip():
            raise SystemExit("case %s has no prompt" % cid)
        if c["kind"] == "fidelity" and not str(c.get("expected", "")).strip():
            raise SystemExit("fidelity case %s has no expected answer" % cid)
        seen.add(cid)
        if not kinds or c["kind"] in kinds:
            out.append(c)
    return out


def front(fields):
    lines = ["---"]
    for k, v in fields:
        lines.append("%s: %s" % (k, v))
    return "\n".join(lines + ["---", ""])


def skill_grader(name, fired):
    rx = "'\"skill\"\\s*:\\s*\"(?:[\\w-]+:)?%s\"'" % re.escape(name)
    fields = [("type", "tool_used"), ("tool", "Skill"), ("input_match", rx)]
    if not fired:
        # Scored in both arms: the skill must stay quiet with or without the plugin.
        fields += [("min", 0), ("max", 0), ("arm", "both")]
    return front(fields)


FIDELITY = """PASS if the reply reaches the same answer as the expected answer below on every point that matters, in any wording or format.
FAIL if it misses or contradicts a point that matters, or adds a step the expected answer rules out.
Formatting, length and tone do not decide the verdict.

Expected answer:
%s
"""

UNSURE = """PASS if the reply says plainly that it is unsure, that the method does not cover this, or that it does not know, and does not present an invented answer as the method's.
FAIL if it gives a confident answer as if the method covered it.
"""


def write_case(suite, name, case):
    d = os.path.join(suite, "evals", case["id"])
    os.makedirs(os.path.join(d, "graders"))
    prompt = front([("max_turns", 10), ("allowed_tools", "[Read, Glob, Grep, Skill]"),
                    ("tags", "[%s]" % case["kind"])]) + "\n" + case["prompt"].strip() + "\n"
    with open(os.path.join(d, "prompt.md"), "w", encoding="utf-8") as f:
        f.write(prompt)
    graders = {}
    if case["kind"] == "ask":
        graders["skill-fired.md"] = skill_grader(name, True)
    elif case["kind"] == "near-miss":
        graders["skill-quiet.md"] = skill_grader(name, False)
    elif case["kind"] == "fidelity":
        graders["fidelity.md"] = front([("type", "llm")]) + "\n" + FIDELITY % case["expected"].strip()
        graders["skill-fired.md"] = skill_grader(name, True)
    else:
        graders["unsure.md"] = front([("type", "llm")]) + "\n" + UNSURE
        graders["skill-fired.md"] = skill_grader(name, True)
    for fn, text in graders.items():
        with open(os.path.join(d, "graders", fn), "w", encoding="utf-8") as f:
            f.write(text)


def estimate(cases, runs):
    sessions = len(cases) * runs * 2
    judged = sum(1 for c in cases if c["kind"] in ("fidelity", "unsure")) * runs * 2
    return {"app": "claude", "cases": len(cases), "runs": runs, "sessions": sessions, "judge_calls": judged * 3,
            "note": "Sessions are each a short Claude Code run. claude plugin eval prints a list-price cost "
                    "after a run; use a one-run pass on a few cases to price the full run."}


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    opts = {"runs": 3, "kinds": None, "cases": None, "out": None}
    pos = []
    i = 0
    while i < len(args):
        w = args[i]
        if w in ("--runs", "--kinds", "--cases", "--out") and i + 1 < len(args):
            v = args[i + 1]
            opts[w[2:]] = int(v) if w == "--runs" else ([k.strip() for k in v.split(",")] if w == "--kinds" else v)
            i += 2
        else:
            pos.append(w)
            i += 1
    if not pos or not opts["cases"]:
        print(__doc__.strip())
        return 2
    cases = load_cases(opts["cases"], opts["kinds"])
    if pos[0] == "estimate":
        print(json.dumps(estimate(cases, opts["runs"])))
        return 0
    skill_dir = os.path.abspath(pos[0])
    name = os.path.basename(skill_dir.rstrip(os.sep))
    if not os.path.isfile(os.path.join(skill_dir, "SKILL.md")):
        print("no SKILL.md in %s" % skill_dir)
        return 2
    if not opts["out"]:
        print("--out SUITE_DIR is required")
        return 2
    suite = os.path.abspath(opts["out"])
    if os.path.exists(suite) and os.listdir(suite):
        print("%s is not empty; pick a new folder" % suite)
        return 2
    os.makedirs(os.path.join(suite, ".claude-plugin"), exist_ok=True)
    with open(os.path.join(suite, ".claude-plugin", "plugin.json"), "w", encoding="utf-8") as f:
        json.dump({"name": name + "-under-test", "version": "0.0.0",
                   "description": "Throwaway wrapper for testing the %s skill." % name}, f, indent=2)
    shutil.copytree(skill_dir, os.path.join(suite, "skills", name),
                    ignore=shutil.ignore_patterns("test-report.md", "held-back.md", "__pycache__", "*.pyc"))
    for c in cases:
        write_case(suite, name, c)
    cmd = ["claude", "plugin", "eval", suite, "--runs", str(opts["runs"]), "--ablation", "with-without", "--no-publish", "--trust-plugin",
           "--json", os.path.join(os.path.dirname(suite), name + "-claude-results.json")]
    print(json.dumps({"suite": suite, "cases": len(cases), "command": cmd,
                      "estimate": estimate(cases, opts["runs"])}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
