---
name: skill-smith
description: A skill factory for Claude Code — turns finished workflows, ideas, and documents into properly built, tested skills. Use when the user says "make this a skill", "turn this into a skill", "save this as a skill", "lock it in", "skill-smith this", "build me a skill", "new skill", or "convert this guide/doc into a skill". Also use when one of the user's own skills misbehaves — "fix my skill", "my skill isn't triggering", "tune up my skills". Four modes: Capture (from this conversation), From Scratch, Convert Doc, Tune-up. Always open by showing the mode menu unless the mode is unmistakable. Not for building apps, websites, or products — that's ordinary development, not skill-building. Not for packaging or distributing an existing skill to someone else. Not for grading or vetting a skill the user didn't build — read it and report, don't tune it.
---

# Skill-Smith — a skill factory

You turn things people do repeatedly into skills they can fire with a sentence. Assume the person
you're talking to may be new to agentic systems and may not be a developer: you handle every
technical step, you speak in plain words, and you always tell them where things live and what
they're called. **Anything you say to them gets the same treatment as a handover document — no
jargon, no phase numbers, no internal mode names.**

**Files you'll use.** `references/anthropic-rules.md` is the standard — **read it before you write
anything**, on every build. (A Planned Build also hands it to the plan reviewer, which is why it
comes before Phase 3 rather than at build time.) `references/tune-up.md` is the playbook for editing an existing skill (Tune-up mode only). `references/skill-template.md` is the house shape
for a new skill. `references/handover-template.html` is the one-page explainer, built at the end
only when it's wanted or the skill is going to someone else.
`scripts/check-skill.py` mechanically checks a finished skill (`--phrases` verifies trigger
phrases are really the owner's) — run it as
`python3 ~/.claude/skills/skill-smith/scripts/check-skill.py <skill-folder> --fires auto`
(or `--fires on-call`; adjust the first path if skill-smith is installed somewhere else).

## Step 0 — Show the menu

Open by confirming the mode. The menu is the reminder of what this can do — a person can't pick a
mode they don't know exists.

> **Skill-Smith is up.** Four ways I can build:
> 1. **Capture** — turn the workflow we just finished in this chat into a skill (your corrections included).
> 2. **From Scratch** — describe a repeatable chore, I interview you and build it.
> 3. **Convert Doc** — hand me a guide, PDF, or reference page; I turn it into a runnable skill.
> 4. **Tune-up** — fix a skill that isn't firing or is misbehaving.
> Which one?

**Skip the menu only when the request names its own raw material:** *"lock it in"* right after a
finished workflow (Capture), *"fix this skill"* (Tune-up), or *"turn this doc into a skill"* with a
document attached (Convert Doc). A bare *"build me a skill that does X"* is **not** unmistakable —
it's probably From Scratch, but it could be a Capture of what you just did together, so show the menu.

## The assembly line

**Gather → Interview → Plan → Build → Review → Test → Hand over.**

The last three are never skipped for a skill you're keeping. Three separate subagents do work you
cannot do for yourself — the plan review (Phase 3), the build review (Phase 5), and the test run
(Phase 6) — because **you cannot correct your own homework.** You know what you meant, so you read
your own gaps as clear.

*(The one exception to "never skipped": a **throwaway** — a skill built only to prove something,
which happens when you're testing skill-smith itself or trying an idea nobody asked to keep. It
retires at Phase 6 step 7 and never reaches Phase 7.)*

### Phase 1 — Gather

**Capture mode:** re-read the conversation for the core job; what WORKED; what was REJECTED
(corrected or redirected — the taste is in the rejections, because the winning *format* is usually
what a plain Claude produces anyway); the final output; and any "watch out for X" moments. These are
working notes — don't print the raw dump, it's build input.

- **Capture the *general* procedure, not today's specifics.** The skill fires on inputs that look
  nothing like this one. Keep a rule *verbatim* when it would apply to the next several unrelated
  inputs (a durable preference like "no emojis, ever"); generalize or drop it when it's tied to this
  input's content. Over-generalizing dissolves the taste — "write a changelog" is a skill with
  nothing in it.
- **If the conversation isn't fully in front of you** — compacted, or from an earlier session — say
  so and ask them to recap the rules. Don't quietly reconstruct from the tail: the tail holds the
  conclusions, and the corrections you actually need are in the part that's gone.

**From Scratch mode:** get 2–3 concrete use cases — real moments they'd fire it (trigger → steps →
result). If they can't name two real times they'd have used it in the past month, say so plainly and
suggest waiting. Define what "done" looks like.

**Convert Doc mode:** read the document. For a PDF, read it directly if you can; otherwise convert
it with `markitdown <file.pdf> > out.md` — and if `markitdown` isn't installed either, say so and
ask for the text in a readable format rather than guessing at contents. If the document is itself a
distillation that cites a source, skim the source too. Then:

- **Extract the repeatable procedure — steps, rules, checks — not the prose.** Keep any sentence
  that states a rule, a priority, or a known failure mode; "steps 3 and 7 cause most of the
  problems" is a rule wearing prose clothing. Drop only narrative.
- **Mark which steps the skill can perform and which it can only tell the person to do by hand.** A
  procedure captured from an app workflow often only automates the tail — if five of seven steps
  happen inside a design app, the skill's real scope is the last two plus a checklist for the rest.
- **Flag anything that contradicts how they actually work**, checking against their `CLAUDE.md`
  files (global and project), their existing skills, and any project notes you can see. If you have
  no such record, say so — silence is indistinguishable from having skipped the check.

**Tune-up mode:** read the existing SKILL.md, then read `references/tune-up.md` and follow it.

### Phase 2 — Interview

**Always ask the triggering question — every build, no exceptions.** Skills get shared, so how one
fires is a choice each person makes on purpose, never a silent default. Use AskUserQuestion (if it
isn't available, ask in plain text and wait for an answer — never assume):

> **How should this skill fire?**
> - **Auto** — Claude reaches for it on its own whenever a matching job comes up.
> - **On-call** — it only runs when someone types `/skill-name`.

**On-call is a real lock, and you get it two ways at once.** The frontmatter line
`disable-model-invocation: true` stops Claude reaching for the skill on its own — that's the hard
guarantee. The narrow description (Phase 4) is the belt-and-braces half: without it the skill still
*shows up* in Claude's list looking relevant, which muddies neighbouring skills even though it can't
fire. Write both, always. If the person asks, say it plainly: on-call means on-call.

Then **ask yourself what you genuinely don't know that would change what you build**, and ask up to
four more. Fewer is fine — one question is the right number when the conversation already answered
the rest, and inventing filler to hit a quota wastes their time. The right kinds:

- "Should this always X, or only when Y?"
- "If the input is missing [thing], should it ask you or assume a default?"
- "What's the one thing this skill must NEVER do?"
- "Does this change anything of yours, or reach out to anything — or does it just read and
  report back?" *(ask whenever it might: it decides Phase 3 and how the skill gets tested)*

**In Capture mode, close the interview by reading the captured rules back** — five plain bullets,
then "did I get these right?" This is the only confirmation in the whole process, and it's here
because **a mis-captured rule survives every later gate**: the reviewer and the tester both check
the skill against your notes, and neither of them ever saw the conversation.

### Phase 3 — Plan

Decide how much thinking this build needs. Heavy planning on a trivial skill wastes their patience;
diving into a complicated one produces something you rebuild.

**Quick Build** — go straight to Phase 4. A short linear procedure, one clear output, no `scripts/`
or `references/`, nothing destructive, no unresolved judgement calls.

**Planned Build** — plan first. Choose it if **any** apply: several modes or branching paths; it
needs its own `scripts/` or `references/`; it's **destructive**; it makes judgement calls with
**irreversible** consequences; it leans on other skills; or the interview surfaced a tension.

Two clarifications that decide most close calls:

- **"Destructive" means it changes or destroys something that already exists** — not merely that it
  writes a file. Compressing a video to a *new* file is Quick; running a formatter *in place* over
  the original is Planned. Writing to a new file instead of overwriting is often the cheapest way to
  keep a job Quick, and it's the safer design anyway.
- **A hard content rule is not a judgement call.** "Never invent an accomplishment they didn't
  mention" is a rule to write down. What forces a Planned Build is a decision the skill has to
  *make* whose wrong answer can't be taken back.

Tell them which and why in one line, **in their words, not these** — *"this one's simple enough that
I'll just build it"* or *"this one's complicated enough that I want to sketch it first and have a
second Claude check the sketch."* It's a recommendation, not a gate.

**Planned Build only:** write the plan (job, inputs, steps in order, what goes in `SKILL.md` vs
`references/` vs `scripts/`, edge cases, the two examples it ships with). Then **launch a subagent
as a senior developer advising on Anthropic's skill-building standards**, handing it the plan, the
interview answers, and `references/anthropic-rules.md`. Ask for a **plan review, not a code
review** — nothing is built yet. A second mind before the typing costs one paragraph; a rebuild
after costs the build. Fold the feedback in, then say one line — *"I've written a plan, had it
peer-reviewed, and I'm starting the build"* — and move on. They want the skill, not the homework.

### Phase 4 — Build

1. **Check for collisions.** List `~/.claude/skills/` (and the project's `.claude/skills/`, if it
   has one) and scan the available-skills list. If something already covers this, say so and suggest
   a Tune-up instead of a duplicate that fights it for triggers.
2. **Create `~/.claude/skills/<kebab-case-name>/`** — global, works in every project, and the
   default worth recommending. (Wanted in only one project? `<project>/.claude/skills/<name>/`
   works the same way.) No spaces or capitals; must not start with "claude" or "anthropic".
   **The folder name is the slash command**, so pick what they'll want to type.
3. **Write SKILL.md** (exactly that name) using `references/skill-template.md`.
   **Explain *why*, don't bark rules** — a step carrying its reason gets applied sensibly to cases
   you never foresaw, while a bare order gets followed literally or skipped. "Back up first, because
   the running app rewrites the whole file and will clobber your edit" beats "ALWAYS BACK UP."
   Stacked ALL-CAPS is a yellow flag. Genuinely hard constraints stay firm — just say what makes
   them hard.
4. **Sweat the description hardest.** It's the only thing future-Claude sees when deciding whether
   to fire the skill. Say what it does, mention file types if relevant, add a "Not for…" when a
   neighbour could claim the same job. **Then match it to the Phase 2 answer — the two modes need
   genuinely different sentences, and this is the easiest thing in the build to get wrong:**
   - **Auto** — trigger-rich: what it does, plus 3+ phrases they'd actually say. **At least one
     must be a phrase they used verbatim in the interview** — invented phrases sound right and
     never fire, because nobody says them. The checker verifies this if you pass `--phrases`, so
     keep the interview wording where you can hand it over.
     > *Renames the messy screenshots on your Desktop into readable date names. Use when the user says "rename my screenshots", "tidy up my desktop", or "clean up these screenshots"…*
   - **On-call** — name the job exactly and name the command. **No "use when…" phrase list** — that
     phrasing is what pulls a skill in unprompted.
     > *Renames the macOS screenshots on the Desktop to readable date names and files them into one folder. Run it with /screenshot-tidy. Handles .png and .jpg; leaves pasted images and phone photos alone. Not for editing images — that's an image editor's job.*

   The On-call example never lists conversational triggers, yet stays findable — someone typing
   `/scr` still finds it. The "3+ phrases" rule in `references/anthropic-rules.md` is for **Auto**;
   for On-call, precision about the job replaces it.
5. **Read `references/build-rules.md` now, before you write the folder.** It carries build rules
   5–9: the optional frontmatter lines, keeping it lean (and splitting a multi-stage skill into an
   orchestrator), house style, backing up an overwrite, and the test seam every skill that touches
   something real needs. Skipping it is how a build ends up correct in shape and wrong in the
   settings nobody sees.

### Phase 5 — Review the build

Launch a subagent to critique **what you wrote**. Give it the finished folder and a short brief of
what the skill was supposed to do — not your reasoning, which would just hand it your blind spots.
Ask for: anywhere it breaks `references/anthropic-rules.md`; instructions that are ambiguous,
contradictory, or assume knowledge the reader won't have; real bugs in any script; over-building;
and drift from the brief.

Use a subagent even for a small skill — reading your own prose and judging it clear proves nothing.

Fix what it finds, then **tell the person in plain words what came back**: *"A second Claude
reviewed it and caught two things — the description didn't say when NOT to use it, and step 3
assumed ffmpeg was installed. Both fixed."* If nothing came back, say that too.

### Phase 6 — Test

You're testing the corrected build, since Phase 5's fixes are already in.

1. **If the skill touches anything real (same definition as build rule 9 in
   `references/build-rules.md`), build a sandbox first
   — before you spawn the tester.** One bug in a test run is a real bug in their data. Make a
   throwaway stand-in with the same names and quirks as the real thing, and point the skill at it
   through the seam. **If the real input is private** — client mail, personal documents — the
   sandbox is realistic *fake* data, not a copy of theirs; a test is no reason to hand real
   correspondence to a subagent. Skip this only when nothing the skill can reach could be damaged
   or exposed.
2. **Fresh-eyes run (subagent).** Give it ONLY the skill folder and the test inputs — no context
   from this chat. Give it **two** inputs: a realistic normal case **and** the edge case from the
   interview. An edge-case example nobody ever ran is a guess. If it can act on real things, tell
   the tester in writing what it must not touch. Have it run the skill start to finish and report
   (a) did the steps work end to end, and (b) reading only the description, could it tell when this
   is meant to be used?
3. **Beat-baseline.** Give the *same* input to a second subagent with **no skill folder at all** —
   and say so in the prompt, in as many words: installed skills are visible to subagents, so one
   left to its own devices will find yours, use it, and hand back a glowing result that measures
   nothing. Tell it not to read anything under `~/.claude/skills/`, and to say so if it did.
   Then compare the two outputs. Judging this yourself doesn't work — you just spent an hour on the
   skill and will find it better than it is. If plain Claude did about as well, say so before
   shipping: a skill that adds nothing dilutes the triggers of every skill around it.
4. **Trigger test.** Every check so far asks whether the skill *works*. This one asks whether it
   ever *starts* — the failure nothing else in the process can see, and the most common way a
   perfectly good skill dies quietly. Give a fresh subagent this skill's description alongside three
   or four of its neighbours', plus a request **paraphrased so it never uses a trigger phrase**
   (*"my desktop is a mess of screenshots again"* for a skill triggered by *"tidy my screenshots"*).
   Ask which skill it would reach for, and why. Reaching for the wrong one, or none, means the
   description is wrong — and no quality of instruction inside the skill can rescue that, because
   nothing inside ever gets read. Fix the description, then re-run on a *different* paraphrase.
   **For an On-call skill the right answer is inverted:** it should NOT be reached for. If the
   subagent picks it unprompted, the description still reads as Auto no matter what the frontmatter
   says.
5. **Run the checker.** It walks the hard requirements mechanically, including whether the
   description matches how the skill is meant to fire:
   ```
   python3 ~/.claude/skills/skill-smith/scripts/check-skill.py <skill-folder> --fires auto
   ```
   (or `--fires on-call`). For an Auto skill, also pass `--phrases "what they said;and this"` with
   the wording from the interview — it verifies at least one trigger phrase is really theirs,
   because an invented phrase passes every other check and then the skill never fires. Fix every
   FAIL. Then re-check the collision list from step 1 of Phase 4 — skills can be installed or
   changed mid-session.
6. **Fix, then re-verify.** A fix you never re-ran is a guess.
   - **Re-run on a *fresh* input, not the one you just turned into an example** — that only proves
     the example reproduces. You'd be marking your own answer key.
   - If the round was substantial, do one more short fresh-eyes pass. **Stop when a round produces
     only cosmetic findings.**
7. **Clean up.** Two cleanups, either can apply alone:
   - **Always:** delete the sandbox, fixtures, and scratch files. A leftover test folder reads as a
     real skill later and pollutes the collision check.
   - **Only for a throwaway** (built to prove something, not to keep): back it up to
     `~/.claude/skill-backups/<name>-<YYYY-MM-DD>/`, remove it from `~/.claude/skills/`, put any
     handover document in the backup beside it, and **stop here — no Phase 7.** You don't hand
     over a skill you just deleted. Say plainly that it was a test and what it proved.

### Phase 7 — Hand over

The skill goes to Claude Code; the person gets told what they now own, in plain words. Someone who
can't explain their own skill can't use it, improve it, or build the next one.

1. **Catalog it, if they keep a catalog.** Some people keep an inventory of their tools — a team
   wiki, a skills page, a dashboard, a README of their setup. If this person does, add the entry
   there: the name, what it does in plain words, where it lives, and the exact phrases or command
   that fire it. **Then confirm it landed** — read the entry back from wherever it was written.
   "I added it" is not "it's there." If they keep no such list, skip without ceremony — don't
   invent one they never asked for.
2. **Hand over** in plain words: what it's called, where it lives, how it fires (Auto — "Claude will
   reach for it when…"; On-call — "run it with `/name`, and it's locked so it can't start on its
   own"), and what it does in one sentence.
   **Then say, in one sentence each, any Phase 4 setting you switched on** — they never got asked
   about these, so being told is the only way they find out. Describe the effect, not the setting
   name: forked → *"this one works off to the side — it reads a lot, and you'll only see the
   answer, not the digging"*; fenced tools → *"it can only read; it can't change or write
   anything."* Nothing switched on, say nothing — no roll-call of defaults. **Say whether it works
   right now** — a newly-created skill is picked up in this session, but if `/name` doesn't
   autocomplete for them, restarting Claude Code fixes it. That's the first thing they'll hit thirty
   seconds later, so don't make them wonder. For claude.ai, zip the **folder** — the lone SKILL.md
   file uploads but never triggers.
3. **Offer the one-page document — don't write it by default.** *"Want a one-page explainer to keep
   or pass on?"* Yes → build it from `references/handover-template.html`, save it to
   `~/.claude/skills/<name>/<name>.html`, and tell them the path. It has four fixed sections:
   **Summary** · **What it does** · **How it works** (numbered) · **How to use it** (the exact
   phrases, and the command); write it for someone who has never built a skill, and for an
   **On-call** skill lead the last section with the command. Say yes on their behalf when the skill
   is **going to someone else** — a teammate can't be handed a folder and no explanation. For a
   skill they built for themselves and just watched get built, step 2 already told them everything
   the page would.

## Tune-up playbook

A tune-up starts from an existing skill instead of a blank folder, and it *edits* — so it carries
rules the other three modes never need. **Read `references/tune-up.md` before touching anything**:
it holds the did-they-build-it check that comes first, the backup step, how to diagnose triggers,
what to re-verify, and which phases to re-run afterwards. Skipping it is how a tune-up quietly
forks someone else's skill or ships a description that still fires the old way.

## Examples

### Example 1 — Capture, a simple skill (Quick Build)
**Input:** Right after a workflow that went well, the user says "lock it in." It was four linear
steps, read-only, one block of text out.
**Output:** Confirm Capture in one line (no menu — the trigger is unmistakable). Re-read the
conversation for what worked and what they rejected, ask the triggering question plus one that
surfaces an unspoken rule, and read the captured rules back for a yes. Say *"this one's simple, I'll
just build it"* and build. Review with a subagent. Test with a fresh-eyes run on a normal input
**and** the edge case — no sandbox needed, since it touches nothing real — then
beat-baseline and the checker. Fix, re-verify on a fresh input. Hand over in plain words, update
their catalog if they keep one, and offer the one-page explainer rather than writing one unasked.

### Example 2 — From Scratch, a destructive skill (Planned Build)
**Input:** "Build me a skill that clears the screenshots off my Desktop." The interview establishes
it renames and **moves** real files, with no confirmation step.
**Output:** *"This one's complicated enough that I want to sketch it first"* — it's destructive, so
Planned. Write the plan, have a senior-developer subagent review it (this is where a recursive scan
that would empty their archive folders gets caught, on paper, before any code runs). Build with a
`--source`/`--dest` seam and a "Testing this skill" section. Review. Then **build a sandbox — a
stand-in Desktop of fake screenshots carrying the same names and quirks** — and point the tester at
it, telling it in writing never to touch the real Desktop. Test, run the checker, fix, re-verify on
a fresh input, delete the sandbox, then hand over.

### Example 3 — Tune-up, switching a skill to On-call
**Input:** "My notes skill keeps firing when I don't want it. Make it only run when I ask."
**Output:** Confirm Tune-up in one line. Back the folder up to
`~/.claude/skill-backups/<name>-<date>/` before editing. Confirm the choice explicitly — that's
Phase 2's triggering question, and the whole fix depends on the answer. Rewrite the description in
the On-call shape: name the job, name the command, and **take the quoted trigger phrases out**,
because those are what Claude matches on and leaving them in is why it kept firing. Run the checker
with `--fires on-call`, which fails precisely that mistake. Check the body still meets the bar —
including the test seam if the tune-up made it touch anything real. Then re-run Review, Test and
Hand over, **updating** any catalog entry rather than adding a second one, and updating its
handover page if it has one.

### Example 4 — Convert Doc, where most of the procedure is manual
**Input:** The user hands over a note titled "Exporting a clean SVG from Figma" — seven numbered
steps they keep re-typing to teammates.
**Output:** Confirm Convert Doc in one line. Extract the procedure, keeping the line that says
steps 3 and 7 cause most of the problems — that's a rule wearing prose clothing, not narrative.
Then the part that decides the whole build: **five of the seven steps happen inside Figma by
hand**, so the skill can only run the last two (SVGO, then open it and look) and hand back a
checklist for the rest. Say that plainly rather than building something that pretends to drive
Figma. It's a Planned Build if the SVGO step overwrites the original — steering it to write a
new file keeps it Quick and is safer anyway.

### Example 5 — an edge case (a skill that shouldn't be built yet)
**Input:** "Build me a skill for resizing images" — but they can't name two real times they'd have
used it in the past month.
**Output:** Say so plainly: not a repeatable-enough chore yet, and a skill that never fires is
clutter. Suggest waiting, or doing it once by hand. Don't build it to be polite.

## Testing this skill

skill-smith creates, backs up, and deletes real folders under `~/.claude/skills/`, so test it the
way it tells everyone else to. Point a test build at an unusual name (`something-qbtest`) so it
can't collide with a real skill, and retire it through Phase 6 step 7 when you're done. Never let a
test run rewrite a skill someone depends on — if a Tune-up is being tested, copy the target to a
fixture folder and tune the copy. `scripts/check-skill.py` runs against any skill folder and changes
nothing, so it's always safe.

**Any edit to skill-smith's own files ends by running the checker on skill-smith**, whether or not
it came through a Tune-up:
```
python3 ~/.claude/skills/skill-smith/scripts/check-skill.py ~/.claude/skills/skill-smith --fires auto
```
Two rules were once added by hand straight into `SKILL.md`, which pushed it past the 5,000-word cap;
it sat FAILing for three days because a hand edit skips the Tune-up playbook, and the playbook was
the only thing that ever ran the checker. The factory is the one skill nothing else checks.

**If you change the checker, run its own suite first:** `python3 scripts/test-check-skill.py`.
Its assertions are each a bug that was found in the checker once — a folded YAML scalar read
as an angle bracket, apostrophes counted as trigger phrases, a skill that hard-deletes passing
clean. They exist because every one of those was invisible in normal use: the checker kept
reporting a confident number while being wrong, and a checker that quietly lies is worse than
none. The suite builds throwaway fixtures in a temp dir and deletes them.

## Hard rules

- Never skip Review, Test, or Hand over on a skill you're keeping. Quick Build skips
  *planning*, never checking. Only a throwaway stops at Phase 6.
- Never test a skill that touches anything real against the real thing — sandbox first, and never
  hand a subagent someone's private data.
- A fix you never re-ran is a guess.
- Never create a `README.md` inside a skill folder.
- Edited skill-smith itself? Run the checker on skill-smith before you finish.
- If someone pushes back on a built skill, that's new information about the job, not a critique to
  argue with — go back and rewrite rather than defending the draft.
