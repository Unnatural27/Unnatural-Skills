# House template for skills built by skill-smith

Structure blended from Anthropic's guidance (frontmatter + progressive disclosure) and a
workflow-capture shape (inputs / steps / examples / edge cases). Adapt sections to fit —
but never drop Examples or Edge cases.

**The description has two patterns — pick the one matching the Auto/On-call answer from Phase 2.**
Using the wrong one is the most common build mistake, because the Auto pattern reads like the
"normal" way to write a description and will quietly make an On-call skill fire on its own:

- **Auto** — name the job, then list the phrases that should pull it in:
  `[What it does in one clause.] Use when [the owner] says "phrase 1", "phrase 2", "phrase 3", or [situation]. [File types if relevant.] Not for [neighboring job] — that's [other-skill].`
- **On-call** — name the job precisely and name the command. **No "use when the user says…" list** —
  conversational triggers are exactly what makes a skill fire unprompted:
  `[What it does, stated exactly.] Run it with /[skill-name]. [What it handles and what it deliberately leaves alone.] Not for [neighboring job] — that's [other-skill].`

**The other four frontmatter lines are optional and default to off.** Write only the ones Phase 4's
rules call for, and delete the rest — a line you're unsure about is a line to leave out.

```markdown
---
name: [kebab-case-name]
description: [Auto or On-call pattern from above — not both.]

# Optional — keep only what applies, delete the rest:
disable-model-invocation: true   # On-call only. The hard lock: Claude can't fire it, only /name can.
context: fork                    # Reads a lot to answer a little. NOT for skills that ask questions mid-run.
agent: Explore                   # Only with context: fork, and only if the skill never writes anything.
allowed-tools: Read, Grep, Glob  # Fence for pure readers. Omit if the skill writes or runs anything.
---

# [Skill Name]

[1–3 sentences telling future-Claude the job. If the skill talks to a person, remind it: plain
words, say where files live and what they're called, options with a recommended default.]

## Important
[Only if there are must-do rules — put them here, at the top, not buried.]

## Inputs this skill expects
- [Input 1 — what it is, where it comes from]
- [Input 2]
- [If an input is missing: ask them / assume this default (from the Phase 2 interview)]

## Steps
1. [Imperative action — exact command or file path, and what to check afterward]
2. [Next action]
3. [...]

## Output format
[Exactly what to hand back. If it's a doc, show the structure. If it's a file, say the full
path and filename. If it's a message to a person, show the shape.]

## Examples

### Example 1 — the normal case
**Input:** [realistic input]
**Output:** [what the skill should produce]

### Example 2 — an edge case
**Input:** [a tricky or malformed input]
**Output:** [expected handling]

## Edge cases and rules
- If [edge case], do [behavior].
- Never [the must-never rule from the interview].
- Always [the must-always rule].

## Testing this skill
[ONLY for a skill that TOUCHES ANYTHING REAL — it changes something that already exists,
reaches outside the machine, or reads private data. Delete this section otherwise.
Name the test seam and, first, the one setting that stops a test writing to the real target:
"--source points it at a different folder; leave --dest OFF so the destination follows the
source and a test can't tidy into the real one. --dry-run prints and changes nothing."
For a prose-only skill, name the input a tester should override instead.]

## Common errors
- [Error you might hit] → [cause] → [fix]
```

## Rules of thumb when filling this in

- Steps get exact commands/paths, not vibes. "Run `npx svgo <file>` and confirm the file
  shrank" — not "optimize the SVG."
- If the body outgrows ~500 lines, move the bulk to `references/` and link it.
- If any step is a mechanical check (sizes, formats, counts), write it as a `scripts/` script.
- Two examples minimum. One must be an edge case. No skill ships shorter than 30 lines.
- Reversibility: skills that modify someone's files must back up or use the Trash, never
  hard-delete.
- Triggering is a per-build choice (Auto vs On-call) — use the matching description pattern above.
  An On-call skill gets both levers: `disable-model-invocation: true` is the hard lock, and the
  narrow description keeps it from crowding its neighbours in Claude's list.
- If the skill **touches anything real** — changes something that already exists, reaches outside
  the machine, or reads private data — it needs a **test seam** and the "Testing this skill"
  section. Without one it can only ever be tested on live data.
- Explain why, don't just bark rules: a step with its reason attached gets applied sensibly to
  cases you didn't foresee. Prefer "do X, because Y" over "ALWAYS DO X". Keep genuinely hard
  constraints firm — just say what makes them hard.
