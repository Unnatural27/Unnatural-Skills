# Tune-up playbook — read before editing an existing skill

A tune-up is a build that starts from an existing skill instead of a blank folder. It **backs up
and edits real files**, which is why it has its own rules; the other three modes never need them.
Phases 5 (Review), 6 (Test) and 7 (Hand over) still apply afterwards exactly as written in
`SKILL.md`.

- **First: is this their skill?** A Tune-up backs up and *edits*. If the folder came from
  GitHub, a colleague, or a download — anywhere but their own building — stop and say so:
  editing a stranger's skill silently forks it, and the next update from its author collides with
  changes nobody remembers making. Read it and tell them what's wrong instead — a diagnosis, not an
  edit. Only carry on if they say to.
- **Back up first** to `~/.claude/skill-backups/<name>-<YYYY-MM-DD>/`, before editing anything.
- **Diagnose triggers first.** Reading only the description, ask "when would I use this?" Whatever
  it doesn't say, future-Claude doesn't know. Under-triggering → add the missing phrases, keywords,
  and file types. Over-triggering → narrow it and add "Not for…".
- **If you're rewriting the description, confirm Auto vs On-call first** (Phase 2's question). The
  two styles are different sentences; you can't write the line correctly without knowing which.
- **Run the checker** — same command as Phase 6 step 5, with the `--fires` flag matching what
  they just chose. It catches the silent breakers (wrong filename, a stray `README.md`, angle
  brackets, a name that doesn't match its folder) and, with `--fires`, a description that doesn't
  match how the skill is meant to fire — the most likely thing a tune-up gets wrong.
- **Check the body still meets the build bar:** reasons rather than bare orders, 2+ examples with
  one an edge case, and — if the tune-up made the skill touch anything real (change something
  existing, reach outside the machine, or read private data) — the test seam and "Testing this
  skill" section from build rule 9 in `references/build-rules.md`. A tune-up can quietly give a
  read-only skill a way to change,
  send, or read something it couldn't before, and you cannot bolt a seam on afterwards while
  trying to test it safely.
- **Remind them** they can always force any skill with `/its-name`.
- **Then re-run Phases 5–7.** A skill already in their catalog gets its entry *updated*, not added
  twice, and a tune-up that changed real behaviour needs its handover document updated **if it has
  one** — a stale page lies. Don't write one that never existed. For a throwaway, stop after Phase 6
  as usual.
