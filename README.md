# Unnatural Skills

Skills built for **Claude Code** — free to use, MIT licensed.

Everything here is self-contained: no accounts, no API keys, no paid services.

---

## Skills

A **skill** is a folder Claude reads that teaches it to do one job the same way every time.

| Skill | What it does | Guide |
|---|---|---|
| [`skill-smith`](skill-smith) | A skill factory — turns a workflow you keep repeating into a proper skill. Interviews you, writes it, tests it with a fresh-eyes agent, and tells you how to run it. | [How to use it](skill-smith-how-to.md) |

### Installing a skill

**Claude Code — the easy way.** Open Claude Code and paste this in:

> Install the skill-smith skill from https://github.com/Unnatural27/Unnatural-Skills into my
> skills folder, then confirm it's there.

Then quit Claude Code and open it again — new skills are only picked up on start.

**Claude Code — by hand.** Download this repo (green **Code** button → **Download ZIP**) and
unzip it, then from inside that folder:

```bash
mkdir -p ~/.claude/skills/skill-smith
cp -R skill-smith/. ~/.claude/skills/skill-smith/
```

(Two lines so it is safe to re-run for an update. A plain `cp -R skill-smith
~/.claude/skills/skill-smith` run twice nests a `skill-smith/skill-smith`, which then
won't load.)

**claude.ai**

Zip the skill's **folder**, then upload it under Settings → Capabilities → Skills.

> ⚠️ Zip the *folder*, not the `SKILL.md` file inside it. Zipping the lone file uploads without
> an error, but the skill then never triggers.

Each skill has its own how-to page with the details — start there.

---

## Licence

[MIT](LICENSE) — use it, change it, ship it. Just keep the copyright notice.
