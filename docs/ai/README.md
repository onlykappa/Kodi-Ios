# For AI agents and auditors

This project is built with AI coding agents. This page lists everything that steers them, so you can read it
yourself or point your own agent at it and ask what it would be told to do.

| What | Where |
| --- | --- |
| Rules every agent follows (session protocol, no merge or release without the owner, UI policy) | [AGENTS.md](../../AGENTS.md) |
| Claude Code entry file (imports AGENTS.md) | [.claude/CLAUDE.md](../../.claude/CLAUDE.md) |
| The UI policy all design work must follow | [docs/design/APPLE-UI-POLICY.md](../design/APPLE-UI-POLICY.md) |
| Where each skill comes from and how it is updated | [docs/design/apple-ui-resources.md](../design/apple-ui-resources.md) |
| Project skills (Claude Code) | `.claude/skills/` |
| Vendored Apple HIG and Liquid Glass references (Codex and others) | `.agents/skills/` |
| Plan, progress, issues and decisions | [ROADMAP.md](../../ROADMAP.md), [PROGRESS](../PROGRESS.md), [ISSUES](../ISSUES.md), [DECISIONS](../DECISIONS.md) |

`AGENTS.md` stays at the repository root because Codex and other agents look for it there. Claude Code's file lives
in `.claude/` to keep the root tidy.

Agents never merge, release or publish an IPA without the owner's approval. Private backups, keys, tokens and
account state stay out of Git, and `python3 -B scripts/check_project.py` enforces that before every commit.
