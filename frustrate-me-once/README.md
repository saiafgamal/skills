# frustrate-me-once

Stop correcting Claude for the same mistake twice.

## What does it do?

Sometimes Claude makes a mistake, you correct it, and a few days later it makes the same mistake again. Saying "please be careful" does not fix it, because Claude forgets.

This skill turns your correction into a **lasting fix**. You type `/frustrate-me-once`. Claude looks at this chat and your past chats, finds the mistake you keep correcting, and suggests a rule or an automatic check so it does not happen again. Nothing changes until you say yes.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/how-it-works-dark.svg">
  <img alt="How it works: Claude repeats a mistake, you type /frustrate-me-once, Claude finds the mistake in your chats and suggests a lasting fix. If you ask for changes, it suggests again. When you approve, Claude installs and tests the fix." src="assets/how-it-works-light.svg">
</picture>

## When to use it

Use it when you feel "I already told you this." Some examples:

- **Writing style.** You asked Claude many times not to use a word or a symbol, and it still does.
- **"Done" but not done.** Claude said the website was updated, but the live page still showed the old version.
- **Wrong place.** Claude edited files in the wrong folder, branch, or account.
- **Private notes in client work.** Internal comments ended up in a document for a client.
- **Missing links.** You keep asking "where is the file?" because Claude did not give the path or link.

Do not use it for a one-time slip. Use it when the same problem comes back.

## How the fix gets stronger

There are three kinds of fixes. Claude starts with the lightest one that will work.

If a rule for this mistake already exists and Claude broke it anyway, writing the same rule again will not help. So Claude moves one step up to a stronger fix.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/fix-ladder-dark.svg">
  <img alt="Fix strength ladder: if there is no rule yet, start with the lightest fix. If a rule exists but Claude broke it, go one step stronger. Step 1 is a memory note that Claude recalls when relevant. Step 2 is a CLAUDE.md rule that Claude reads at the start of every session. Step 3 is a hook, an automatic check Claude cannot skip." src="assets/fix-ladder-light.svg">
</picture>

| Fix | What it is | Good for |
|-----|------------|----------|
| **Memory note** | A short note Claude recalls when the topic comes up. | Preferences and judgment calls. |
| **CLAUDE.md rule** | A rule Claude reads at the start of every session. | Rules that must always apply. |
| **Hook** | A small script that runs automatically and blocks or flags the mistake. | Mistakes a computer can check, like a banned word or a missing link. |

For tasks where two files must stay the same, Claude can also add a script or a checklist.

## Install

1. Download this repo, or copy the `frustrate-me-once` folder.
2. Put the folder in your Claude Code skills folder:

   ```bash
   cp -R frustrate-me-once ~/.claude/skills/
   ```

3. Start a new Claude Code session. The skill is ready.

You need Python 3 for the chat scanner. Most Macs already have it.

## How to use it

1. When Claude repeats a mistake, type `/frustrate-me-once` in the same chat.
2. To point at the problem, add a note. Example: `/frustrate-me-once you keep forgetting the live link`.
3. Read Claude's suggestion. It shows what went wrong, the proof from your chats, and the fix it wants to add.
4. Say "yes" to install it, or tell Claude what to change.
5. Claude installs the fix and shows you that the old mistake is now caught.

## What the suggestion looks like

```markdown
## Failure Pattern
- What happened: Claude said the page was live, but the site showed the old version.
- Evidence: 3 chats in the last 2 weeks.
- Existing guardrail? A memory note exists and was broken, so go one step stronger.

## Recommended Fix
- Tier: hook
- After every push, a hook reminds Claude to open the live page and check it.
- How I will verify: run the hook on the old push and show that it now fires.
```

## Files in this folder

| File | What it does |
|------|--------------|
| `SKILL.md` | The instructions Claude follows. |
| `scripts/extract_failure_signals.py` | Scans your past chats (English and Arabic) for corrections and repeated requests. |
| `agents/openai.yaml` | Name and short description for Codex. |
| `assets/` | The diagrams on this page. |
