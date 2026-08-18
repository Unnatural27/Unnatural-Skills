#!/usr/bin/env python3
"""
Regression suite for check-skill.py.

    python3 test-check-skill.py

Every assertion here is a bug that was actually found in the checker, mostly by pointing a
fresh reviewer at it. They are written down because each one was invisible in normal use:
the checker kept reporting a confident number while being wrong, which is the failure mode
that makes a checker worse than no checker at all.

Builds throwaway skill folders in a temp dir and deletes them. Touches nothing else, makes
no network calls. Exit 0 = all green.
"""

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

CHECKER = Path(__file__).parent / "check-skill.py"

passed, failed = 0, 0


def skill(tmp, name, description, body="# x\n## Example 1 - normal\n## Example 2 - edge case\n",
          extra_files=(), frontmatter_raw=None):
    """Write a throwaway skill folder and return its path."""
    d = Path(tmp) / name
    d.mkdir(parents=True, exist_ok=True)
    fm = frontmatter_raw if frontmatter_raw is not None else f"name: {name}\ndescription: {description}"
    (d / "SKILL.md").write_text(f"---\n{fm}\n---\n{body}")
    for fname, content in extra_files:
        f = d / fname
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(content)
    return d


def run(path, *flags):
    r = subprocess.run([sys.executable, str(CHECKER), str(path), *flags],
                       capture_output=True, text=True)
    return r.stdout + r.stderr


def expect(label, condition, out=""):
    global passed, failed
    if condition:
        passed += 1
        print(f"  ok   {label}")
    else:
        failed += 1
        print(f"  FAIL {label}")
        if out:
            print("       ---- checker output ----")
            for line in out.strip().splitlines():
                print(f"       {line}")
    return condition


def fails(out, check_name):
    """Did a specific named check FAIL?"""
    return any(check_name in ln and "FAIL" in ln for ln in out.splitlines())


def main():
    tmp = tempfile.mkdtemp(prefix="check-skill-tests-")
    try:
        print("YAML parsing")
        # A folded block scalar is not an angle bracket. This condemned three working skills.
        d = skill(tmp, "folded", None, frontmatter_raw=(
            "name: folded\ndescription: >-\n  Does a specific job for a specific reason and says\n"
            "  so plainly here. Not for other jobs."))
        out = run(d)
        expect("folded scalar (>-) is not read as an angle bracket",
               not fails(out, "angle brackets"), out)

        # A continuation line starting "Note:" is text, not a new key. Truncating there hid
        # the angle brackets that genuinely break a skill.
        d = skill(tmp, "multiline", None, frontmatter_raw=(
            "name: multiline\ndescription: Does a specific job for a specific reason.\n"
            "  Note: it also handles <weird> brackets. Not for other jobs."))
        out = run(d)
        expect("angle brackets on a continuation line are still caught",
               fails(out, "angle brackets"), out)

        # Quoted name is valid YAML; flagging it told the user a working skill was broken.
        d = skill(tmp, "quoted", None, frontmatter_raw=(
            '\nname: "quoted"\ndescription: Does a specific job for a specific reason. Not for others.'))
        out = run(d)
        expect("quoted name: is not a false mismatch",
               not fails(out, "name matches the folder"), out)

        print("\nDescription rules")
        d = skill(tmp, "toolong", "x " * 600 + " Not for anything.")
        out = run(d)
        expect("over-length description fails", fails(out, "under 1024 chars"), out)

        d = skill(tmp, "empty", "")
        out = run(d)
        expect("empty description fails", fails(out, "has a description"), out)

        print("\nFire-mode: the trap that shipped twice")
        # An on-call description listing conversational triggers used to pass 18/18.
        leak = ('Tidies screenshots. Run it with /leak. Trigger it when the user says "tidy my '
                'desktop", "clean up", or "sort files". Not for editing.')
        d = skill(tmp, "leak", leak)
        out = run(d, "--fires", "on-call")
        expect("on-call description with trigger phrases fails",
               fails(out, "lists no trigger phrases"), out)
        expect("on-call description with auto-firing phrasing fails",
               fails(out, "auto-firing phrasing"), out)

        # Second and first person are the most natural way a real person writes auto-voice.
        # "when you ask" / "whenever I ask" slipped past this check until the subject list
        # gained you|i; an on-call skill that reaches for itself this way must still fail.
        d = skill(tmp, "youvoice", "Tidies the desktop when you ask for a cleanup. Run it with /youvoice.")
        out = run(d, "--fires", "on-call")
        expect("on-call auto-voice in 2nd person (when you ask) fails",
               fails(out, "auto-firing phrasing"), out)
        d = skill(tmp, "ivoice", "Sorts files whenever I ask for a tidy-up. Run it with /ivoice.")
        out = run(d, "--fires", "on-call")
        expect("on-call auto-voice in 1st person (whenever I ask) fails",
               fails(out, "auto-firing phrasing"), out)

        # Apostrophes are not quote marks: contractions once counted as "trigger phrases",
        # so a description with none at all scored 4.
        contractions = ("A designer's helper that doesn't do much. It's the thing you'd reach for "
                        "when you're stuck and don't know what's next. Not for real work.")
        d = skill(tmp, "contractions", contractions)
        out = run(d, "--fires", "auto")
        expect("apostrophes do not count as trigger phrases",
               fails(out, "3+ trigger phrases"), out)

        print("\nOwner-phrase check")
        invented = ('Sorts your inbox. Use when you say "commence inbox triage", "execute mail '
                    'sorting", or "initiate correspondence workflow". Not for sending mail.')
        d = skill(tmp, "invented", invented)
        out = run(d, "--fires", "auto", "--phrases", "sort my email;deal with my inbox")
        expect("invented trigger phrases fail the owner-phrase check",
               fails(out, "phrase the owner actually said"), out)

        real = ('Sorts your inbox. Use when you say "deal with my inbox", "sort my email", or '
                '"triage this". Not for sending mail.')
        d = skill(tmp, "realphrase", real)
        out = run(d, "--fires", "auto", "--phrases", "deal with my inbox;sort my email")
        expect("a real owner phrase passes",
               not fails(out, "phrase the owner actually said"), out)

        # Near-miss: the owner's words are all there, just with a filler word inserted.
        # Exact substring matching rejected this, which would train people to skip the flag.
        near = ('Tidies your desktop. Use when you say "tidy up my desktop", "sort my files", '
                'or "clean this up". Not for deleting.')
        d = skill(tmp, "nearmiss", near)
        out = run(d, "--fires", "auto", "--phrases", "tidy my desktop")
        expect("near-miss wording ('tidy my desktop' vs 'tidy up my desktop') still counts",
               not fails(out, "phrase the owner actually said"), out)

        print("\nDestructive skills and the test seam")
        # A prose-only skill that hard-deletes used to get a clean 17/17.
        d = skill(tmp, "deleter", "Deletes old files. Run it with /deleter. Not for archiving.",
                  body="# x\nDelete everything in ~/Downloads older than 30 days.\n"
                       "## Example 1 - normal\n## Example 2 - edge case\n")
        out = run(d, "--fires", "on-call")
        expect("prose-only destructive skill is flagged for a missing test seam",
               "Testing this skill" in out, out)

        # A skill that ships code gets a hard FAIL, not a heuristic warning.
        d = skill(tmp, "coded", "Moves files around. Run it with /coded. Not for editing.",
                  body="# x\nIt overwrites the target.\n## Example 1\n## Example 2 - edge case\n",
                  extra_files=[("scripts/go.py", "print(1)")])
        out = run(d, "--fires", "on-call")
        expect("skill shipping scripts/ FAILS without a Testing section",
               fails(out, "Testing this skill"), out)

        # Safety prose ("never delete") is the opposite of a destructive skill. Flagging it
        # taught people to ignore the check.
        d = skill(tmp, "safe", "Rewrites text. Run it with /safe. Not for files.",
                  body="# x\nNever delete anything. Never overwrite a file.\n"
                       "## Example 1\n## Example 2 - edge case\n")
        out = run(d, "--fires", "on-call")
        expect("negated safety prose is not read as destructive",
               not fails(out, "Testing this skill"), out)

        print("\nThe README rule")
        # A repo-style skill is expected to keep a README; Anthropic says so explicitly.
        d = skill(tmp, "reposkill", "Does a job. Run it with /reposkill. Not for other things.",
                  extra_files=[("README.md", "# repo"), ("LICENSE", "MIT")])
        out = run(d, "--fires", "on-call")
        expect("repo-style skill's README warns rather than fails",
               not fails(out, "no README.md"), out)

        # A stray README in a plain skill folder still fails OUR bar - but it is ours, not
        # Anthropic's, whose guide calls it a convention rather than a breakage. Reporting it
        # as a published-spec violation overstated it.
        d = skill(tmp, "plainreadme", "Does a job. Run it with /plainreadme. Not for other things.",
                  extra_files=[("README.md", "# nope")])
        out = run(d, "--fires", "on-call")
        expect("a non-repo skill's stray README still fails the house bar",
               fails(out, "no README.md"), out)
        expect("...and is reported as a house-bar item, not a spec violation",
               "house-bar items" in out, out)

        d = skill(tmp, "plain", "Does a specific job for a specific reason. Not for other jobs.")
        out = run(d)
        expect("without --fires, the skipped-checks reminder appears",
               "fire-mode checks skipped" in out, out)

        print("\nDangling links")
        # A skill pointing at files that aren't there scored 17/18 with zero failures. The
        # instruction to read them silently did nothing, and nothing said so.
        d = skill(tmp, "ghostref", "Files invoices. Run it with /ghostref. Not for accounting.",
                  body="# x\nRead `references/gone.md` first, then run `scripts/missing.py`.\n"
                       "## Example 1 - normal\n## Example 2 - edge case\n")
        out = run(d, "--fires", "on-call")
        expect("a SKILL.md pointing at missing files fails",
               fails(out, "every file SKILL.md points at exists"), out)

        # The same skill passes once the files it names are actually present.
        d = skill(tmp, "realref", "Files invoices. Run it with /realref. Not for accounting.",
                  body="# x\nRead `references/there.md` first, then run `scripts/here.py`.\n"
                       "## Example 1 - normal\n## Example 2 - edge case\n",
                  extra_files=[("references/there.md", "# there"), ("scripts/here.py", "print(1)")])
        out = run(d, "--fires", "on-call")
        expect("files that exist pass the link check",
               not fails(out, "every file SKILL.md points at exists"), out)

        # Prose about the folder is not a link to a file. Flagging "move bulk into
        # references/" would fire on almost every skill and teach people to ignore the check.
        d = skill(tmp, "folderprose", "Does a job. Run it with /folderprose. Not for others.",
                  body="# x\nBulk goes in references/ and scripts/ as needed.\n"
                       "## Example 1 - normal\n## Example 2 - edge case\n")
        out = run(d, "--fires", "on-call")
        expect("a bare folder mention is not treated as a dangling file",
               not fails(out, "every file SKILL.md points at exists"), out)

        # The absolute form of a path is the same file. Reading it as a separate, missing
        # one would fail every skill that documents its own run command.
        d = skill(tmp, "abspath", "Does a job. Run it with /abspath. Not for others.",
                  body="# x\nRun `python3 ~/.claude/skills/abspath/scripts/go.py` to check.\n"
                       "## Example 1 - normal\n## Example 2 - edge case\n",
                  extra_files=[("scripts/go.py", "print(1)")])
        out = run(d, "--fires", "on-call")
        expect("an absolute path to a file that exists still passes",
               not fails(out, "every file SKILL.md points at exists"), out)

        # Prose naming ANOTHER skill's file is a sentence, not a link. The first time this
        # check met a second skill it failed it for mentioning skill-smith's own script.
        d = skill(tmp, "sibling", "Does a job. Run it with /sibling. Not for others.",
                  body="# x\nIts sibling is skill-smith's `scripts/check-skill.py`, which "
                       "checks the same spec.\n## Example 1 - normal\n## Example 2 - edge case\n")
        out = run(d, "--fires", "on-call")
        expect("another skill's file mentioned in prose is not a dangling link",
               not fails(out, "every file SKILL.md points at exists"), out)

        print("\nStructure")
        d = skill(tmp, "noexamples", "Does a specific job for a reason. Not for other jobs.",
                  body="# x\nNo examples here.\n")
        out = run(d)
        expect("missing examples fails", fails(out, "2+ examples"), out)

        d = Path(tmp) / "Bad_Name"
        d.mkdir(exist_ok=True)
        (d / "SKILL.md").write_text("---\nname: Bad_Name\ndescription: A job. Not for others.\n---\n# x\n")
        out = run(d)
        expect("non-kebab folder name fails", fails(out, "kebab-case"), out)

        print("\nExit codes")
        d = skill(tmp, "clean", "Does a specific job for a specific reason. Not for other jobs.")
        rc_ok = subprocess.run([sys.executable, str(CHECKER), str(d)],
                               capture_output=True).returncode
        rc_bad = subprocess.run([sys.executable, str(CHECKER), str(Path(tmp) / "Bad_Name")],
                                capture_output=True).returncode
        expect("clean skill exits 0", rc_ok == 0)
        expect("failing skill exits 1", rc_bad == 1)

        print("\nThe checker on itself")
        me = Path(__file__).parent.parent
        out = run(me, "--fires", "auto", "--phrases", "make this a skill;lock it in")
        expect("skill-smith passes its own checker with zero failures",
               ", 0 failed," in out, out)

    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    total = passed + failed
    print(f"\n{passed}/{total} assertions passed"
          + (f", {failed} FAILED" if failed else ""))
    if failed:
        print("\nEach failure above is a regression: a bug that was found and fixed once and has\n"
              "come back. Fix it before shipping the checker.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
