---
name: playbook
description: Turn any repetitive workflow into a structured, reusable AI-powered playbook. Describe a task and get a step-by-step process you can run again and again.
---

# /playbook - AI Playbook Creator

## Description
Turn any repetitive workflow into a structured, reusable AI-powered playbook. Analyzes the current conversation to extract the workflow, then structures it into a step-by-step process you can run again and again. Saves the playbook in the current project and a copy in the user's playbook collection folder.

## Instructions

When the user invokes `/playbook`, follow this process:

### Phase 0: Resolve the Collection Folder

The collection folder is where the user keeps copies of all their playbooks (for example a synced Drive or Dropbox folder). Its path is stored in `~/.config/playbook/collection_dir` (one line, absolute path).

1. Read `~/.config/playbook/collection_dir`.
2. If the file exists and holds a path, use it. Do not ask again.
3. If the file is missing or empty, ask the user before building anything:
   > Where should I save a copy of your playbooks? Give a folder path for your playbook collection, or say "skip" to save in this project only.
   - If the user gives a path, expand `~`, write the absolute path to `~/.config/playbook/collection_dir` (create the folder if needed), and use it.
   - If the user says "skip", save in the project only for this run. Ask again next time.
4. If the user says to change the collection folder at any time, overwrite `~/.config/playbook/collection_dir` with the new path.

### Phase 1: Analyze Context

**Primary input: the current conversation.** Read the entire chat history leading up to the `/playbook` invocation. Extract:
- What task or workflow was being performed
- The steps that were taken (or discussed)
- Tools, files, commands, or resources that were used
- Decisions that were made and why
- The goal and final output of the work

If the user provides additional text alongside the command (e.g., `/playbook focus on the deployment steps`), use that to scope or refine what gets captured.

**Only ask clarifying questions if the conversation is too ambiguous to extract a clear workflow.** Questions are optional, not default. If the chat provides enough signal, go straight to building.

### Phase 2: Build the Playbook

Structure the playbook as a markdown file with this format:

```
# Playbook: [Name]

## Overview
One-sentence description of what this playbook accomplishes.

## When to Use
Brief description of the scenario or trigger for running this playbook.

## Inputs
- [ ] Input 1: description
- [ ] Input 2: description

## Steps

### Step 1: [Action Verb] - [Short Title]
**What:** Clear description of what to do in this step.
**How:** Specific instructions, prompts, or commands to execute.
**Output:** What this step produces.

### Step 2: [Action Verb] - [Short Title]
...

(Continue for all steps)

## Outputs
- Deliverable 1: description and format
- Deliverable 2: description and format

## Tips & Variations
- Variation or optimization suggestion
- Common pitfall to avoid
```

Guidelines for building steps:
- Each step should be **atomic**: one clear action, not a compound task
- Use **action verbs** to start each step title (Research, Draft, Analyze, Extract, Generate, Review, Format, etc.)
- Include specific instructions in the **How** section that are detailed enough for someone unfamiliar with the task to follow
- Keep steps in **logical dependency order**: later steps should build on earlier outputs
- Aim for **5-12 steps** for most playbooks. Simpler workflows can be 3-5. Complex ones can go up to 15, but break into sub-playbooks if it exceeds that
- Flag any steps that could be **parallelized** (run at the same time)
- Flag any steps that require **human review** before proceeding
- If specific commands, prompts, or code snippets were used in the conversation, include them verbatim in the relevant step's **How** section

### Phase 3: Save

- Filename: `playbook-[kebab-case-name].md` (e.g., `playbook-seo-blog-article.md`)
- **Location 1 (default):** The current working directory (the project folder). Always save here.
- **Location 2 (collection):** The collection folder from Phase 0, if one is set.

After writing Location 1, if a collection folder is set, run the save helper that ships with this skill:

```bash
bash "<this skill's folder>/scripts/save_copy.sh" "/absolute/path/to/playbook-name.md" "/path/to/collection-folder"
```

Do not report completion unless the command exits successfully and prints `PLAYBOOK_COPY_VERIFIED` (or `PLAYBOOK_COPY_SKIPPED` when the project folder is the collection folder). The helper copies the file and verifies that both copies are byte-for-byte identical.

After saving, print a summary:
- Playbook name
- Number of steps
- Every file path where it was saved
- Suggest the user can edit the file directly or ask for modifications

### Handling Modifications

If the user asks to modify an existing playbook:
1. Read the existing playbook file
2. Apply the requested changes
3. Save the updated version in the project
4. If a collection folder is set, run the save helper again
5. Summarize what changed and report every synchronized path

### Tone & Style
- Be direct and practical, no filler
- Write steps as if instructing a competent professional
- Use concrete language, not vague directives ("Analyze the top 5 competitors' pricing pages" not "Do some research")
- Keep the playbook self-contained: someone should be able to run it without additional context
