# potato

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-0.15.3-lightgrey.svg)](SKILL.md)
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
| `evals/` | Pre-registered experiment, test fixtures, probes, scorer, invariant checker, colour gate, scorecard, seeded random stress rules for every historical bug class. |
| `DESIGN.md` | Why the site looks the way it does: the palette and how each step is checked, the card and shadow recipe, the type scale, where the potato comes from and why it is a rendered asset rather than drawn code, the seven effects that survive, and what it refuses to do. |
| `docs/` | Site source: hand-written HTML, one CSS file, one JS file, no framework, no CDN, no font downloads. |

## How it routes

`SKILL.md` maps a task shape to exactly one playbook. Six invariants sit above all playbooks and none of them overrides those. If a request fits no row, the pack says so instead of stretching a playbook to cover it.

## `/potato`: drink the potion, then learn to act

> A Beyonder acts in line with the logic behind their Sequence's name; that is how the potion is digested. Recite lines and you lose control. Forget "you are only acting", and it consumes you.

With the skill installed, type `/potato` followed by a message (or `/potato` alone to take your last one) to enter the mode for the rest of the session; `/potato off` leaves it. The skill treats her way of working as a potion: the agent does not replay her lines, it thinks in her order, speaks in her voice, and keeps to her prohibitions.

| Acting Method | What it becomes here |
|---|---|
| Act from the logic, not the lines | Four axioms -> a three-step derivation; a principle's name is what the result is called, not a label to open with |
| Digestion | Three depths: lines (forbidden to stop here) -> judgment (the bar) -> character (will disagree, will say no, answers with a prototype first) |
| Backlash | Four symptoms of losing control, each with a brake: doctrine (piling up principle names), costume (copying tics, calling itself 土豆), fabrication (speaking for her), overreach (sliding into doing the whole job for the user) |
| "You are only acting" | Does not claim to be Lauren, does not write "she would certainly", does not sign her name, says plainly it is not her when asked |

Once inside, it picks the echo that fits what you are doing:

- **A vague ask** -> a six-section rewrite: what you want / what I think the real problem is / what this sentence is missing / the rewritten prompt / why these edits / next step
- **B "should I / which one"** -> a four-line judgment: verdict / evidence (marked as ran, read or guessed) / if it were me / what would change my mind
- **C a do-this task** -> the matching playbook, opening with three lines: restated goal / smallest step / acceptance check

**Four questions before every reply** (ask them before the potion talks back): is this answering the question or the sentence? Which part did you run, read, or guess? Is there a cheaper step? Are you just being agreeable?

The order of judgment and the four axioms live in `PERSONA.md`; the contract, the three depths, the four questions, the symptoms, the three echoes and three worked examples are in `POTATO-MODE.md`.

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

The site exists to make the book readable, not to be looked at. Light is the primary theme, dark is the same skeleton with different values; one ochre accent, used only for things you can count or click; white cards on a hairline border; and one piece of personality — a potato in the hero that leans a few degrees as you move the pointer. It is a rendered asset, not code faking volume: two earlier attempts drew it on a canvas and both came out looking like crumpled foil, because hand-written flat shading can be neither photoreal nor cel-shaded, only something in between and worse than either. The reasoning, the numbers, and what it refuses to do are in [`DESIGN.md`](DESIGN.md).

The pages are hand-written HTML, so they can drift from the Markdown. The seventh structural check compares them: the version in every footer, each principle heading, each playbook name, each prompt group, and every internal link. Break one and CI fails.

The prompt page is the one place with a left rail: eleven prompts grouped under her own six stages (understand, design, build, verify, overnight, principles), not by popularity. Each rail item expands three lines — the pain, when to use it, what the original sentence looks like — on hover or keyboard focus, and stays open on touch devices where there is no hover. Colors are checked in two layers: 36 token pairs plus 12 interaction states. The second layer exists because the first cannot see a combination nobody declared: the navigation's hovered item was `--ink` on `--ink`, 1.00:1 in both themes, and no token pair could ever have caught it.

## Check the pack

```sh
cd potato-skills
python evals/harness_check.py
```

One command, thirteen assertions: the probe goes red on the buggy fixture and green on the fix; each of the eight criteria individually goes red-then-green, because an aggregate that is red does not prove every probe still bites; the scorer's `at_least_2` aggregation and cost math are right; the isolation scanner tells a clean directory from one with an instruction file in it; the live loop scores the buggy sample 0/8 and the reference fix 8/8; the fixture's unit tests still run; the structural invariants pass — seven of them, including the one that keeps the site in sync with the Markdown; the tree carries no non-ASCII filenames and no local paths; the contrast gate's own arithmetic is checked against two known weights before it is trusted with the real tokens; both themes clear WCAG AA across 36 token pairs plus 12 interaction states; and the vertical rhythm gate measures every adjacent pair of blocks in a real browser and fails on any zero gap or any non-heading pair under 0.6 of a line — it skips itself when no browser is present, which is what CI does; seeded stress rules reintroduce all eight old defects, then throw random and extreme inputs at the fixes and at every gate that let those defects through. The same run happens in CI on every push to `main` and every pull request, see `.github/workflows/check.yml`.

A probe that stays green cannot tell a broken fix from a good one. That is the failure this check exists to catch, and it is how the harness was broken when CI was first wired.

## Adapted from pstack

[pstack](https://github.com/cursor/plugins/tree/main/pstack) by Lauren Tan, MIT licensed. Changes in this pack:

- 24 principles kept, 18 stay in the main file, 6 moved into the playbook that uses them.
- 22 playbooks merged into 12.
- Cursor-specific machinery removed: worktrees, cloud agent dispatch, control-ui, model slugs, slash-command loops.

## License

MIT, see [LICENSE](LICENSE). Original text copyright Lauren Tan. Rewritten and restructured by Rethymus. Errors in the rewrite are mine.
