#!/usr/bin/env python3
"""Method Distiller: check a skill folder's shape. Standard library only, no model.

Usage:
  python3 check_shape.py SKILL_DIR [--hand-written] [--json]

Checks the limits and structure from references/great-skill.md and
references/app-formats.md. Exit 0 when there are no errors, 1 otherwise.
--hand-written skips the checks that only apply to skills Method Distiller
made (Gotchas, Not covered, references/map.md).
"""
import json
import os
import re
import sys

ALLOWED_FIELDS = {"name", "description", "license", "metadata"}
TOP_LEVEL = {"SKILL.md", "agents", "playbooks", "references", "assets", "scripts", "test-report.md",
             "README.md", "LICENSE"}
JUNK = {"__pycache__", ".DS_Store", "Thumbs.db", ".pytest_cache"}
NAME_RX = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def frontmatter(text):
    """Returns (fields, body). Reads simple 'key: value' YAML, the only kind a skill needs."""
    if not text.startswith("---"):
        return None, text
    end = text.find("\n---", 3)
    if end < 0:
        return None, text
    fields, key = {}, None
    for line in text[3:end].splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        m = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if m:
            key = m.group(1)
            fields[key] = m.group(2).strip().strip('"').strip("'")
        elif key and line.startswith((" ", "\t")):
            fields[key] = (fields[key] + " " + line.strip()).strip()
    return fields, text[end + 4:]


def headings(text):
    return [m.group(2).strip().lower() for m in re.finditer(r"^(#{1,6})\s+(.+)$", text, re.M)]


def check(skill_dir, hand_written=False):
    problems = []  # (level, where, message)

    def add(level, where, msg):
        problems.append({"level": level, "where": where, "message": msg})

    skill_dir = os.path.abspath(skill_dir)
    folder = os.path.basename(skill_dir.rstrip(os.sep))
    skill_md = os.path.join(skill_dir, "SKILL.md")
    if not os.path.isfile(skill_md):
        add("error", folder, "has no SKILL.md")
        return problems
    text = read(skill_md)
    fields, body = frontmatter(text)
    if fields is None:
        add("error", "SKILL.md", "has no frontmatter between --- lines")
        fields = {}
    extra = sorted(set(fields) - ALLOWED_FIELDS)
    if extra:
        add("error", "SKILL.md", "frontmatter has fields only one app reads: %s (keep name, description, "
            "license, metadata)" % ", ".join(extra))
    name = fields.get("name", "")
    if not name:
        add("error", "SKILL.md", "frontmatter has no name (Codex needs one)")
    else:
        if not NAME_RX.match(name) or len(name) > 64:
            add("error", "SKILL.md", "name '%s' must be lowercase letters, digits and hyphens, at most 64" % name)
        if name != folder:
            add("error", "SKILL.md", "name '%s' differs from its folder '%s'" % (name, folder))
    desc = fields.get("description", "")
    if not desc:
        add("error", "SKILL.md", "frontmatter has no description")
    elif len(desc) > 1024:
        add("error", "SKILL.md", "description is %d characters; keep it under 1,024" % len(desc))
    lines = text.count("\n") + 1
    if lines >= 500:
        add("error", "SKILL.md", "%d lines; keep it under 500" % lines)
    elif lines > 150:
        add("warning", "SKILL.md", "%d lines; aim for under 150 and move reference material out" % lines)

    heads = headings(body)
    if not hand_written:
        if not any(h.startswith("gotcha") for h in heads):
            add("error", "SKILL.md", "has no Gotchas section")
        if not any(h.startswith("not covered") for h in heads):
            add("error", "SKILL.md", "has no Not covered section (the unsure test leans on it)")
        if not os.path.isfile(os.path.join(skill_dir, "references", "map.md")):
            add("error", "references", "has no map.md")
    if not any(h.startswith("steps") or h.startswith("how to") for h in heads):
        add("warning", "SKILL.md", "has no Steps section")

    # Codex file
    yaml_path = os.path.join(skill_dir, "agents", "openai.yaml")
    if not os.path.isfile(yaml_path):
        add("error", "agents", "has no openai.yaml (Codex display name and implicit invocation)")
    else:
        y = read(yaml_path)
        if "display_name" not in y:
            add("warning", "agents/openai.yaml", "has no interface display_name")
        if re.search(r"allow_implicit_invocation:\s*false", y):
            add("warning", "agents/openai.yaml", "implicit invocation is off, so Codex will not start it on its own")

    # Files and folders
    for entry in sorted(os.listdir(skill_dir)):
        if entry in JUNK or entry.endswith(".pyc"):
            add("error", entry, "leftover file; remove it")
        elif entry not in TOP_LEVEL:
            add("error", entry, "not part of the skill shape (SKILL.md, agents, playbooks, references, assets, "
                "scripts)")
        if entry == "held-back.md":
            add("error", entry, "held-back examples must stay outside the skill, or the fidelity test is void")
    for root, dirs, files in os.walk(skill_dir):
        for d in list(dirs):
            if d in JUNK:
                add("error", os.path.relpath(os.path.join(root, d), skill_dir), "leftover folder; remove it")
                dirs.remove(d)
        for f in files:
            if f in JUNK or f.endswith(".pyc"):
                add("error", os.path.relpath(os.path.join(root, f), skill_dir), "leftover file; remove it")
            if f == "held-back.md":
                add("error", os.path.relpath(os.path.join(root, f), skill_dir),
                    "held-back examples must stay outside the skill")

    ref_dir = os.path.join(skill_dir, "references")
    if os.path.isdir(ref_dir):
        for entry in sorted(os.listdir(ref_dir)):
            p = os.path.join(ref_dir, entry)
            if os.path.isdir(p) and entry not in JUNK:
                add("error", "references/" + entry, "references go one level deep; move files up")
            elif entry.endswith(".md"):
                rtext = read(p)
                if rtext.count("\n") + 1 > 100 and not re.search(r"^#{1,6}\s*contents", "\n".join(
                        rtext.splitlines()[:20]), re.M | re.I):
                    add("warning", "references/" + entry, "over 100 lines with no Contents list near the top")

    # Every file is pointed to
    pointing = text
    for sub in ("playbooks",):
        d = os.path.join(skill_dir, sub)
        if os.path.isdir(d):
            for f in os.listdir(d):
                if f.endswith(".md"):
                    pointing += "\n" + read(os.path.join(d, f))
    for sub in ("playbooks", "references", "assets", "scripts"):
        d = os.path.join(skill_dir, sub)
        if not os.path.isdir(d):
            continue
        for root, dirs, files in os.walk(d):
            dirs[:] = [x for x in dirs if x not in JUNK]
            for f in files:
                if f in JUNK or f.endswith(".pyc"):
                    continue
                rel = os.path.relpath(os.path.join(root, f), skill_dir).replace(os.sep, "/")
                if rel not in pointing and os.path.basename(rel) not in pointing:
                    add("warning", rel, "no step in SKILL.md or a playbook points to it")
        if not os.listdir(d):
            add("warning", sub, "empty folder; remove it")
    return problems


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    as_json = "--json" in argv
    hand = "--hand-written" in argv
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__.strip())
        return 2
    problems = check(args[0], hand)
    errors = [p for p in problems if p["level"] == "error"]
    if as_json:
        print(json.dumps({"skill": os.path.basename(os.path.abspath(args[0])), "errors": len(errors),
                          "warnings": len(problems) - len(errors), "problems": problems}, indent=2))
    else:
        for p in problems:
            print("%-7s %s: %s" % (p["level"], p["where"], p["message"]))
        print("shape: %d error(s), %d warning(s)" % (len(errors), len(problems) - len(errors)))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
