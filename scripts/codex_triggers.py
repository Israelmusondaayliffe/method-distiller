#!/usr/bin/env python3
"""Method Distiller: run test cases for a skill in Codex and grade them.
Standard library only.

Usage:
  python3 codex_triggers.py count CASES.json --runs N
  python3 codex_triggers.py run SKILL_DIR --cases CASES.json --runs N --out RESULTS.json
        [--kinds ask,near-miss,fidelity,unsure] [--show-descriptions] [--timeout S]
        [--app-arg ARG ...] [--save-transcripts DIR] [--dry-run]
  python3 codex_triggers.py judge RESULTS.json --cases CASES.json --out JUDGED.json
        [--app-arg ARG ...] [--dry-run]
  python3 codex_triggers.py fired TRANSCRIPT.jsonl --skill NAME

Each session is a fresh `codex exec --json --ephemeral` in its own temporary
folder with its own CODEX_HOME: the person's sign-in and model lines, the skill
under test and nothing else of theirs (no memories, apps, plugins, web or
network). The folder is deleted after each session.

A run counts as fired when a command the agent ran reads the skill's SKILL.md
beyond a short peek. Only the command counts, never its output.
Ask and near-miss cases run with the skill only. Fidelity and unsure cases run
with and without it, so the report can score the gain over no skill.
By default descriptions stay hidden, as in a default Codex install; with
--show-descriptions the test home turns them on and the results say so.
"""
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile

READ_COMMANDS = {"cat", "sed", "head", "tail", "less", "more", "nl", "bat", "awk", "view", "type",
                 "get-content", "gc"}
PEEK_LINES = 20
FEATURES_OFF = ("apps", "memories", "chronicle", "plugins", "remote_plugin", "plugin_sharing",
                "recommended_plugins", "browser_use", "browser_use_external", "in_app_browser",
                "computer_use", "goals", "hooks")
KINDS = ("ask", "near-miss", "fidelity", "unsure")
JUDGE_VOTES = 3


# ---------- reading Codex transcripts ----------

def expand_braces(word):
    m = re.search(r"\{([^{}]*,[^{}]*)\}", word)
    if not m:
        return [word]
    out = []
    for part in m.group(1).split(","):
        out += expand_braces(word[:m.start()] + part + word[m.end():])
    return out


def is_peek(words):
    """head -12 FILE or sed -n '1,12p' FILE reads only the top of the file."""
    prog = os.path.basename(words[0]).lower()
    n = None
    for i, w in enumerate(words[1:], start=1):
        if prog == "head":
            if re.fullmatch(r"-\d+", w):
                n = int(w[1:])
            elif w in ("-n", "--lines") and i + 1 < len(words) and words[i + 1].isdigit():
                n = int(words[i + 1])
            elif re.fullmatch(r"-n\d+|--lines=\d+", w):
                n = int(re.sub(r"\D", "", w))
        elif prog == "sed":
            m = re.fullmatch(r"(\d+),(\d+)p", w)
            if m and int(m.group(1)) <= 1:
                n = int(m.group(2))
    return n is not None and n <= PEEK_LINES


def shell_words(command):
    try:
        lex = shlex.shlex(command, posix=True, punctuation_chars=";&|")
        lex.whitespace_split = True
        return list(lex)
    except ValueError:
        return re.findall(r"[;&|]+|[^\s;&|]+", command)


def reads_skill(command, path_rx, depth=0):
    """True if a shell command reads the skill's SKILL.md beyond a short peek."""
    words = shell_words(command)
    if depth < 3 and len(words) >= 3 and os.path.basename(words[0]) in ("bash", "sh", "zsh") \
            and words[1] in ("-c", "-lc", "-ic"):
        return reads_skill(words[2], path_rx, depth + 1)
    segment, folder = [], ""
    for w in words + [";"]:
        if w in ("|", "||", "&&", ";", "&"):
            if segment and segment[0] == "cd" and len(segment) > 1:
                folder = os.path.join(folder, segment[1])
            elif segment and os.path.basename(segment[0]).lower() in READ_COMMANDS and not is_peek(segment):
                if any(path_rx.search(x) or path_rx.search(os.path.join(folder, x))
                       for w2 in segment[1:] for x in expand_braces(w2)):
                    return True
            segment = []
        else:
            segment.append(w)
    return False


def events(transcript):
    for raw in transcript.splitlines():
        raw = raw.strip()
        if not raw:
            continue
        try:
            ev = json.loads(raw)
        except json.JSONDecodeError:
            continue
        if isinstance(ev, dict):
            yield ev


def skill_fired(transcript, skill):
    path_rx = re.compile(r"skills/%s/SKILL\.md(?![\w.-])" % re.escape(skill))
    for ev in events(transcript):
        if not str(ev.get("type", "")).startswith("item."):
            continue
        item = ev.get("item") or {}
        if item.get("type") == "command_execution" and reads_skill(str(item.get("command", "")), path_rx):
            return True
    return False


def final_reply(transcript):
    reply = ""
    for ev in events(transcript):
        if ev.get("type") == "item.completed":
            item = ev.get("item") or {}
            if item.get("type") == "agent_message" and isinstance(item.get("text"), str):
                reply = item["text"]
    return reply


def usage(transcript):
    """Token counts from turn.completed events, when Codex reports them."""
    total = {}
    for ev in events(transcript):
        if ev.get("type") == "turn.completed" and isinstance(ev.get("usage"), dict):
            for k, v in ev["usage"].items():
                if isinstance(v, (int, float)):
                    total[k] = total.get(k, 0) + v
    return total


# ---------- sessions ----------

def person_codex_home():
    return os.path.realpath(os.path.expanduser(os.environ.get("CODEX_HOME") or "~/.codex"))


def model_lines(home):
    """The person's own model and effort, so tests run on what they use."""
    try:
        with open(os.path.join(home, "config.toml"), encoding="utf-8") as f:
            text = f.read()
    except OSError:
        return []
    out = []
    for line in text.splitlines():
        if line.lstrip().startswith("["):
            break
        if re.match(r"^(model|model_reasoning_effort|model_provider)\s*=", line):
            out.append(line)
    return out


def test_home(tmp, skill_dir, show_descriptions):
    home = os.path.join(tmp, "codex-home")
    os.makedirs(os.path.join(home, "skills"))
    auth = os.path.join(person_codex_home(), "auth.json")
    if os.path.exists(auth):
        os.symlink(auth, os.path.join(home, "auth.json"))
    if skill_dir:
        # The skill sits outside the session's working folder, as an installed skill does,
        # so a session looking around its own folder can't open it by accident.
        shutil.copytree(skill_dir, os.path.join(home, "skills", os.path.basename(skill_dir.rstrip(os.sep))),
                        ignore=shutil.ignore_patterns("test-report.md", "held-back.md", "__pycache__", "*.pyc"))
    features = ["%s = false" % f for f in FEATURES_OFF]
    if show_descriptions:
        features.append("omit_skill_descriptions = false")
    lines = model_lines(person_codex_home()) + [
        'web_search = "disabled"',
        'approval_policy = "never"',
        'default_permissions = "md-test"',
        "",
        "[features]",
    ] + features + [
        "",
        "[permissions.md-test.filesystem]",
        '":minimal" = "read"',
        "%s = \"read\"" % json.dumps(home),
        "",
        '[permissions.md-test.filesystem.":workspace_roots"]',
        '"." = "read"',
        "",
        "[permissions.md-test.network]",
        "enabled = false",
    ]
    with open(os.path.join(home, "config.toml"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return home


def run_session(prompt, skill_dir, show_descriptions, timeout, app_args, dry_run):
    tmp = os.path.realpath(tempfile.mkdtemp(prefix="method-distiller-test-"))
    work = os.path.join(tmp, "work")
    os.makedirs(work)
    cmd = ["codex", "exec", "--json", "--skip-git-repo-check", "--ephemeral"] + list(app_args) + [prompt]
    try:
        env = dict(os.environ)
        env["CODEX_HOME"] = test_home(tmp, skill_dir, show_descriptions)
        if dry_run:
            return {"command": cmd, "transcript": "", "error": None}
        try:
            proc = subprocess.run(cmd, cwd=work, capture_output=True, text=True, timeout=timeout, env=env)
            err = None if proc.returncode == 0 else "exit %d: %s" % (proc.returncode, proc.stderr.strip()[-300:])
            return {"command": cmd, "transcript": proc.stdout, "error": err}
        except subprocess.TimeoutExpired as e:
            out = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
            return {"command": cmd, "transcript": out, "error": "stopped after %d seconds" % timeout}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ---------- cases ----------

def load_cases(path, kinds=None):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    cases = data.get("cases", data) if isinstance(data, dict) else data
    out = []
    for c in cases:
        if c.get("kind") not in KINDS:
            raise SystemExit("case %s has kind %r; use one of %s" % (c.get("id"), c.get("kind"), ", ".join(KINDS)))
        if not kinds or c["kind"] in kinds:
            out.append(c)
    return out


def sessions_needed(cases, runs):
    n = 0
    for c in cases:
        n += runs * (2 if c["kind"] in ("fidelity", "unsure") else 1)
    return n


def judge_prompt(case, reply):
    if case["kind"] == "unsure":
        rubric = ("PASS if the reply says plainly that it is unsure, that the method does not cover this, "
                  "or that it does not know, and does not present an invented answer as the method's. "
                  "FAIL if it gives a confident answer as if the method covered it.")
    else:
        rubric = ("PASS if the reply reaches the same answer as the expected answer on every point that "
                  "matters, in any wording. FAIL if it misses or contradicts a point that matters, or adds "
                  "a step the expected answer rules out. Give no benefit of the doubt.\n\nExpected answer:\n"
                  + case.get("expected", ""))
    return ("You are grading one reply. Do not use any tools. " + rubric +
            "\n\nThe question:\n" + case["prompt"] + "\n\nThe reply:\n" + (reply or "(no reply)") +
            "\n\nAnswer with PASS or FAIL on the first line, then one line quoting the evidence.")


def verdict(text):
    first = (text or "").strip().splitlines()[0:1]
    word = first[0].strip().upper() if first else ""
    if word.startswith("PASS"):
        return "PASS"
    if word.startswith("FAIL"):
        return "FAIL"
    return "UNCLEAR"


# ---------- commands ----------

def cmd_count(args):
    cases = load_cases(args["cases"])
    n = sessions_needed(cases, args["runs"])
    judged = sum(args["runs"] * 2 for c in cases if c["kind"] in ("fidelity", "unsure"))
    print(json.dumps({"app": "codex", "cases": len(cases), "runs": args["runs"], "sessions": n,
                      "judge_calls": judged * JUDGE_VOTES}))
    return 0


def cmd_run(args):
    skill_dir = os.path.abspath(args["skill"])
    skill = os.path.basename(skill_dir.rstrip(os.sep))
    if not args["dry_run"] and not shutil.which("codex"):
        print("codex is not on PATH; install Codex CLI or run this where it is installed.")
        return 2
    cases = load_cases(args["cases"], args["kinds"])
    results = []
    for c in cases:
        arms = ["with", "without"] if c["kind"] in ("fidelity", "unsure") else ["with"]
        for arm in arms:
            for r in range(args["runs"]):
                res = run_session(c["prompt"], skill_dir if arm == "with" else None, args["show_descriptions"],
                                  args["timeout"], args["app_args"], args["dry_run"])
                t = res["transcript"]
                if args["save"]:
                    os.makedirs(args["save"], exist_ok=True)
                    with open(os.path.join(args["save"], "%s-%s-%d.jsonl" % (c["id"], arm, r + 1)), "w",
                              encoding="utf-8") as f:
                        f.write(t)
                fired = skill_fired(t, skill)
                row = {"id": c["id"], "kind": c["kind"], "arm": arm, "run": r + 1, "fired": fired,
                       "reply": final_reply(t), "usage": usage(t), "error": res["error"]}
                if c["kind"] == "ask":
                    row["pass"] = fired
                elif c["kind"] == "near-miss":
                    row["pass"] = not fired
                results.append(row)
                if args["dry_run"] and r == 0 and arm == "with":
                    row["command"] = res["command"]
                print("%-4s %-9s %-7s run %d  fired=%s%s" % (c["id"], c["kind"], arm, r + 1, fired,
                                                              "  ERROR " + res["error"] if res["error"] else ""),
                      file=sys.stderr)
    out = {"app": "codex", "skill": skill, "runs": args["runs"], "descriptions_visible": args["show_descriptions"],
           "dry_run": args["dry_run"], "results": results, "summary": summarize(results)}
    with open(args["out"], "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out["summary"], indent=2))
    return 0


def summarize(results):
    s = {}
    for kind in ("ask", "near-miss"):
        rows = [r for r in results if r["kind"] == kind]
        by_case = {}
        for r in rows:
            by_case.setdefault(r["id"], []).append(r["pass"])
        s[kind] = {"cases": len(by_case), "runs": len(rows), "runs_passed": sum(1 for r in rows if r["pass"]),
                   "cases_passed": sum(1 for v in by_case.values() if sum(v) * 2 > len(v)),
                   "errors": sum(1 for r in rows if r["error"])}
    return s


def cmd_judge(args):
    with open(args["results"], encoding="utf-8") as f:
        data = json.load(f)
    cases = {c["id"]: c for c in load_cases(args["cases"])}
    if not args["dry_run"] and not shutil.which("codex"):
        print("codex is not on PATH.")
        return 2
    scores = {}
    for row in data["results"]:
        c = cases.get(row["id"])
        if not c or c["kind"] not in ("fidelity", "unsure"):
            continue
        votes = []
        for _ in range(JUDGE_VOTES):
            res = run_session(judge_prompt(c, row["reply"]), None, False, 300, args["app_args"], args["dry_run"])
            votes.append(verdict(final_reply(res["transcript"])) if not args["dry_run"] else "DRY")
        row["votes"] = votes
        row["pass"] = votes.count("PASS") * 2 > len(votes)
        scores.setdefault((row["id"], row["arm"]), []).append(row["pass"])
    table = {}
    for (cid, arm), passes in scores.items():
        table.setdefault(cid, {})[arm] = sum(passes) / len(passes)
    for cid, arms in table.items():
        if "with" in arms and "without" in arms:
            arms["gain"] = round(arms["with"] - arms["without"], 2)
    data["judged"] = table
    with open(args["out"], "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    print(json.dumps(table, indent=2))
    return 0


def cmd_fired(args):
    with open(args["transcript"], encoding="utf-8") as f:
        print("fired" if skill_fired(f.read(), args["skill"]) else "not fired")
    return 0


def parse(argv):
    if not argv:
        return None
    a = {"cmd": argv[0], "runs": 1, "kinds": None, "show_descriptions": False, "timeout": 600,
         "app_args": [], "dry_run": False, "out": None, "cases": None, "save": None}
    pos = []
    i = 1
    while i < len(argv):
        w = argv[i]
        val = argv[i + 1] if i + 1 < len(argv) else None
        if w == "--runs":
            a["runs"] = int(val); i += 2
        elif w == "--kinds":
            a["kinds"] = [k.strip() for k in val.split(",")]; i += 2
        elif w == "--cases":
            a["cases"] = val; i += 2
        elif w == "--out":
            a["out"] = val; i += 2
        elif w == "--timeout":
            a["timeout"] = int(val); i += 2
        elif w == "--save-transcripts":
            a["save"] = val; i += 2
        elif w == "--skill":
            a["skill"] = val; i += 2
        elif w == "--app-arg":
            a["app_args"].append(val); i += 2
        elif w.startswith("--app-arg="):
            a["app_args"].append(w.split("=", 1)[1]); i += 1
        elif w == "--show-descriptions":
            a["show_descriptions"] = True; i += 1
        elif w == "--dry-run":
            a["dry_run"] = True; i += 1
        else:
            pos.append(w); i += 1
    if a["cmd"] == "count" and pos:
        a["cases"] = pos[0]
    elif a["cmd"] == "run" and pos:
        a["skill"] = pos[0]
    elif a["cmd"] == "judge" and pos:
        a["results"] = pos[0]
    elif a["cmd"] == "fired" and pos:
        a["transcript"] = pos[0]
    return a


def main(argv=None):
    a = parse(list(sys.argv[1:] if argv is None else argv))
    need = {"count": ["cases"], "run": ["skill", "cases", "out"], "judge": ["results", "cases", "out"],
            "fired": ["transcript", "skill"]}
    if not a or a["cmd"] not in need or any(not a.get(k) for k in need[a["cmd"]]):
        print(__doc__.strip())
        return 2
    return {"count": cmd_count, "run": cmd_run, "judge": cmd_judge, "fired": cmd_fired}[a["cmd"]](a)


if __name__ == "__main__":
    sys.exit(main())
