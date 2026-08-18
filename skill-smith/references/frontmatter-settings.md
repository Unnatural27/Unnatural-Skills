# The optional frontmatter settings — when to write each

Every skill's `SKILL.md` opens with a settings block between `---` lines. `name` and `description`
are required. The four below are **optional and default to off** — a skill that needs one and
doesn't say so silently gets the plain behaviour.

Decide each by the rules here. **Don't add interview questions for them** — they're plumbing, not
taste, and the interview is already the longest part of a build. Phase 7's hand-over reports
whichever ones you switched on, so the owner still finds out.

---

## `disable-model-invocation: true`

The hard On-call lock. Claude cannot reach for the skill on its own; only typing `/skill-name` runs
it.

**Write it** whenever Phase 2's answer was **On-call**.

**Never write it** on an Auto skill — it makes the skill unreachable except by typing the command,
which is the exact opposite of what Auto means.

Pair it with the On-call description pattern. The lock is the guarantee; the narrow description is
the belt-and-braces half. Without the narrow description the skill still *appears* in Claude's list
looking relevant, which muddies neighbouring skills even though it can't fire. Write both.

---

## `context: fork`

Runs the skill in a subagent. Its working noise — every file it opens, every search it runs — never
lands in the person's conversation. Only the result comes back.

**Write it** when the skill **reads a lot to answer a little**: it opens several `references/`
files, sweeps a folder, or researches before replying.

**Never write it** when the skill is a conversation. Anything that interviews, shows a menu, asks a
question mid-run, or reports progress as it goes needs the main thread — forked, those questions
have nobody to ask. Skill-smith itself is the example of a skill that must never be forked.

Close calls: a skill that reads three reference files and then asks one question is **not** forked
— the question wins. Splitting the reading into its own forked skill is usually over-engineering
for the size of skill this factory builds.

---

## `agent: Explore`

Picks which kind of subagent runs a forked skill. Explore is the read-only searcher.

**Write it** only alongside `context: fork`, and only when the forked work is pure read-and-report.

**Never write it** on a skill that writes, moves, or runs anything — the read-only toolset makes it
fail mid-run. Leave it off and the fork gets the general-purpose agent, which is the safe default.

---

## `allowed-tools`

A fence listing the only tools the skill may use, e.g. `allowed-tools: Read, Grep, Glob`.

**Write it** when the skill has no business writing or running anything — skills that summarise,
audit, advise, or explain. Cheap insurance.

**Leave it off when in doubt.** An over-tight fence doesn't fail at build time; it fails at the
worst moment, mid-run, in front of the person using it. A missing fence on a read-only skill is a
small miss. A wrong fence on a working skill is a broken skill.

---

## `user-invocable: false`

Exists (Claude-only, no slash command), but **skill-smith doesn't write it**. A skill nobody can
type is a skill nobody can test, demo, or hand over — and the hand-over is the point.

---

## How to describe these to the person

Effect, not setting name. They never chose these, so the words have to stand alone:

- forked → *"this one works off to the side — it reads a lot, and you'll only see the answer, not
  the digging"*
- locked → *"it only runs when you type `/name`; it can't start on its own"*
- fenced → *"it can only read; it can't change or write anything"*

Nothing switched on → say nothing. No roll-call of defaults.
