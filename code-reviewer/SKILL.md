---
name: code-reviewer
description: Reviews a Python source file against a structured checklist and suggests concrete fixes. Use when the user asks for a code review, quality check, or feedback on a .py file before submit or merge.
---

# Code Reviewer

Instructions-only skill. No scripts required. Use `python` only if you later run tests the user requests.

See [examples.md](examples.md) for a sample file with known issues.

## Rules

- Review only files the user provides or paths they name; do not scan the whole disk.
- Do not auto-edit the user's file unless they explicitly ask to apply fixes.
- Do not claim tests passed unless you ran them and saw output.
- Cite line numbers or short quotes from the file when flagging issues.

## Workflow

1. Read the target Python file in full (or the path the user gives).
2. Walk the checklist below in order. For each item, note pass, fail, or not applicable.
3. Classify each issue:
   - **Critical** — bugs, security, data loss risk
   - **Suggestion** — readability, structure
   - **Nice** — style, minor optimizations
4. **Stop and report** using the template below. End with up to three prioritized fixes.

## Checklist

1. **Imports** — unused imports removed; stdlib vs third-party grouped
2. **Entry point** — `if __name__ == "__main__":` guards CLI behavior where appropriate
3. **Errors** — specific exceptions; no bare `except:`; failures logged or returned clearly
4. **I/O** — paths validated; files closed (context managers); no silent swallow of errors
5. **Security** — no `eval`/`exec` on user input; no hard-coded secrets; SQL parameterized if present
6. **Types & names** — functions do one thing; names match behavior
7. **Tests** — if a `tests/` folder exists nearby, note whether obvious cases seem covered (do not invent coverage)

## Report template

```markdown
# Code review: <filename>

## Summary
One paragraph overall assessment.

## Checklist
| Item | Status | Notes |
|------|--------|-------|
| Imports | pass/fail/n/a | ... |
| ... | | |

## Findings
### Critical
- ...

### Suggestions
- ...

### Nice to have
- ...

## Top 3 actions
1. ...
2. ...
3. ...
```