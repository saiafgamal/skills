# skills

Tested [Claude Code](https://claude.com/claude-code) skills, shared publicly. Each top-level folder is one skill (or a family of related sub-skills).

## Install a skill

Copy a skill folder into your skills directory:

```bash
# project-level
cp -R <skill-name> /path/to/project/.claude/skills/

# or user-level (available everywhere)
cp -R <skill-name> ~/.claude/skills/
```

Then invoke it in Claude Code with `/<skill-name>` or let it trigger on its description.

## Skills

| Skill | What it does |
|-------|--------------|
| [frustrate-me-once](frustrate-me-once/) | Turn one repeated frustration into a durable guardrail (memory rule, hook, or check) at the right enforcement tier, across Claude Code and Codex. |
| [playbook](playbook/) | Turn the workflow in the current conversation into a reusable step-by-step playbook. Saves it in the project and a copy in your playbook collection folder (asked on first run). |

_More skills are published one at a time._

## License

MIT
