# potato

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-0.4.0-lightgrey.svg)](SKILL.md)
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
| `evals/` | Pre-registered experiment, test fixtures, probes, scorer, invariant checker, colour gate, scorecard. |
| `DESIGN.md` | The site's design language, *Warm Pane*: six rules, the numbers behind the three blur tiers, light parameters, why each colour step sits where it does, and what it refuses to do. |
| `docs/` | Site source: hand-written HTML, one CSS file, one JS file, no framework, no CDN. `docs/motion.html` is the motion ledger. |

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

If you are editing the pack itself, link instead of copy, so a change takes effect without reinstalling:

```sh
ln -s /path/to/potato-skills ~/.workbuddy/skills/potato   # Windows: mklink /J <link> <target>
```

A copy drifts the moment you edit the source; a link cannot.

## Read it as a site

https://rethymus.github.io/potato-skills/ — served from `docs/` on `main` (Pages source: *Deploy from a branch*, `main` / `/docs`; no second workflow, by design).

The site is not a skin borrowed from someone else's page. It runs on its own design language, *Warm Pane*: near-black table, glass as a frame only, three drifting lights buried underneath, one amber accent, one signature motion per screen. The rules, the numbers behind the three blur tiers, and what it deliberately refuses to do are in [`DESIGN.md`](DESIGN.md); every effect, with its trigger and its degradation under *reduce motion*, is catalogued on the [motion page](https://rethymus.github.io/potato-skills/motion.html).

The pages are hand-written HTML, so they can drift from the Markdown. The seventh structural check compares them: the version in every footer, each principle heading, each playbook name, each prompt group. The eighth one keeps the motion ledger honest — every entry must state what it degrades to when the system asks for less motion. Break one and CI fails.

## Check the pack

```sh
cd potato-skills
python evals/harness_check.py
```

One command, eleven assertions: the probe goes red on the buggy fixture and green on the fix; each of the eight criteria individually goes red-then-green, because an aggregate that is red does not prove every probe still bites; the scorer's `at_least_2` aggregation and cost math are right; the isolation scanner tells a clean directory from one with an instruction file in it; the live loop scores the buggy sample 0/8 and the reference fix 8/8; the fixture's unit tests still run; the structural invariants pass — eight of them, including the one that keeps the site in sync with the Markdown and the one that keeps the motion ledger complete; the tree carries no non-ASCII filenames and no local paths; the contrast gate's own arithmetic is checked against two known weights before it is trusted with the real tokens; and both themes clear WCAG AA. The same run happens in CI on every push to `main` and every pull request, see `.github/workflows/check.yml`.

A probe that stays green cannot tell a broken fix from a good one. That is the failure this check exists to catch, and it is how the harness was broken when CI was first wired.

## Adapted from pstack

[pstack](https://github.com/cursor/plugins/tree/main/pstack) by Lauren Tan, MIT licensed. Changes in this pack:

- 24 principles kept, 18 stay in the main file, 6 moved into the playbook that uses them.
- 22 playbooks merged into 12.
- Cursor-specific machinery removed: worktrees, cloud agent dispatch, control-ui, model slugs, slash-command loops.

## License

MIT, see [LICENSE](LICENSE). Original text copyright Lauren Tan. Rewritten and restructured by Rethymus. Errors in the rewrite are mine.
