# potato

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-0.2.1-lightgrey.svg)](SKILL.md)
[![check](https://github.com/Rethymus/potato-skills/actions/workflows/check.yml/badge.svg)](https://github.com/Rethymus/potato-skills/actions/workflows/check.yml)

**English** | [简体中文](README.zh-CN.md)

A skill pack for coding agents. It rewrites Lauren Tan's ([@poteto](https://github.com/poteto)) public notes on agent engineering into workflows an agent can follow, then puts each one through a pre-registered test.

> [!IMPORTANT]
> Reference material only, for learning. Not affiliated with, endorsed by, or reviewed by Lauren Tan. Read `sources.md` before using it: it marks which text is translated from primary sources and which is my own rewrite.

## What's inside

| Path | Content |
|---|---|
| `SKILL.md` | Entry point. Six invariants, a routing table, five layers of determinism, output style. |
| `PRINCIPLES.md` | 18 principles. Each has a trigger, a rule, and a self-check question. |
| `playbooks/` | 12 task files: bug, performance, refactor, feature, investigation, prototype, debt, verify, parallel, long run, automation, skill authoring. |
| `prompts/` | Verbatim prompt originals, a text-debt audit procedure, a de-slop checklist. |
| `glossary/` | 12 terms that make requirements precise. |
| `evals/` | Pre-registered experiment, test fixtures, probes, scorer, invariant checker, scorecard. |

## How it routes

`SKILL.md` maps a task shape to exactly one playbook. Six invariants sit above all playbooks and none of them overrides those. If a request fits no row, the pack says so instead of stretching a playbook to cover it.

## Measured results

From `evals/scorecard.md`. All runs used one model family, one 200-line Python module, three known defects.

| Test | Runs | Result |
|---|---|---|
| Three-arm ablation: full pack / principles only / 300-word instruction | 9 | All arms scored 3/3. The task was too easy to separate them, so this test proves nothing about the pack. |
| Trigger accuracy: 40 mixed requests, three rounds | 120 | Precision 1.00, recall 0.90 to 0.95, 0 false positives. |
| Structural invariants | 1 pass per run | 6/6, exit code 0. |

> [!WARNING]
> Do not read the ablation row as support. The pack has no measured advantage on the only task tested. The recall gap was real and was fixed in the description, but that says nothing about whether the playbooks improve output.

## What it does not cover

Delivery (pull requests, commits, technical docs), pixel-level UI parity, scheduling several agents at once. Runbooks for load, heap, and trace forensics are absent. The pack states these gaps in the "limits" section of `SKILL.md` instead of implying full coverage.

## Install

```sh
git clone https://github.com/Rethymus/potato-skills.git
cp -r potato-skills ~/.workbuddy/skills/potato
```

For a single project, put the folder at `.workbuddy/skills/potato` inside it.

## Check the pack

```sh
cd potato-skills
python evals/harness_check.py   # the measuring tool still measures something
python evals/invariants.py      # six structural checks
python evals/hygiene.py         # ASCII filenames, no local paths
```

Exit code 0 on all three means: the probe still goes red on the buggy fixture and green on the fix, the six structural checks pass, and the tree carries no Windows paths or non-ASCII filenames.

The same three run in CI on every push to `main` and every pull request, see `.github/workflows/check.yml`. Miss the first one and the rest of `evals/` becomes decoration: a probe that stays green cannot tell a broken fix from a good one.

## Adapted from pstack

[pstack](https://github.com/cursor/plugins/tree/main/pstack) by Lauren Tan, MIT licensed. Changes in this pack:

- 24 principles kept, 18 stay in the main file, 6 moved into the playbook that uses them.
- 22 playbooks merged into 12.
- Cursor-specific machinery removed: worktrees, cloud agent dispatch, control-ui, model slugs, slash-command loops.

## License

MIT, see [LICENSE](LICENSE). Original text copyright Lauren Tan. Rewritten and restructured by Rethymus. Errors in the rewrite are mine.
