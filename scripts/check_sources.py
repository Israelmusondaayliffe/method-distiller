#!/usr/bin/env python3
"""Method Distiller: check that every rule in a made skill traces to its map.
Standard library only, no model.

Usage:
  python3 check_sources.py SKILL_DIR [--map PATH] [--json]
  python3 check_sources.py --map PATH [--json]      (the map alone, before a skill exists)

Reads references/map.md (or --map) and checks:
  - every line in the map's parts carries src: with IDs from the Sources table;
  - every rule line in SKILL.md and playbooks/*.md ends with a tag like [K1] or
    [S2, I4], or starts with a map ID like "U1:", whose IDs exist in the map;
  - every Unknown line and open Unknown unknown line is in SKILL.md's Not covered;
  - every Gotcha line is in SKILL.md's Gotchas.
A rule line is a list item outside code blocks. A pointer line (one that names a
file under playbooks/, references/, assets/ or scripts/) and an item under a
"Done when" heading need no tag.
Exit 0 when there are no errors, 1 otherwise.
"""
import json
import os
import re
import sys

LINE_RX = re.compile(r"^\s*[-*]\s+((?:K|U|KU|UU|G|A|N)\d+):\s*(.*)$")
SRC_RX = re.compile(r"\|\s*src:\s*([^|]+?)\s*$")
TAG_RX = re.compile(r"\[((?:[A-Z]{1,2}\d+)(?:\s*,\s*[A-Z]{1,2}\d+)*)\]\s*\.?\s*$")
ITEM_RX = re.compile(r"^\s*(?:[-*]|\d+[.)])\s+(.*)$")
LEAD_RX = re.compile(r"^((?:K|U|KU|UU|G|A|N)\d+):\s")
POINTER_RX = re.compile(r"(?:^|[\s`(])(?:\.\./)*(?:playbooks|references|assets|scripts)/[\w.-]+")
PARTS = {"known": "K", "unknown": "U", "known unknowns": "KU", "unknown unknowns": "UU",
         "gotchas": "G", "real asks": "A", "near-misses": "N"}


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def strip_code(text):
    out, fence = [], False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            fence = not fence
            out.append("")
            continue
        out.append("" if fence else line)
    return out


def parse_map(text):
    sources, lines, section = set(), {}, None
    for raw in strip_code(text):
        h = re.match(r"^#{2,6}\s+(.+?)\s*$", raw)
        if h:
            section = h.group(1).strip().lower()
            continue
        if section == "sources" and raw.strip().startswith("|"):
            cells = [c.strip() for c in raw.strip().strip("|").split("|")]
            if cells and re.fullmatch(r"[A-Z]{1,2}\d+", cells[0]):
                sources.add(cells[0])
            continue
        m = LINE_RX.match(raw)
        if m:
            src = SRC_RX.search(raw)
            ids = [s.strip() for s in src.group(1).split(",")] if src else []
            lines[m.group(1)] = {"section": section, "src": ids, "text": m.group(2)}
    return sources, lines


def section_text(lines, name):
    """The lines under the heading that starts with name (case ignored)."""
    out, inside, level = [], False, 0
    for raw in lines:
        h = re.match(r"^(#{1,6})\s+(.+?)\s*$", raw)
        if h:
            if inside and len(h.group(1)) <= level:
                break
            if h.group(2).strip().lower().startswith(name):
                inside, level = True, len(h.group(1))
                continue
        if inside:
            out.append(raw)
    return "\n".join(out)


def check(skill_dir, map_path=None):
    problems = []

    def add(level, where, msg):
        problems.append({"level": level, "where": where, "message": msg})

    skill_dir = os.path.abspath(skill_dir) if skill_dir else None
    map_path = map_path or os.path.join(skill_dir, "references", "map.md")
    if not os.path.isfile(map_path):
        add("error", "references/map.md", "not found; nothing to trace rules to")
        return problems, 0
    sources, mlines = parse_map(read(map_path))
    if not sources:
        add("error", "map", "Sources table has no IDs")
    known_ids = sources | set(mlines)
    for lid, info in sorted(mlines.items()):
        if not info["src"]:
            add("error", "map " + lid, "has no src:")
        for s in info["src"]:
            if s not in sources:
                add("error", "map " + lid, "cites %s, which is not in the Sources table" % s)
        prefix = re.match(r"[A-Z]+", lid).group(0)
        if info["section"] in PARTS and prefix != PARTS[info["section"]]:
            add("warning", "map " + lid, "sits under '%s'" % info["section"])
    if not skill_dir:
        return problems, 0

    files = [os.path.join(skill_dir, "SKILL.md")]
    pb = os.path.join(skill_dir, "playbooks")
    if os.path.isdir(pb):
        files += [os.path.join(pb, f) for f in sorted(os.listdir(pb)) if f.endswith(".md")]
    rule_count = 0
    for path in files:
        if not os.path.isfile(path):
            continue
        rel = os.path.relpath(path, skill_dir).replace(os.sep, "/")
        body = strip_code(read(path))
        if rel == "SKILL.md" and body and body[0].strip() == "---":
            end = next((i for i, l in enumerate(body[1:], 1) if l.strip() == "---"), 0)
            body = [""] * (end + 1) + body[end + 1:]
        heading = ""
        for n, raw in enumerate(body, 1):
            h = re.match(r"^#{1,6}\s+(.+?)\s*$", raw)
            if h:
                heading = h.group(1).strip().lower()
                continue
            m = ITEM_RX.match(raw)
            if not m or "done when" in heading:
                # Items under a "Done when" heading are finish checks, not rules.
                continue
            item = m.group(1)
            if POINTER_RX.search(item):
                continue
            rule_count += 1
            lead = LEAD_RX.match(item)
            if lead:
                # A Not covered item names its map line up front: "- U1: ...".
                if lead.group(1) not in known_ids:
                    add("error", "%s:%d" % (rel, n), "%s is not in the map" % lead.group(1))
                continue
            tag = TAG_RX.search(item)
            if not tag:
                add("error", "%s:%d" % (rel, n), "rule has no source tag: %s" % item[:70])
                continue
            for i in [x.strip() for x in tag.group(1).split(",")]:
                if i not in known_ids:
                    add("error", "%s:%d" % (rel, n), "tag %s is not in the map" % i)

    skill_lines = strip_code(read(files[0])) if os.path.isfile(files[0]) else []
    not_covered = section_text(skill_lines, "not covered")
    gotchas = section_text(skill_lines, "gotcha")
    for lid, info in sorted(mlines.items()):
        if (info["section"] == "unknown" or info["section"] == "unknown unknowns") and \
                not re.search(r"\b%s\b" % lid, not_covered):
            add("error", "SKILL.md Not covered", "missing %s (%s)" % (lid, info["text"][:50]))
        if info["section"] == "gotchas" and not re.search(r"\b%s\b" % lid, gotchas):
            add("error", "SKILL.md Gotchas", "missing %s (%s)" % (lid, info["text"][:50]))
    return problems, rule_count


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    as_json = "--json" in argv
    map_path = None
    if "--map" in argv:
        i = argv.index("--map")
        map_path = argv[i + 1] if i + 1 < len(argv) else None
        del argv[i:i + 2]
    args = [a for a in argv if not a.startswith("--")]
    if len(args) > 1 or (not args and not map_path):
        print(__doc__.strip())
        return 2
    problems, rules = check(args[0] if args else None, map_path)
    errors = [p for p in problems if p["level"] == "error"]
    if as_json:
        print(json.dumps({"rules": rules, "errors": len(errors), "warnings": len(problems) - len(errors),
                          "problems": problems}, indent=2))
    else:
        for p in problems:
            print("%-7s %s: %s" % (p["level"], p["where"], p["message"]))
        print("sources: %d rule line(s), %d error(s), %d warning(s)" % (rules, len(errors),
                                                                         len(problems) - len(errors)))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
