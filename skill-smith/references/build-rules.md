# Build rules 5–9 — read before writing the skill folder

Phase 4 steps 1–4 live in `SKILL.md` (collisions, folder, SKILL.md, the description). These are the
rest: the settings, the shape, the house style, and the rule that only bites when a skill touches
something real.

5. **Set the optional frontmatter lines deliberately** — `disable-model-invocation`, `context: fork`,
   `agent`, `allowed-tools`. All default to off, so a skill that needs one and doesn't say so
   silently gets the plain behaviour. Two you'll hit most builds: write
   `disable-model-invocation: true` whenever Phase 2's answer was **On-call** (never on an Auto
   skill), and write `context: fork` when the skill **reads a lot to answer a little** — but never
   when it interviews, shows a menu, or asks anything mid-run, because a forked skill has nobody to
   ask. Read `references/frontmatter-settings.md` for the other two and the close calls. Decide
   these by rule, not by asking — Phase 7 reports whichever you switched on.
6. **Keep it lean — and if it has stages, build it as an orchestrator.** Bulk goes in
   `references/`. Deterministic checks (validation, math, formats) become a `scripts/` script —
   code is reliable, interpretation isn't. **The test: can a reader scan `SKILL.md` in under a
   minute and know what happens?** If not — or if the skill runs more than about three distinct
   stages — split it. `SKILL.md` keeps only the trigger, the pipeline as numbered steps, and the
   one or two rules that most protect quality. Each stage's detail (checklists, vocabularies,
   output formats, templates) moves to its own `references/<stage>.md` that loads **when that
   stage runs, not before**. Nobody — human or model — should be carrying the grading rules in
   their head while still doing step one. Anthropic's ~5,000-word cap on `SKILL.md` is the
   ceiling; attention is the real bar, and it runs out first.
7. **House style:** plain words, say where files live and what they're called, options with a
   recommended default, reversible actions (Trash over delete, backup before overwrite).
8. **Overwriting an existing skill?** Copy the old folder to
   `~/.claude/skill-backups/<name>-<YYYY-MM-DD>/` first, and say where it went.
9. **If the skill touches anything real, build a test seam and document it.** ("Touches anything
   real" = it changes something that already exists, reaches outside the machine, or reads private
   data. That one definition drives Phase 6 too.) With a script: `--source`/`--dest` to redirect the
   target, plus `--dry-run`. Without one: make the target an explicit named input that defaults to
   the real path but can be pointed elsewhere — a path hardcoded in prose can only ever be tested on
   real data. Then write the **"Testing this skill"** section of the SKILL.md (the template has the
   slot), naming the one setting that stops a test writing to the real target. Whoever tests it
   reads the skill, not the source.
