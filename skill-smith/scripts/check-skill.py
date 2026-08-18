#!/usr/bin/env python3
"""
Mechanically check a built skill against the hard requirements.

    python3 check-skill.py ~/.claude/skills/<name> [--fires auto|on-call]

This exists because "walk every box of the checklist" is a deterministic job, and prose
checklists get eyeballed rather than walked. Every check here either passes or fails on
facts — nothing in it needs interpretation. The judgement calls (is the skill useful? does
it beat plain Claude? is the writing clear?) stay with the reviewer, where they belong.

Exit code 0 = everything passed. 1 = at least one FAIL. Warnings never fail the run.
"""

import argparse
import json
import re
import sys
from pathlib import Path

RESERVED_PREFIXES = ("claude", "anthropic")
MAX_DESC = 1024
MAX_LINES = 500
MAX_WORDS = 5000

# Phrasings that make a skill reach for itself. Harmless in an Auto skill, and the single
# most common way an "on-call" skill ends up firing unprompted - which is invisible until
# it happens, so it gets a mechanical check rather than a reminder.
AUTO_VOICE = [
    r"\b(?:use|apply|run|invoke|trigger|fire)\s+(?:this|it)?\s*(?:when|whenever|any\s*time|each\s*time)\b",
    r"\b(?:when|whenever|any\s*time)\s+(?:the\s+)?(?:user|owner|someone|they|you|i)\s+(?:says?|asks?|mentions?|wants?)\b",
    r"\b(?:use|apply)\s+(?:this\s+)?automatically\b",
    r"\bautomatically\s+(?:use|fire|trigger|reach)\b",
    r"\breach(?:es)?\s+for\s+(?:this|it)\b",
]

# Verbs meaning the skill changes something real. A skill carrying these but shipping no
# "Testing this skill" section can only be tested on live data - the exact failure the seam
# rule prevents, and invisible unless something checks for it.
DESTRUCTIVE = (
    r"\b(delete[sd]?|deleting|remove[sd]?|removing|overwrit(?:e|es|ing|ten)|"
    r"unlink|shutil\.move|os\.remove|rmtree|rm\s+-[rf]|"
    r"publish(?:es|ing)?|purchase[sd]?|spend[s]?|"
    r"upload[sd]?|post(?:s|ed)?\s+to|send[s]?\s+(?:an?\s+)?(?:email|message|dm))\b"
)
# A safety rule ("Never delete anything", "don't overwrite his file") is the OPPOSITE of a
# destructive skill, and flagging it trains people to ignore the check. Skip a hit whose
# immediate left context negates it.
NEGATED = r"(?:never|not|don't|do not|won't|will not|avoid|rather than|instead of|no)\s+(?:\w+\s+){0,3}$"

results = []          # (level, origin, check, detail)  level in {PASS, FAIL, WARN}


def check(cond, name, fail_detail="", warn=False, origin="spec"):
    """origin="spec" = Anthropic's published requirement, breaks the skill if violated.
    origin="house" = skill-smith's own bar. Both are enforced on a skill we build; they are
    labelled so a reader can tell a rule of the world from a rule of ours. Grading a skill you
    did NOT build against the spec alone is a different job - hold a stranger's work to our
    house bar and you get confident findings about things that were never wrong."""
    if cond:
        results.append(("PASS", origin, name, ""))
    else:
        results.append(("WARN" if warn else "FAIL", origin, name, fail_detail))
    return cond



def read_yaml_value(frontmatter, key):
    """Read a frontmatter value, handling YAML block scalars.

    `description: >-` followed by an indented block is extremely common and is NOT the same
    as a description starting with ">". Reading the raw line would report the folding
    indicator as content - which flags a perfectly good skill for "angle brackets in the
    description" and miscounts its length. Both are silent, confidence-destroying false
    alarms, so the block form is parsed properly rather than pattern-matched.
    """
    m = re.search(rf"^{key}:[ \t]*(.*)$", frontmatter, re.M)
    if not m:
        return None
    first = m.group(1).strip()
    block = re.fullmatch(r"([>|])([+-]?\d*)", first)
    if not block:
        # plain scalar, possibly continued on following more-indented lines
        rest = frontmatter[m.end():]
        cont = []
        for line in rest.splitlines()[1:] if rest.startswith("\n") else rest.splitlines():
            # Only a NON-indented line starts a new key. An indented "Note: ..." is
            # continuation - treating it as a key truncated the value and hid the angle
            # brackets that actually break the skill.
            if re.match(r"^\s+\S", line):
                cont.append(line.strip())
            else:
                break
        return " ".join([first] + cont).strip().strip("'\"")
    # folded (>) or literal (|) block: take the indented lines that follow
    lines = frontmatter[m.end():].splitlines()
    body = []
    for line in lines:
        if line.strip() == "":
            body.append("")
            continue
        if re.match(r"^\s+", line):
            body.append(line.strip())
        else:
            break
    joined = ("\n" if block.group(1) == "|" else " ").join(b for b in body)
    return " ".join(joined.split())


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("skill_dir")
    ap.add_argument("--fires", choices=["auto", "on-call"], default=None,
                    help="how the skill is meant to fire (from the Phase 2 answer). "
                         "Given this, the description is checked against that intent.")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--phrases", default=None,
                    help="semicolon-separated phrases the OWNER actually used, from the Phase 2 "
                         "interview. Checks that at least one appears verbatim in the description. "
                         "Counting quoted phrases proves nothing about whether anyone says them: "
                         "three plausible inventions pass every other check and the skill then "
                         "never fires, because Claude matches on words nobody speaks.")
    args = ap.parse_args()

    d = Path(args.skill_dir).expanduser().resolve()
    if not d.is_dir():
        print(f"FAIL: {d} is not a folder")
        return 1

    # ---- folder-level hard requirements -------------------------------------------------
    folder = d.name
    check(re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", folder) is not None,
          "folder name is kebab-case",
          f"got {folder!r} - lowercase letters, digits and single hyphens only. If you "
          f"rename the folder, change the frontmatter 'name:' to match.")
    check(not folder.lower().startswith(RESERVED_PREFIXES),
          "folder name not reserved",
          f"{folder!r} starts with a reserved word (claude/anthropic)")

    skill_md = d / "SKILL.md"
    # Case-sensitive check: on macOS the filesystem is usually case-INsensitive, so
    # (d/"SKILL.md").exists() returns True for a file actually named Skill.md. Listing the
    # directory is the only way to see the real name, and the real name is what breaks.
    names = [p.name for p in d.iterdir()]
    check("SKILL.md" in names, "SKILL.md exists and is spelled exactly right",
          (f"found {[n for n in names if n.lower() == 'skill.md'][0]!r} - rename it to exactly "
           "SKILL.md" if [n for n in names if n.lower() == "skill.md"]
           else "there is no SKILL.md in this folder at all"))
    # Anthropic says "don't include README.md inside your skill folder" and "all documentation
    # goes in SKILL.md or references/" - a convention, NOT a breakage. The same guide explicitly
    # expects a repo-level README when a skill ships from GitHub, so a cloned repo-style skill
    # gets a warning rather than a failure. Claiming it "breaks silently" was overstating it.
    is_repo = bool({"LICENSE", "CONTRIBUTING.md", ".git"} & set(names))
    check("README.md" not in names, "no README.md in the folder",
          ("this skill ships as a repo (LICENSE/CONTRIBUTING present), and the guide expects a "
           "repo-level README for human readers - fine to leave" if is_repo else
           "documentation belongs in SKILL.md or references/, not a README inside the folder"),
          warn=is_repo, origin="house")

    if not skill_md.exists():
        return report(args)

    text = skill_md.read_text(encoding="utf-8").lstrip("\ufeff")

    # ---- frontmatter ---------------------------------------------------------------------
    fm_match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not check(fm_match is not None, "YAML frontmatter present",
                 "the file must open with a --- fenced frontmatter block"):
        return report(args)
    fm = fm_match.group(1)
    body = text[fm_match.end():]

    name_m = re.search(r"^name:\s*(.+)$", fm, re.M)
    check(name_m is not None, "frontmatter has a name")
    desc = read_yaml_value(fm, "description")
    check(bool(desc and desc.strip()), "frontmatter has a description",
          "the description is empty - it is the only thing Claude sees when deciding to fire")
    if not (name_m and desc is not None):
        return report(args)

    fm_name = name_m.group(1).strip().strip("'\"")

    check(fm_name == folder, "frontmatter name matches the folder name",
          f"name: {fm_name!r} but folder is {folder!r} - the folder name is the slash command")
    check(len(desc) <= MAX_DESC, f"description under {MAX_DESC} chars",
          f"{len(desc)} chars - trim it")
    check("<" not in desc and ">" not in desc, "description has no angle brackets",
          "angle brackets in the description break the skill silently")
    check(len(desc) >= 40, "description is not a stub",
          f"only {len(desc)} chars - a vague description never triggers", warn=True, origin="house")

    # ---- the description matches how the skill is meant to fire --------------------------
    if args.fires:
        # Report the offending words, not the pattern that found them - a regex in an error
        # message tells the reader nothing about what to change.
        hits = [m.group(0) for p in AUTO_VOICE for m in [re.search(p, desc, re.I)] if m]
        # Paired double quotes only. Counting apostrophes made "one's" and "doesn't"
        # register as trigger phrases, so a description with none at all scored 4.
        quoted = re.findall(r'"([^"]{3,60})"', desc) + re.findall(r"\u201c([^\u201d]{3,60})\u201d", desc)
        if args.fires == "on-call":
            check(not hits, "on-call description has no auto-firing phrasing",
                  "found " + ", ".join(repr(h) for h in hits) +
                  " - an on-call skill should name the job and the command, not list "
                  "conversational triggers. That phrasing is what makes it fire unprompted.",
                  origin="house")
            check(("/" + folder) in desc, "on-call description names its command",
                  f"add 'Run it with /{folder}.' so it stays findable", origin="house")
            check(not quoted, "on-call description lists no trigger phrases",
                  "found " + ", ".join(repr(q) for q in quoted[:4]) +
                  " - quoted phrases are what Claude matches on, so an on-call skill that "
                  "lists them still fires unprompted. Describe the job instead.",
                  origin="house")
        else:
            check(len(quoted) >= 3, "auto description lists 3+ trigger phrases",
                  f"found {len(quoted)} quoted phrase(s) - an auto skill needs the phrases "
                  "someone would actually say, or it never fires", origin="house")

    if not args.fires:
        # informational, house-origin
        results.append(("WARN", "house", "fire-mode checks skipped",
                        "pass --fires auto or --fires on-call to check the description against "
                        "how the skill is meant to fire - the most common build mistake"))

    if args.phrases:
        import unicodedata
        def norm(s):
            s = unicodedata.normalize("NFKD", s).lower()
            for a, b in [("\u2019", "'"), ("\u2018", "'"), ("\u201c", '"'), ("\u201d", '"'),
                         ("\u2014", " "), ("\u2013", " ")]:
                s = s.replace(a, b)
            return " ".join(s.split())
        want = [w.strip() for w in args.phrases.split(";") if w.strip()]
        nd = norm(desc)
        nd_tokens = re.findall(r"[a-z0-9']+", nd)
        FILLER = {"a", "an", "the", "up", "my", "me", "this", "that", "it", "some", "please"}

        def said(phrase):
            """Did the owner's wording make it in?

            Exact substring first. Failing that, allow filler drift: "tidy my desktop" and
            "tidy up my desktop" are the same phrase to the person who said it, and an exact
            match rejecting that would teach people the flag cries wolf and to stop passing
            it. Every content word must still appear, in order, so genuinely different
            wording ("commence inbox triage") still fails.
            """
            n = norm(phrase)
            if n and n in nd:
                return True
            toks = re.findall(r"[a-z0-9']+", n)
            content = [t for t in toks if t not in FILLER and len(t) > 2]
            if len(content) < 2:
                return False  # too thin to match on loosely - "do it" would hit anything
            i = 0
            for t in content:
                try:
                    i = nd_tokens.index(t, i) + 1
                except ValueError:
                    return False
            return True

        matched = [w for w in want if said(w)]
        check(bool(matched), "description uses a phrase the owner actually said",
              "none of " + ", ".join(repr(w) for w in want[:4]) + " appears in the description. "
              "Invented trigger phrases pass every other check and then the skill never fires - "
              "use at least one phrase in the owner's own words.", origin="house")
    elif args.fires == "auto":
        results.append(("WARN", "house", "owner-phrase check skipped",
                        "pass --phrases 'what they said;and this' to verify the trigger phrases "
                        "are real. Quoted-phrase counting cannot tell a real phrase from a "
                        "plausible invention."))

    check(re.search(r"\bnot for\b", desc, re.I) is not None,
          "description has a 'Not for...' negative trigger",
          "add one if any neighbouring skill could claim the same job", warn=True, origin="house")

    # ---- body ----------------------------------------------------------------------------
    lines, words = len(body.splitlines()), len(body.split())
    check(lines <= MAX_LINES, f"body under {MAX_LINES} lines",
          f"{lines} lines - move bulk into references/ and link it", origin="house")
    check(words <= MAX_WORDS, f"body under {MAX_WORDS} words",
          f"{words} words - move bulk into references/ and link it")

    examples = re.findall(r"^#{2,4}\s*Example\b.*$", body, re.M | re.I)
    check(len(examples) >= 2, "2+ examples",
          f"found {len(examples)} - every skill ships a normal case and an edge case", origin="house")
    check(re.search(r"^#{2,4}\s*Example\b.*(edge|tricky|malformed|missing|fail)",
                    body, re.M | re.I) is not None,
          "one example is an edge case",
          "label the awkward one so it's obvious which is which", warn=True, origin="house")

    # ---- a skill that ships code must say how to test it safely --------------------------
    scripts = d / "scripts"
    has_scripts = scripts.is_dir() and any(scripts.iterdir())
    dhits = sorted({m.group(0).lower() for m in re.finditer(DESTRUCTIVE, body, re.I)
                    if not re.search(NEGATED, body[max(0, m.start() - 40):m.start()], re.I)})
    has_testing = re.search(r"^#{2,3}\s*Testing this skill", body, re.M | re.I) is not None
    if has_scripts or dhits:
        why = ", ".join(filter(None, [
            "ships scripts/" if has_scripts else "",
            f"reads as destructive ({', '.join(dhits[:4])})" if dhits else ""]))
        # A skill that SHIPS code can definitely act, so the seam is required outright.
        # Inferring from prose verbs is a heuristic - "removes AI tells" is about text, not
        # files - so that path warns instead. A FAIL that is routinely wrong teaches people
        # to ignore FAILs, which costs more than the one it catches.
        check(has_testing, f"'Testing this skill' section present ({why})",
              "a skill that can change real things needs its test seam documented in "
              "SKILL.md - without one it can only ever be tested on live data."
              + ("" if has_scripts else " Heuristic: if this skill doesn't actually touch "
                 "anything real, ignore this."),
              warn=not has_scripts, origin="house")

    # ---- every file SKILL.md points at has to be there -----------------------------------
    # A dangling link is silent in the worst way: SKILL.md tells Claude to read a file, the
    # read finds nothing, and the build carries on without whatever that file said. Nothing
    # errors and the checker used to report green. This became load-bearing on 2026-08-11,
    # when five of skill-smith's nine build rules moved behind exactly such a pointer.
    # Only paths carrying a file extension count - "move bulk into references/" is prose
    # about a folder, not a link to a file.
    # One exception, learned the first time this check met a second skill: prose naming a
    # DIFFERENT skill's file ("skill-smith's `scripts/check-skill.py`") is a sentence, not a
    # link. Failing it is the kind of routinely-wrong FAIL that teaches people to ignore
    # FAILs, so a hit is skipped when another skill's name sits just before it.
    def belongs_to_another_skill(start):
        left = body[max(0, start - 40):start]
        for word in re.findall(r"\b[a-z0-9]+(?:-[a-z0-9]+)+\b", left):
            if word != folder and word.rstrip("s") != folder:
                return True
        return False

    linked = sorted({m.group(0) for m in
                     re.finditer(r"(?:references|scripts|assets)/[A-Za-z0-9._-]+\.[A-Za-z0-9]+", body)
                     if not belongs_to_another_skill(m.start())})
    missing = [p for p in linked if not (d / p).exists()]
    check(not missing, "every file SKILL.md points at exists",
          ", ".join(repr(p) for p in missing) + " - not in this folder. The instruction to "
          "read it does nothing and the build silently continues without it. (Paths belonging "
          "to a different skill will also land here; skills are meant to be self-contained.)",
          origin="house")

    return report(args)


def report(args):
    fails = [r for r in results if r[0] == "FAIL"]
    warns = [r for r in results if r[0] == "WARN"]

    if args.json:
        print(json.dumps({"pass": len(results) - len(fails) - len(warns),
                          "fail": len(fails), "warn": len(warns),
                          "results": [{"level": l, "origin": o, "check": c, "detail": d}
                                      for l, o, c, d in results]}, indent=2))
    else:
        for level, origin, name, detail in results:
            mark = {"PASS": "  ok  ", "FAIL": " FAIL ", "WARN": " warn "}[level]
            tag = "spec " if origin == "spec" else "house"
            print(f"[{mark}][{tag}] {name}" + (f"\n                  -> {detail}" if detail else ""))
        total = len(results)
        print(f"\n{total - len(fails) - len(warns)}/{total} passed, "
              f"{len(fails)} failed, {len(warns)} warnings")
        if fails:
            spec_f = [f for f in fails if f[1] == "spec"]
            n = len(spec_f)
            print("\nFix the FAILs before shipping."
                  + (f" {n} {'is a published-spec violation' if n == 1 else 'are published-spec violations'}."
                     if spec_f else " These are house-bar items, not spec violations."))

    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
