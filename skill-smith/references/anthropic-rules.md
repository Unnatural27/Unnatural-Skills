# Anthropic's skill-building rules — the checklist

Distilled from Anthropic's published guidance on building skills for Claude (the skill-authoring
guide, Jan 2026). Read this before Phase 3 — a Planned Build hands it to the plan reviewer as the
standard they review against, so you need it before that point, not at build time. In Phase 6,
`scripts/check-skill.py` walks the mechanical boxes for you; what's left here is the judgement.

## Hard requirements (skill breaks silently if violated)

- [ ] File is named exactly `SKILL.md` — case-sensitive.
- [ ] Folder name is kebab-case: no spaces, underscores, or capitals.
- [ ] Skill name does NOT start with "claude" or "anthropic" (reserved).
- [ ] No `README.md` inside the skill folder — documentation goes in `SKILL.md` or
      `references/`. (A convention, not a breakage; a skill distributed as a GitHub repo is
      expected to keep a repo-level README for human readers.)
- [ ] YAML frontmatter has `name` and `description`.
- [ ] Description is under 1024 characters and contains no `<` or `>` characters.

## The description line (the #1 failure point)

The description is the ONLY part always loaded — it alone decides whether the skill ever fires.

- [ ] Says WHAT the skill does.
- [ ] Says WHEN to use it. *(The Auto/On-call split below is house.)* **For an Auto skill** that means 3+ specific phrases the user would
      actually say. **For an On-call skill** the phrases come out and precision about the job
      replaces them — see the two triggering modes below; listing conversational triggers is
      exactly what makes a skill fire when you asked it not to.
- [ ] Mentions file types if relevant (".pdf", ".svg", ".mov"…).
- [ ] Has a negative trigger ("Not for…") if it could collide with a neighboring skill.
- [ ] Not vague. "Helps with projects" never triggers. Specific beats vague in both modes.

### Two triggering modes — ask on every build  *(house, not Anthropic)*

How a skill fires is a per-skill choice, asked every build (Phase 2) and never silently defaulted —
skills get shared with teammates, so each person picks on purpose:
- **Auto** — Claude reaches for the skill on its own when a matching job comes up. Write the
  description trigger-rich and a little eager: what it does + the phrases/situations that should
  pull it in.
- **On-call** — the skill runs only when someone types `/skill-name`. Write the description precise
  and restrained: accurate and findable, but without "use this automatically / whenever…" language.

On-call is a hard lock, and it takes both halves. The frontmatter line
`disable-model-invocation: true` is the guarantee — Claude cannot reach for the skill on its own,
only `/skill-name` runs it. The narrow description is the second half: without it the skill still
*appears* in Claude's list looking relevant, muddying its neighbours even though it can't fire.
Write both, and match the description to whichever mode was chosen.

## Structure (progressive disclosure — three loading levels)

1. Frontmatter — always in context. Keep it lean.
2. SKILL.md body — loaded only when the skill fires. Keep under 5,000 words (Anthropic's
   figure); we also hold to ~500 lines *(house)*.
3. `references/` files — pulled in only when the body links to them. Put bulk here.

- [ ] Body is focused; big reference material moved to `references/` and linked.
- [ ] Deterministic validation is a `scripts/` script, not prose ("code is deterministic; language interpretation isn't").
- [ ] Optional folders only if needed: `scripts/` (executable code), `references/` (docs), `assets/` (templates, fonts, icons).

## Writing instructions that get followed

- [ ] Specific and actionable — exact commands and what to check, never "validate the data."
- [ ] Critical instructions at the TOP; use `## Important` / `## Critical` headers for must-dos.
- [ ] Error handling included: common error → cause → fix.
- [ ] Planned around 2–3 concrete use cases (trigger → steps → result) before writing.
- [ ] Reasons given, not just orders — see below.

### Explain why, don't just bark rules  *(house)*

Future-Claude follows reasoning better than rote commands. A step that carries its *why* gets
applied sensibly to cases the author never foresaw; a bare order gets followed literally or
skipped. Write "back up first, because the running app rewrites the whole file and will clobber
your edit" rather than "ALWAYS BACK UP." Stacking ALL-CAPS ALWAYS/NEVERs or rigid scaffolding is a
yellow flag — reframe and give the reason instead. Genuinely hard constraints (safety,
reversibility, exact filenames) still stay firm; just say what makes them hard. This governs the
skills being built — skill-smith's own mechanical guardrails stay as they are.

## Testing (three areas)

1. **Triggering** — fires on obvious requests AND paraphrases; stays silent on unrelated ones.
2. **Functional** — correct outputs, edge cases handled, errors handled.
3. **Comparison** — the skill beats what Claude does with no skill at all. If it doesn't, it's noise.

Test with **fresh eyes** *(house method)*: spawn a subagent given only the skill folder + a realistic fake input
(no other context) and have it run the skill and report whether the steps worked and whether the
description alone said when to use it. The author always knows too much to test triggering honestly.

Debug trick: ask Claude "When would you use the [name] skill?" — it can only quote the
description, which shows exactly what's missing.

- Under-triggering → add detail/keywords to the description.
- Over-triggering → add negative triggers, be more specific.

## Distribution notes

- Claude Code (global): folder in `~/.claude/skills/` — the default install. (Per-project:
  `<project>/.claude/skills/` works the same way, visible only inside that project.)
- claude.ai: zip the FOLDER (not the SKILL.md file — a lone SKILL.md uploads fine and then never
  triggers, which is why this gotcha earns a line), upload in Settings → Capabilities → Skills.
- Skills are an open standard — the same folder works across Claude.ai, Claude Code, and the API.

---

# House additions — NOT from the Anthropic guide

Most of what's above is distilled from Anthropic's published guide; everything below this line is
**skill-smith's own house practice**, learned from real builds that broke in specific ways. Held to
the same standard when building, but a plan reviewer should know the difference: these are our
rules, not the vendor's, and they can be argued with on their merits.

**Several things above the line are also house** — marked *(house)* where they appear. Verified
against the source, these are ours and not Anthropic's: the Auto/On-call split and everything about
how a skill is *chosen* to fire; the scoping of the "3+ phrases" rule to Auto skills; the ~500-line
body cap (the guide gives a 5,000-word limit and no line count); the fresh-eyes-subagent testing
method; the whole "explain why, don't just bark rules" section; and the zip-the-folder gotcha.
Anthropic's guide describes what a valid skill *is*; most of how we decide to build one is ours. If
you're a reviewer weighing a rule, that distinction is the point — house rules can be argued with
on their merits.

## Testing anything that can change real data (house)

- [ ] **Sandbox before you test.** If the skill **touches anything real** — changes something that
      already exists, reaches outside the machine, or reads private data — build a throwaway
      stand-in first and point the tester at it. One bug in a test run is a real bug in real data.
      Tell the tester in writing what it must not touch. Where the input is private, the stand-in is
      realistic *fake* data, never a copy of theirs.
- [ ] **The seam comes first.** Sandboxing only works if the skill has a test seam — a
      `--source`/`--dest`/`--dry-run` argument, or, for a prose-only skill, a named target input
      that defaults to the real path but can be pointed elsewhere. Build it at build time; you
      cannot bolt one on while trying to test safely.
- [ ] **Document the seam in the skill's own SKILL.md**, not only in a code comment. The person
      testing the skill reads the skill, not the source.

*Why this exists:* one early build (a screenshot-tidying skill) grew its seam only in a Python
docstring, and the fresh-eyes tester had to read the source to find it. Before that, the same
build's plan review caught a recursive scan that would have swept 60 archived files out of five
folders in one irreversible pass — found on paper, before any code ran.

## Closing the loop (house)

- [ ] **Re-verify after fixing.** A fix you never re-ran is a guess; a review you responded to but
      never re-checked is a review you half-did.
- [ ] **Re-run on a fresh input**, not the failing case you just wrote into the skill's Examples —
      that only proves the example reproduces, which is marking your own answer key.
- [ ] **Stop when a round produces only cosmetic findings.**
- [ ] **Clean up** every sandbox, fixture, and throwaway skill the test created before moving on.

*Why this exists:* on that same build, ten findings from the fresh-eyes run were fixed and then
never re-checked by anyone but their author — the exact thing "you can't correct your own homework"
is supposed to prevent.

## Two passes, not one (house)

Reading a skill and running it fail in different ways, so they are separate reviews by separate
subagents. Proven on that same early build: the read-through found code defects (a partial-move bug,
uncaught exceptions, a description that had drifted to the wrong triggering style) while the
run-through found documentation defects (undocumented flags, no verification step, an instruction
contradicting the script). The overlap between the two was essentially nil — merging them loses
half the findings.
