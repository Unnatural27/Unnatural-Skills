# Skill-Smith — install and use

Skill-Smith is a skill that builds skills. Install it once, and Claude Code gains a factory
process for turning the things you do repeatedly — a workflow that just went well, a chore you
keep re-explaining, a how-to document — into proper Claude Code skills: interviewed, built,
peer-reviewed, tested, and handed back to you in plain words.

You don't need to be a developer to use it. It talks in plain language, handles every technical
step itself, and always tells you where things ended up and what they're called.

## Why it exists

Anyone can ask Claude to "make a skill" and get a plausible-looking folder. The hard part is
everything that folder doesn't prove:

- **Does it ever fire?** The description is the only part Claude reads when deciding whether to
  use a skill. Skill-Smith treats it as the most important line in the build, tests it against
  paraphrases you never wrote, and mechanically checks it with a script.
- **Does it actually work?** A fresh subagent — one that never saw your conversation — runs the
  finished skill on a normal input and an edge case, so the author isn't grading its own homework.
- **Is it better than nothing?** A second subagent does the same job with no skill at all. If
  plain Claude does about as well, Skill-Smith says so instead of shipping clutter.
- **Is it safe to test?** A skill that moves, changes, or sends real things is never tested
  against the real thing. Skill-Smith builds a sandbox of fake data first, and builds skills with
  a "test seam" so they can always be pointed somewhere harmless.
- **Do you control when it runs?** Every build asks whether the skill should fire on its own
  (Auto) or only when you type its command (On-call) — and writes the skill so that choice
  actually holds.

Destructive or complicated builds also get a written plan reviewed by a separate subagent
*before* any code exists. Existing skills that misbehave get a tune-up: backed up first,
diagnosed, fixed, re-tested.

## What you'll need

- **Claude Code** (the skill also works on claude.ai — see below).
- **Python 3** for the bundled checker script. Standard library only; nothing to pip-install.
- Optional: `markitdown`, used only as a fallback when converting a PDF that Claude can't read
  directly. Without it, Skill-Smith just asks you for the text instead.

## Install

**The easy way — let Claude Code do it.** Open Claude Code and paste this in:

> Install the skill-smith skill from https://github.com/Unnatural27/Unnatural-Skills into my
> skills folder, then confirm it's there.

Then quit Claude Code and open it again. New skills are only picked up when it starts, so
`/skill-smith` won't appear until you do. That's the whole install — you don't need to know
where the skills folder is or touch a terminal.

**The manual way,** if you'd rather do it yourself. Download this repository (the green **Code**
button above → **Download ZIP**) and unzip it, or clone it. Then, from inside the unzipped
folder, copy the `skill-smith` folder — the one containing `SKILL.md` — into your skills folder:

```
mkdir -p ~/.claude/skills/skill-smith
cp -R skill-smith/. ~/.claude/skills/skill-smith/
```

Two lines on purpose: the first makes the target folder if it's missing, and the pair is safe to
re-run when you want to update. A plain `cp -R skill-smith ~/.claude/skills/skill-smith` run a
second time nests a `skill-smith/skill-smith` inside itself, which then won't load. Restart
Claude Code afterwards, same as above.

**Check it landed.** Either way, this runs the skill's own checker against itself and changes
nothing:

```
python3 ~/.claude/skills/skill-smith/scripts/check-skill.py ~/.claude/skills/skill-smith --fires auto
```

You should see `0 failed`. (Or just type `/skill-smith` and see if it answers.)

**claude.ai instead:** zip the `skill-smith` **folder** (not just the `SKILL.md` file — a lone
file uploads fine and then never triggers) and upload it under Settings → Capabilities → Skills.
Note that the subagent-based review and test steps are built for Claude Code; on claude.ai you
get the process and the standards, with lighter enforcement.

## How to use it

Four ways in, at a glance:

| Mode | Reach for it when |
|---|---|
| **Capture** | A workflow just went well in this chat and you want to bottle it, corrections and all |
| **From Scratch** | You have a repeatable chore in mind but haven't done it with Claude yet |
| **Convert Doc** | You have a guide, checklist, or PDF you want turned into something runnable |
| **Tune-up** | An existing skill isn't firing, or misbehaves |

Say what you want in your own words — these all wake it up:

- **"Lock it in"** / "make this a skill" — right after a workflow that went well. It captures the
  procedure *and your corrections* from the conversation into a skill (this is the mode that
  bottles taste, not just steps).
- **"Build me a skill that does X"** — it interviews you first: real use cases, what "done" looks
  like, the one thing it must never do. If you can't name two real times you'd have used it in
  the past month, it will honestly suggest not building it yet.
- **"Turn this doc into a skill"** — hand it a guide, checklist, or PDF. It extracts the
  repeatable procedure, and tells you plainly which steps a skill can actually perform and which
  it can only remind you to do by hand.
- **"Fix my skill"** / "my skill isn't triggering" — tune-up mode. It backs the skill up before
  touching anything, diagnoses the description first (that's where most firing problems live),
  and re-tests after fixing.

Unsure? Just type `/skill-smith` and it shows you the four options.

**Prefer Skill-Smith itself to stay quiet and only run when you call it?** It ships set to fire on
its own when you say the phrases above. To make it call-only, open
`~/.claude/skills/skill-smith/SKILL.md` and, in the frontmatter at the top, do **both**: add a line
`disable-model-invocation: true` (this is the hard lock — Claude can no longer reach for it on its
own), and delete the quoted trigger phrases from the `description` (so it stops *looking* relevant
in the skill list). It then runs only when you type `/skill-smith`. Doing only one of the two isn't
enough — the line is the guarantee, the trimmed description is the belt-and-braces.

### What it will ask you

Expect one question on every build — **"should this fire on its own, or only when you type its
command?"** — plus at most a few more, only when the answer would genuinely change what gets
built. It doesn't pad the interview.

### What you get at the end

A working skill in `~/.claude/skills/<its-name>/`, a plain-words explanation of what it's called,
where it lives, and how to fire it — and, if you want one (or the skill is going to a teammate),
a polished one-page HTML explainer generated from the bundled template.

## What it touches on your machine

- It creates skill folders under `~/.claude/skills/` — that's its job.
- Before editing or overwriting any existing skill, it copies the old version to
  `~/.claude/skill-backups/<name>-<date>/` and tells you it did.
- It refuses to rewrite skills you didn't build (from GitHub, a colleague, a marketplace):
  editing those silently forks them, so it diagnoses and reports instead, and only edits if you
  insist.
- Tests run against throwaway sandboxes, never your real files, mail, or accounts — and never by
  handing your private data to a subagent.
- If you keep a list of your tools somewhere (a notes file, a README, a dashboard), it offers to
  add the new skill to that list and reads the entry back to confirm it landed. If you keep no such
  list, it skips this without inventing one.

## The checker, standalone

`scripts/check-skill.py` is useful on its own for any skill folder, whether or not Skill-Smith
built it. It's read-only and checks the things that break skills silently: wrong filename, bad
folder name, an over-long or angle-bracketed description, a description whose style contradicts
how the skill is meant to fire, files the SKILL.md points at that don't exist, and more. Each
finding is labeled `spec` (Anthropic's published requirement) or `house` (this project's own bar).

```
python3 ~/.claude/skills/skill-smith/scripts/check-skill.py <skill-folder> --fires auto
python3 ~/.claude/skills/skill-smith/scripts/check-skill.py <skill-folder> --fires on-call
```

Add `--phrases "what you said;and this"` to verify the description's trigger phrases are words a
real person actually used, or `--json` for machine-readable output. Exit code 0 means no
failures. The checker has its own regression suite (`scripts/test-check-skill.py` — every
assertion in it is a real bug the checker once had); run it if you ever modify the checker.

## What's in the folder

```
skill-smith/
├── SKILL.md                          the factory process itself
├── references/
│   ├── anthropic-rules.md            the standard every build is held to (spec + house rules)
│   ├── build-rules.md                the build-time rules loaded at Phase 4
│   ├── tune-up.md                   the playbook for fixing an existing skill
│   ├── frontmatter-settings.md       when to use the optional skill settings
│   ├── skill-template.md             the shape every new skill starts from
│   └── handover-template.html        the one-page explainer template
└── scripts/
    ├── check-skill.py                mechanical skill checker (read-only)
    └── test-check-skill.py           the checker's regression suite
```

> **Don't add a `README.md` inside the `skill-smith/` folder.** A README sitting next to `SKILL.md`
> interferes with how the skill loads — which is why this page lives *outside* the skill folder, at
> the repo root. (A README at the repo root, like a repo's normal front page, is fine; it's only a
> README *inside the skill folder* that breaks things.)

## Uninstall

Delete `~/.claude/skills/skill-smith/`. Skills it built are independent folders and keep working
without it; backups it made stay in `~/.claude/skill-backups/` until you remove them.
