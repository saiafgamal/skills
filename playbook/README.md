# playbook

Turn a task you just did with Claude into a step-by-step guide you can use again.

## What is a playbook?

A playbook is a short recipe for a task you do often. It lists what you need, the steps in order, and what you get at the end.

You do a task once with Claude. Then you type `/playbook`. Claude reads your chat and writes the recipe for you. Next time, you give Claude the playbook and it does the same task the same way. You do not explain it again.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/how-it-works-dark.svg">
  <img alt="How it works: you finish a task with Claude, type /playbook, Claude reads the chat and writes the steps as a playbook, saves it in your project folder and a copy in your collection folder, and next time you give the playbook to Claude to repeat the task." src="assets/how-it-works-light.svg">
</picture>

## When to use it

Use it when you did something with Claude that you will do again. Some examples:

- **Weekly report.** You pulled numbers from a few places and wrote a summary. Save the steps, and next week takes minutes.
- **Blog post.** You researched a topic, wrote an outline, drafted, and edited. Save the process so every post follows it.
- **New project setup.** You created folders, installed tools, and set up config files. Save it, and the next project starts the same way.
- **Client onboarding.** You sent a welcome email, made a shared folder, and booked a kickoff call. Save the checklist so you do not miss a step.
- **Bug fix routine.** You reproduced a bug, found the cause, fixed it, and tested it. Save the routine for the next bug.

Do not use it for one-time tasks. If you will not do it again, you do not need a recipe.

## Install

1. Download this repo, or copy the `playbook` folder.
2. Put the folder in your Claude Code skills folder:

   ```bash
   cp -R playbook ~/.claude/skills/
   ```

3. Start a new Claude Code session. The skill is ready.

## How to use it

1. Do a task with Claude, from start to end.
2. Type `/playbook` in the same chat.
3. To focus on one part, add a note. Example: `/playbook only the deployment steps`.
4. Read the file Claude makes. Change anything you want, or ask Claude to change it.

Claude asks questions only when the chat is not clear enough to write the steps.

## Where your playbooks are saved

Every playbook is saved in the folder you are working in. The file name looks like `playbook-weekly-report.md`.

You can also keep a copy of all your playbooks in one place: your **collection folder**. This can be any folder, for example a Google Drive or Dropbox folder that syncs between your computers.

The first time you use `/playbook`, Claude asks where your collection folder is. It remembers your answer. You do not see the question again.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/where-it-saves-dark.svg">
  <img alt="Where it saves: when you type /playbook, Claude checks if a collection folder is saved. On the first run it asks where to save a copy. If you give a folder, Claude remembers it. If you say skip, it saves in the project folder only and asks again next time. Then it saves the playbook in your project folder, copies it to the collection folder, and checks that both copies are the same." src="assets/where-it-saves-light.svg">
</picture>

- **To change the collection folder:** tell Claude "change my playbook collection folder to ...".
- **To see the saved folder:** open `~/.config/playbook/collection_dir`. It holds one line, the folder path.

## What a playbook looks like

```markdown
# Playbook: Weekly Report

## Overview
Make the weekly team report from the sales sheet and the support inbox.

## Inputs
- [ ] Sales sheet link
- [ ] Date range for the week

## Steps

### Step 1: Collect - Pull the sales numbers
**What:** Get total sales and top 5 products for the week.
**How:** Open the sales sheet, filter by the date range, copy the totals.
**Output:** A short table of numbers.

### Step 2: Write - Draft the summary
...

## Outputs
- Weekly report in Markdown

## Tips & Variations
- Check the date range first. Wrong dates are the most common mistake.
```

## Files in this folder

| File | What it does |
|------|--------------|
| `SKILL.md` | The instructions Claude follows. |
| `scripts/save_copy.sh` | Copies the playbook to your collection folder and checks the copy is correct. |
| `agents/openai.yaml` | Name and short description for Codex. |
| `assets/` | The diagrams on this page. |
