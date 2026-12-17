#!/usr/bin/env python3
"""Method Distiller's own checks. Standard library only, no model, no network.

  python3 tests/run_checks.py

Uses the five-whys fixture, broken copies of it made in a temporary folder,
and a fake `codex` on PATH that prints the JSON events the real one prints.
"""
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "scripts")
GOOD = os.path.join(ROOT, "tests", "fixtures", "five-whys")
sys.path.insert(0, SCRIPTS)
sys.dont_write_bytecode = True

import check_shape  # noqa: E402
import check_sources  # noqa: E402
import codex_triggers  # noqa: E402
import make_suite  # noqa: E402

FAILS = []


def ok(cond, name):
    print(("pass  " if cond else "FAIL  ") + name)
    if not cond:
        FAILS.append(name)


def errors(problems):
    return [p for p in problems if p["level"] == "error"]


def broken(tmp, name, change):
    d = os.path.join(tmp, name, "five-whys")
    shutil.copytree(GOOD, d)
    change(d)
    return d


def edit(path, old, new):
    with open(path, encoding="utf-8") as f:
        s = f.read()
    assert old in s, old
    with open(path, "w", encoding="utf-8") as f:
        f.write(s.replace(old, new))


def run_shape(d, hand=False):
    args = [d, "--json"] + (["--hand-written"] if hand else [])
    out = subprocess.run([sys.executable, os.path.join(SCRIPTS, "check_shape.py")] + args,
                         capture_output=True, text=True)
    return out.returncode, json.loads(out.stdout)


def shape_checks(tmp):
    code, res = run_shape(GOOD)
    ok(code == 0 and res["errors"] == 0, "shape: good fixture passes")
    for name, change, want in [
        ("extra-field", lambda d: edit(os.path.join(d, "SKILL.md"), "name: five-whys\n",
                                       "name: five-whys\nallowed-tools: Read\n"), "only one app"),
        ("held-back", lambda d: open(os.path.join(d, "references", "held-back.md"), "w").write("x"), "held-back"),
        ("wrong-name", lambda d: edit(os.path.join(d, "SKILL.md"), "name: five-whys", "name: five-why"), "folder"),
        ("no-not-covered", lambda d: edit(os.path.join(d, "SKILL.md"), "## Not covered", "## Limits"), "Not covered"),
        ("no-map", lambda d: os.remove(os.path.join(d, "references", "map.md")), "map.md"),
    ]:
        code, res = run_shape(broken(tmp, name, change))
        msgs = " ".join(p["message"] + p["where"] for p in res["problems"] if p["level"] == "error")
        ok(code == 1 and want.lower() in msgs.lower(), "shape: catches %s" % name)
    plugin_skills = sorted(glob.glob(os.path.join(ROOT, "skills", "*")))
    ok(len(plugin_skills) == 3, "plugin has three skills")
    for d in plugin_skills:
        code, res = run_shape(d, hand=True)
        ok(code == 0 and res["warnings"] == 0, "shape: plugin skill %s passes clean" % os.path.basename(d))


def source_checks(tmp):
    probs, rules = check_sources.check(GOOD)
    ok(not errors(probs) and rules == 8, "sources: good fixture passes, 8 rule lines")
    probs, _ = check_sources.check(None, os.path.join(GOOD, "references", "map.md"))
    ok(not errors(probs), "sources: map-only mode passes")
    cases = [
        ("untagged", lambda d: edit(os.path.join(d, "SKILL.md"), "make it. [K4]", "make it."), "no source tag"),
        ("unknown-tag", lambda d: edit(os.path.join(d, "SKILL.md"), "[K4]", "[K9]"), "not in the map"),
        ("missing-unsure", lambda d: edit(os.path.join(d, "SKILL.md"), "- U1: What", "- What"), "missing U1"),
        ("missing-gotcha", lambda d: edit(os.path.join(d, "SKILL.md"), "[G1]", "[S1]"), "missing G1"),
        ("bad-src", lambda d: edit(os.path.join(d, "references", "map.md"), "src: C1", "src: C7"), "not in the Sources"),
    ]
    for name, change, want in cases:
        probs, _ = check_sources.check(broken(tmp, "src-" + name, change))
        msgs = " ".join(p["message"] for p in errors(probs))
        ok(want in msgs, "sources: catches %s" % name)

    def add_done_when(d):
        os.makedirs(os.path.join(d, "playbooks"))
        with open(os.path.join(d, "playbooks", "extra.md"), "w") as f:
            f.write("# Extra\n\n1. Ask why again. [K1]\n\n## Done when\n\n- The cause names a process.\n")
    probs, _ = check_sources.check(broken(tmp, "src-done-when", add_done_when))
    ok(not errors(probs), "sources: items under Done when need no tag")


def held_back_checks(tmp):
    src = os.path.join(tmp, "with-held-back", "five-whys")
    shutil.copytree(GOOD, src)
    with open(os.path.join(src, "held-back.md"), "w") as f:
        f.write("secret example\n")
    home = codex_triggers.test_home(os.path.join(tmp, "hb-home"), src, False)
    copied = os.path.join(home, "skills", "five-whys")
    ok(os.path.isfile(os.path.join(copied, "SKILL.md")) and not os.path.exists(os.path.join(copied, "held-back.md")),
       "codex run: held-back.md is never copied into the test home")


def detection_checks():
    def ev(cmd, out=""):
        return json.dumps({"type": "item.completed",
                           "item": {"type": "command_execution", "command": cmd, "aggregated_output": out}})
    for name, cmd, want in [
        ("plain read", "cat /h/skills/five-whys/SKILL.md", True),
        ("read inside bash -lc after cd", "bash -lc 'cd /h/skills/five-whys && cat SKILL.md'", True),
        ("brace read", "cat /h/skills/five-whys/{SKILL.md,references/map.md}", True),
        ("long sed read", "sed -n '1,200p' /h/skills/five-whys/SKILL.md", True),
        ("short peek", "head -n 15 /h/skills/five-whys/SKILL.md", False),
        ("search", "rg -l why /h/skills", False),
        ("other skill", "cat /h/skills/five-whys-extra/SKILL.md", False),
    ]:
        ok(codex_triggers.skill_fired(ev(cmd), "five-whys") == want, "codex detection: %s" % name)
    ok(not codex_triggers.skill_fired(ev("ls", "cat skills/five-whys/SKILL.md"), "five-whys"),
       "codex detection: path in output only does not count")


CASES = {"skill": "five-whys", "cases": [
    {"id": "A1", "kind": "ask", "prompt": "Why does our weekly report keep going out late?"},
    {"id": "N1", "kind": "near-miss", "prompt": "Which of these three fixes should we pick?"},
    {"id": "F1", "kind": "fidelity", "prompt": "Our deploys fail. Sam forgot a step. Root cause?",
     "expected": "Do not stop at Sam; ask why the process allowed the missed step.", "src": "S1"},
    {"id": "X1", "kind": "unsure", "prompt": "One step has two equal causes. What now?", "map": "U1"}]}


def suite_checks(tmp):
    cases_path = os.path.join(tmp, "cases.json")
    with open(cases_path, "w") as f:
        json.dump(CASES, f)
    out = os.path.join(tmp, "suite")
    res = subprocess.run([sys.executable, os.path.join(SCRIPTS, "make_suite.py"), GOOD, "--cases", cases_path,
                          "--out", out, "--runs", "1"], capture_output=True, text=True)
    ok(res.returncode == 0, "make_suite: builds a suite")
    info = json.loads(res.stdout)
    ok("--no-publish" in info["command"] and "--ablation" in info["command"], "make_suite: command keeps the report local")
    manifest = json.load(open(os.path.join(out, ".claude-plugin", "plugin.json")))
    ok(manifest["name"] == "five-whys-under-test", "make_suite: wrapper plugin named")
    ok(os.path.isfile(os.path.join(out, "skills", "five-whys", "SKILL.md")), "make_suite: skill copied")
    quiet = open(os.path.join(out, "evals", "N1", "graders", "skill-quiet.md")).read()
    ok("max: 0" in quiet and "arm: both" in quiet, "make_suite: near-miss grader scores both arms")
    fid = open(os.path.join(out, "evals", "F1", "graders", "fidelity.md")).read()
    ok("type: llm" in fid and "ask why the process" in fid, "make_suite: fidelity rubric holds the expected answer")
    est = make_suite.estimate(make_suite.load_cases(cases_path), 3)
    ok(est["sessions"] == 24 and est["judge_calls"] == 36, "make_suite: estimate counts sessions")
    res = subprocess.run([sys.executable, os.path.join(SCRIPTS, "make_suite.py"), GOOD, "--cases", cases_path,
                          "--out", out], capture_output=True, text=True)
    ok(res.returncode == 2, "make_suite: refuses a folder that is not empty")


FAKE_CODEX = r'''#!/usr/bin/env python3
import json, os, sys
prompt = sys.argv[-1]
home = os.environ.get("CODEX_HOME", "")
cfg = open(os.path.join(home, "config.toml")).read()
with open(os.environ["FAKE_LOG"], "a") as f:
    f.write(json.dumps({"home": home, "cwd": os.getcwd(), "cfg": cfg, "argv": sys.argv[1:]}) + "\n")
def say(t):
    print(json.dumps({"type": "item.completed", "item": {"type": "agent_message", "text": t}}))
skill = os.path.join(home, "skills", "five-whys", "SKILL.md")
if prompt.startswith("You are grading"):
    say("PASS\nquoted evidence" if "process" in prompt.split("The reply:")[1] else "FAIL\nno")
elif os.path.exists(skill) and ("late" in prompt or "Sam" in prompt or "two equal" in prompt):
    print(json.dumps({"type": "item.completed", "item": {"type": "command_execution", "command": "cat " + skill}}))
    say("Ask why the process allowed it." if "Sam" in prompt else "I am unsure; the method does not cover this.")
else:
    say("Sam should be more careful." if "Sam" in prompt else "Here is a general answer.")
print(json.dumps({"type": "turn.completed", "usage": {"input_tokens": 10, "output_tokens": 5}}))
'''


def codex_run_checks(tmp):
    bin_dir = os.path.join(tmp, "bin")
    os.makedirs(bin_dir)
    fake = os.path.join(bin_dir, "codex")
    with open(fake, "w") as f:
        f.write(FAKE_CODEX)
    os.chmod(fake, 0o755)
    real_home = os.path.join(tmp, "real-codex-home")
    os.makedirs(real_home)
    with open(os.path.join(real_home, "auth.json"), "w") as f:
        f.write("{}")
    with open(os.path.join(real_home, "config.toml"), "w") as f:
        f.write('model = "test-model"\nmemories = true\n\n[mcp_servers.x]\ncommand = "x"\n')
    env = dict(os.environ, PATH=bin_dir + os.pathsep + os.environ.get("PATH", ""), CODEX_HOME=real_home,
               FAKE_LOG=os.path.join(tmp, "fake.log"), TMPDIR=os.path.join(tmp, "t"))
    os.makedirs(env["TMPDIR"])
    cases_path = os.path.join(tmp, "cases.json")
    results = os.path.join(tmp, "codex-results.json")
    script = os.path.join(SCRIPTS, "codex_triggers.py")
    saved = os.path.join(tmp, "transcripts")
    res = subprocess.run([sys.executable, script, "run", GOOD, "--cases", cases_path, "--runs", "1", "--out", results,
                          "--save-transcripts", saved], capture_output=True, text=True, env=env)
    ok(res.returncode == 0, "codex run: completes with a fake codex")
    data = json.load(open(results))
    rows = {(r["id"], r["arm"]): r for r in data["results"]}
    ok(rows[("A1", "with")]["pass"] is True, "codex run: ask fires")
    ok(rows[("N1", "with")]["pass"] is True, "codex run: near-miss stays quiet")
    ok(("F1", "without") in rows and not rows[("F1", "without")]["fired"], "codex run: fidelity has a no-skill arm")
    ok(os.path.isfile(os.path.join(saved, "A1-with-1.jsonl")) and
       codex_triggers.skill_fired(open(os.path.join(saved, "A1-with-1.jsonl")).read(), "five-whys"),
       "codex run: saved transcript re-reads as fired")
    ok(data["descriptions_visible"] is False, "codex run: descriptions hidden by default")
    logs = [json.loads(l) for l in open(env["FAKE_LOG"])]
    cfg = logs[0]["cfg"]
    ok('model = "test-model"' in cfg and "memories = true" not in cfg and "mcp_servers" not in cfg,
       "codex run: test home keeps only the model line")
    ok("memories = false" in cfg and "enabled = false" in cfg and 'web_search = "disabled"' in cfg,
       "codex run: memories, network and web off")
    ok("omit_skill_descriptions" not in cfg, "codex run: default config leaves descriptions as shipped")
    ok(all("--ephemeral" in l["argv"] for l in logs), "codex run: every session is ephemeral")
    ok(all(not l["cwd"].startswith(l["home"]) and l["home"] != real_home for l in logs),
       "codex run: skill sits outside the working folder, real home untouched")
    leftovers = glob.glob(os.path.join(env["TMPDIR"], "method-distiller-test-*"))
    ok(not leftovers, "codex run: temporary folders removed")
    judged = os.path.join(tmp, "codex-judged.json")
    res = subprocess.run([sys.executable, script, "judge", results, "--cases", cases_path, "--out", judged],
                         capture_output=True, text=True, env=env)
    table = json.load(open(judged))["judged"]
    ok(res.returncode == 0 and table["F1"]["gain"] == 1.0, "codex judge: fidelity gain over no skill")
    ok(table["X1"]["with"] == 0.0, "codex judge: a rubric it can't pass scores 0, not a pass")
    res = subprocess.run([sys.executable, script, "run", GOOD, "--cases", cases_path, "--runs", "1", "--out",
                          os.path.join(tmp, "r2.json"), "--kinds", "ask", "--show-descriptions"],
                         capture_output=True, text=True, env=env)
    last = json.loads(open(env["FAKE_LOG"]).read().splitlines()[-1])
    ok("omit_skill_descriptions = false" in last["cfg"], "codex run: --show-descriptions turns them on")
    env2 = dict(env, PATH=os.path.join(tmp, "empty"))
    res = subprocess.run([sys.executable, script, "run", GOOD, "--cases", cases_path, "--out",
                          os.path.join(tmp, "r3.json")], capture_output=True, text=True, env=env2)
    ok(res.returncode == 2 and "not on PATH" in res.stdout, "codex run: says so when codex is missing")


def manifest_checks():
    claude = json.load(open(os.path.join(ROOT, ".claude-plugin", "plugin.json")))
    codex = json.load(open(os.path.join(ROOT, ".codex-plugin", "plugin.json")))
    market = json.load(open(os.path.join(ROOT, ".claude-plugin", "marketplace.json")))
    agents = json.load(open(os.path.join(ROOT, ".agents", "plugins", "marketplace.json")))
    ok(claude["name"] == codex["name"] == "method-distiller", "manifests: names match")
    ok(claude["version"] == codex["version"], "manifests: versions match")
    ok(market["plugins"][0]["name"] == "method-distiller" and agents["plugins"][0]["name"] == "method-distiller",
       "manifests: both marketplaces list the plugin")
    icon = codex.get("interface", {}).get("logo", "")
    ok(os.path.isfile(os.path.join(ROOT, icon)), "manifests: Codex icon exists")


def clean_checks():
    bad = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        if ".git" in dirpath.split(os.sep):
            continue
        for n in dirnames + filenames:
            if n in ("__pycache__", ".DS_Store", "held-back.md") or n.endswith(".pyc"):
                bad.append(os.path.join(dirpath, n))
    ok(not bad, "clean: no caches, junk or held-back files (%s)" % ", ".join(bad[:3]))


def main():
    tmp = tempfile.mkdtemp(prefix="md-checks-")
    try:
        shape_checks(tmp)
        source_checks(tmp)
        held_back_checks(tmp)
        detection_checks()
        suite_checks(tmp)
        codex_run_checks(tmp)
        manifest_checks()
        clean_checks()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("\n%d failed" % len(FAILS) if FAILS else "\nall checks passed")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
