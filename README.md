# Harry

[![npm](https://img.shields.io/npm/v/opencode-harry)](https://www.npmjs.com/package/opencode-harry)

A linter for the prose your coding agent writes: comments, commit messages, PR bodies, names, error messages.

Agent output is often correct and unreadable. Harry checks it while you work, so reviewers spend their time on the logic instead of on `const data` and comments that repeat the code.

## Install

Needs Python 3.11 or newer.

```bash
opencode plugin add opencode-harry
```

Restart opencode afterwards.

## What it does

When a turn changes the diff, Harry lints it and hands the findings to the agent, which fixes them. You get a count above the composer and a panel with the details.

Nothing blocks. If a finding is wrong, keep going and fix the rule.

## What it catches

```
$ /harry
  name_pronoun:5  `data` is a pronoun. Name what it holds.
```

- comments that restate the code
- commit subjects in past tense, or over fifty characters
- pronouns used as names: `data`, `temp`, `result`
- `flag` used as a boolean name
- docstrings that only say `Returns the result`
- `const fetchTimeout` with no unit
- error messages that only say `Failed to load`
- commented-out code
- bare TODOs, and catches that swallow silently or only log
- test names that say `works` or start with `should`
- commit bodies that open with `This commit`

## Commands

- `/harry` lints now, without waiting for a turn.
- `/harry-review` runs the four judged rules on the current diff comments. Costs a model call.
- `/harry-open` opens the rules, `/harry-reload` re-reads them after an edit.
- `/commit` lints the staged diff, offers three subjects, and commits the one you pick. Harry also offers this when a turn ends clean with something staged.
- `/harry-status` shows whether it is loaded, `/harry-update` reinstalls.
- `/harry-goldens` builds a test set from this project, `/harry-eval` runs it. See [EVALS.md](EVALS.md).

## Rules

`rules/writing_styles.md`. Edit them. Settings has a Harry section for turning injection and the automatic check off.

Word tables and patterns — detritus, stiff words, vague names, units — live in `graders/lexicon.py`. The grader logic is in `graders/deterministic.py`.

The rules are global. Test sets are not: `/harry-goldens` writes `.harry/` in the project, so switching projects switches the set and never the rules.

## Ignore generated files

Harry already skips common build output and lockfiles. To skip project-specific paths, add `.harryignore` at the project root. It uses gitignore-style patterns, one per line:

```
# Vite bundles for example
public/build/
public/build-admin/
```

Blank lines and `#` comments are skipped. Patterns without a slash match at any depth (`*.min.js`). A trailing slash matches a directory and everything under it. A leading slash or any inner slash anchors the pattern to the project root. Prefix `!` re-includes a path.

`.harryignore` applies to `run.py --diff`, `run.py --review`, and the plugin's checks and tools.

## Updating

`/harry-update`, then restart. It runs `opencode plugin update opencode-harry`.

Pin a version with `opencode plugin add opencode-harry@0.1.0` if a release lands before you want it.

## CI

The agent path never blocks. A team that wants a gate can add `--strict`, which exits 1 on any finding:

```bash
git diff origin/main...HEAD | python3 run.py --diff - --strict
```

## Limits

- It grades prose, not code. A clean run says nothing about whether the change works.
- Rubric-shaped comments are worse than none. Keep reading the output.
- The judged rules can flake.

## Credit

The harness shape comes from Tony Cueva's [Build Your Eval Harness](https://x.com/tonycueva/status/2115089591824744957).
