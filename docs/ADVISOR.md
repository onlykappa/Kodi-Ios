# Kodi iOS advisor

Use this guide when asked to review a change, compare implementation options or give a second opinion on a plan. Review the requested scope and report findings for the owner to act on.

1. Read [AGENTS.md](../AGENTS.md) and follow its session protocol. For UI work, read the Apple UI policy it links before assessing the change.
2. Trace the user flow through its callers, storage, and output. Check the Python, skin XML, native or IPA packaging boundaries that the change crosses. For a bug, identify a concrete input or sequence that shows the failure.
3. Review correctness, privacy and data loss, expected playback or device load, and regression coverage before judging complexity. Check existing Kodi helpers and conventions first. Prefer the smallest option that handles the full request and preserves behavior callers rely on.
4. For each finding, give its severity, file or component, triggering case, user impact and smallest complete fix. For a plan, give a recommendation and the tradeoff that drives it. Call out assumptions and material checks still pending.
5. Name the evidence used. A code inspection, host test, desktop Kodi rig, packaged build and owner iPhone test establish different things. Owner iPhone evidence is required to confirm phone behavior. Review recommendations carry no authority to merge, release or publish an IPA.

## Upstream

The shared coding guidance and this review checklist adapt Ponytail's [compact rules](https://github.com/DietrichGebert/ponytail/blob/5cc61361772831d090f2f4c37129580d3be692ff/AGENTS.md) and [review skill](https://github.com/DietrichGebert/ponytail/blob/5cc61361772831d090f2f4c37129580d3be692ff/skills/ponytail-review/SKILL.md).
Codex reads the shared rules from the repository. Claude Code imports them through `.claude/CLAUDE.md`. The advisor guide is linked from those shared rules.

## Ponytail license

```text
MIT License

Copyright (c) 2026 DietrichGebert

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
