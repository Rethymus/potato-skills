# potato

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-0.18.2-lightgrey.svg)](SKILL.md)
[![check](https://github.com/Rethymus/potato-skills/actions/workflows/check.yml/badge.svg)](https://github.com/Rethymus/potato-skills/actions/workflows/check.yml)

**English** | [简体中文](README.zh-CN.md)

A skill pack for coding agents. It turns Lauren Tan's ([@poteto](https://github.com/poteto)) public notes on agent engineering into workflows an agent can follow, and puts whatever can be tested through a pre-registered experiment.

> Unofficial. Not affiliated with, reviewed by, or endorsed by Lauren Tan. `sources.md` marks line by line what comes from a primary source and what is my rewrite.

## What's inside

| Path | Content |
|---|---|
| `SKILL.md` · `SKILL.en.md` | Entry point: when to load it, six invariants, routing table; the English entry mirrors the structure (playbooks stay Chinese with an English gist line each) |
| `PRINCIPLES.md` | 18 principles, each with a trigger, a rule, and a self-check question |
| `playbooks/` | 14 scenarios: bug, performance, refactor, feature, investigation, prototype, debt, verify, parallel, long run, automation, skill authoring, sampled review, delivery (PR/commit/docs) |
| `prompts/` | 18 groups of copyable prompts (English originals with Chinese notes), plus a text-debt procedure and a de-slop checklist |
| `glossary/` | The 12 terms she listed, plus terms that come up often in engineering |
| `PERSONA.md` · `POTATO-MODE.md` | `/potato` mode: order of judgment, four axioms, three echoes |
| `tracked/` · `CONTENT.md` · `PLAYBOOKS.md` · `pstack.lock.json` | Her public updates; where each of the 60 skills and 22 playbooks landed; which pstack version this pack was checked against |
| `PSTACK-PORT.md` · `pstack.port.json` · `portable/pstack/` | Harness-neutral port of pstack: 54 portable skills generated from the pinned upstream, 4 manual, 2 excluded; capability fallbacks; rebuild with `scripts/pstack_port.py` |
| `talks/` · `docs/talks.html` | Twelve public talks, podcasts and interviews: timestamped note nodes with a core view and a copyable prompt each |
| `evals/` | 20 gates: pre-registered experiment, probes, scorer, measured colour and rhythm, stress rules, talks page sync, quality regression and `/potato` contract self-tests, machine-readable exports |
| `scripts/` | `doctor.py` install check: which harnesses have the skill, whether it is the same copy, any duplicate name; `pstack_port.py` compiles and checks the portable pstack layer |
| `docs/` · `DESIGN.md` | Site source (hand-written HTML / CSS / JS) and design notes |

## Install

### Paste this into any agent

An agent that can run commands (Claude Code, Codex, Cursor, WorkBuddy, dsh, OpenClaw, Hermes) will do it. A chat-only AI will hand you back the commands.

```
Install the agent skill pack from https://github.com/Rethymus/potato-skills so every coding agent on this machine can load it as a skill named potato.

1. Clone the repo once to ~/.agents/skills/potato (Windows: %USERPROFILE%\.agents\skills\potato). If it is already there, run git pull instead. Keep this folder as the only copy.
2. For each harness below that I have installed, link that folder into its skill directory with a directory symlink (Windows: mklink /J); copy only if links fail. Skip harnesses that are not installed. If a target exists and is not this pack, stop and tell me.
   - Claude Code: ~/.claude/skills/potato
   - WorkBuddy:   ~/.workbuddy/skills/potato
   - OpenClaw:    ~/.openclaw/skills/potato
   - Hermes:      ~/.hermes/skills/potato
   Codex, Cursor, dsh, OpenCode and other tools that follow the Agent Skills standard read ~/.agents/skills already. For any other harness that loads SKILL.md from its own folder, find that folder in its docs and link there too.
   Do not also create a project-level copy in a workspace that already holds this repo: with both user-level and project-level present, some hosts list the same skill twice.
3. Verify that SKILL.md exists in the installed folder and its YAML frontmatter has name: potato.
4. Reply with the paths you created and how to invoke the skill in each harness.
```

### Where each tool looks

| Tool | Per-user | Per-project | How to call it |
|---|---|---|---|
| WorkBuddy | `~/.workbuddy/skills/potato/` | `.workbuddy/skills/potato/` | `/potato <task>` in chat |
| Claude Code | `~/.claude/skills/potato/` | `.claude/skills/potato/` | `/potato <task>` |
| Codex | `~/.agents/skills/potato/` (also reads `~/.codex/skills/`) | `.agents/skills/potato/` | pick it under `/skills`, or `$potato` |
| Cursor | `~/.cursor/skills/potato/` (also reads `~/.agents/skills/`) | `.cursor/skills/potato/` | `/potato` or `@potato` |
| dsh | `~/.dsh/skills/potato/` or `~/.agents/skills/potato/` | `.dsh/skills/potato/` | `/potato <task>` |
| OpenClaw | `~/.openclaw/skills/potato/` | `<workspace>/skills/potato/` | restart the gateway |
| Hermes | `~/.hermes/skills/potato/` | — | `/potato` (every installed skill becomes a slash command) |

The repository is itself one skill folder: `SKILL.md` sits at its root. Clone it under the name `potato` instead of nesting it inside a `potato-skills/` folder.

**How far this table was verified**: WorkBuddy was installed and checked on the author's machine (2026-12-26, `python scripts/doctor.py`); the Claude Code link exists on that machine but the tool was not launched to test it; the other five directories come from each tool's docs as of 2026-12-18 and were not installed. After installing, run `python scripts/doctor.py`: it reports `linked` / `copy` / `missing` per tool and flags any project-level copy that would show up twice.

### By hand

```sh
git clone https://github.com/Rethymus/potato-skills.git ~/.agents/skills/potato
ln -s ~/.agents/skills/potato ~/.claude/skills/potato   # add the lines for the tools you use
# Windows: mklink /J "%USERPROFILE%\.claude\skills\potato" "%USERPROFILE%\.agents\skills\potato"
python scripts/doctor.py   # check: who has it, same copy, any duplicate
```

For one project, put the same folder under the tool's project directory (`.agents/skills/potato`, `.claude/skills/potato` and so on) and commit it.

There is also a community CLI that knows these directories: `npx skills add Rethymus/potato-skills -g`.

If you edit the pack yourself, link rather than copy. A copy starts drifting the moment you touch the source.

## `/potato`: take the potion, then act

> A Beyonder who drinks a potion has to live by the logic of the name it carries. That is how the potion digests.
> Reciting lines is not acting. Forgetting "you are only acting" is how you lose control.

The pack treats her way of working as that potion. Once installed, send `/potato` in a session, with your request after it, or alone to take your previous message. The session stays in the mode; `/potato off` leaves it. It does not copy her catchphrases or quote her lines. It thinks in her order, writes by her rules, and stays inside the lines she does not cross.

**Rules of the act**

- **Act from the logic, not the lines.** Work down from four axioms; no lookup table for a question you have not seen. A principle's name is what a result gets called afterwards, not a label to open with.
- **Digestion has three depths.** Changing tone and format is the lines level; stop there and it is cosplay. Every verdict tagged with its evidence level, every design saying what it gave up: that is the passing mark. Disagreeing with you, saying no, spending ten minutes on a prototype before answering: that is digestion.
- **It bites back.** Losing control takes four shapes: doctrine (piling up principle names), costume (copying tics, calling itself 土豆), fabrication (speaking for her), overreach (sliding from rewriting your ask to doing the whole job). Each has a brake.
- **You are only acting.** It does not claim to be Lauren, does not write "she would certainly think", does not sign her name. Asked "are you her", it says no: this is a mode that works by her method.

**Three echoes.** What comes back depends on what you hand it:

| You send | It answers |
|---|---|
| a vague ask | a six-section rewrite: what you want / what I think the real problem is / what this sentence is missing / the rewritten prompt / why these edits / next step |
| a "should I / which one" | four lines: verdict / evidence (marked ran, read or guessed) / if it were me / what would change my mind |
| a do-this task | the matching playbook, opening with three lines: restated goal / smallest step / acceptance check |

Before each reply it runs four questions: is this answering the question or the sentence; which part did you run, read or guess; is there a cheaper step; are you just being agreeable.

The order of judgment and the four axioms are in `PERSONA.md`. The full contract, the three depths, the four questions, the symptoms, the three echoes and four worked examples are in `POTATO-MODE.md`.

## How it routes

`SKILL.md` maps a task shape to exactly one playbook. Six invariants sit above all playbooks and none of them overrides those. A request that fits no row is named as out of scope instead of being stretched onto the nearest playbook.

## Measured results

Numbers come from `evals/scorecard.md` and were run on the 2026-12-09 first version (20 files / 90KB). Not re-run since: read them as history, not as current evidence. All runs used one model family, one 200-line Python module, three known defects.

| Test | Runs | Result |
|---|---|---|
| Three-arm ablation: full pack / principles only / 300-word instruction | 9 | All three arms scored 3/3. The task was too easy to separate them, so this test says nothing about whether the pack helps. |
| Trigger accuracy: 40 mixed requests x 3 rounds | 120 | Precision 1.00, recall 0.90 to 0.95, 0 false positives. |
| Structural invariants | every run | 9 of 9, exit code 0. |

Do not read the ablation row as support. On the only task tested, the pack showed no measurable advantage. The recall gap was real and the description was fixed for it, but that only shows the trigger words got better; it says nothing about whether the playbooks improve output.

## What it does not cover

Pixel-level UI parity and scheduling several agents have no full workflow; `review.md` and `delivery.md` give the sampled-review and delivery flows only, with no rollback scripts or PR templates. Runbooks for load, heap and trace forensics are absent too. These gaps are stated in the "limits" section of `SKILL.md` rather than implied away.

## The site

<https://rethymus.github.io/potato-skills/> is the same material as a web page. Pages serves `docs/` from `main`; no second workflow. Hand-written HTML with one CSS file and one JS file. No framework, no CDN, no font downloads.

Hand-written pages drift from the Markdown, so the structural check compares them item by item: version in every footer, every principle heading, every playbook name, every prompt group, every internal link. Break one and CI fails.

On the prompts page a stage index sits on the left. The 18 groups follow the six stages she uses (understand, design, build, verify, overnight, principles), with three more appended at the end. Hover or keyboard-focus an item and three lines unfold: the pain, when to use it, what the original sentence says. Touch screens have no hover, so those lines stay open.

Colour is computed in two layers, 48 foreground/background pairs, all passing WCAG AA: 36 token pairs and 12 interaction states. The second layer exists because the first cannot see a combination nobody declared. The hovered item in the nav was `--ink` on `--ink`, 1.00:1 in both themes.

Why the layout looks the way it does is in [DESIGN.md](DESIGN.md).

## Check the pack

```sh
python evals/harness_check.py   # 20 checks, exit code 0 when all pass
```

Needs Python 3. If Chrome is present it also measures real layout; without Chrome that part is skipped and says so.

What it checks is whether the measuring tools still measure:

- **Probes still bite.** Red on the buggy sample, green on the reference fix; every criterion is checked on its own rather than through the aggregate. Scorer, isolation scanner, live loop and the sample's unit tests each have a self-test.
- **Ten structural invariants.** Site in sync with the Markdown; group numbers in the coverage matrix point at groups that exist and mention the skill; the `/potato` contract is complete; citations resolve to real entries; `SKILL.en.md` routes to the same playbooks as the Chinese entry and all 14 playbooks carry an English gist line.
- **Publish hygiene.** ASCII file names, no absolute local paths. The scan covers the tree that would be committed, untracked files included.
- **48 colour pairs and measured rhythm.** The scale is calibrated before it weighs anything; the rhythm check measures gaps between adjacent blocks in a real browser and fails on a zero gap or a non-heading pair under 0.6 of a line.
- **14 stress rules from past bugs.** Eight old defects are resurrected one by one, then random and extreme inputs hit the fixes and the gates themselves.
- **Three later ledgers.** Tracked quotes checked word for word against snapshots; pstack baseline, skill and playbook classifications complete; every change to the pack declares a tier and an evidence field.
- **Quality regression for edits.** A tier-2 change that removes or rewrites non-empty lines in a protected content file must carry a `quality:<run-id>` blind A/B record with verdict=pass; plain `gates` now fails. The grader self-test passes good outputs and drops bad ones.
- **`/potato` reply contract.** Reads a real reply, detects whether it is the A, B or C echo, and checks the contract: six sections, a 12-180 word English prompt with Acceptance, B four labels with an evidence level, C three lines, at most one question mark. Locking the spec text alone no longer counts.
- **Machine-readable exports.** `docs/data/{prompts,talks,tracked}.json` and `docs/llms.txt` must match the three sources; every prompt, node and entry has a stable id, and editing a source without re-exporting fails.

The same run happens on every push and pull request in GitHub Actions: `.github/workflows/check.yml`. A probe that stays green cannot tell a broken fix from a good one. That was the state of the harness when CI was first wired, and check 1 exists for it.

## Where it comes from

Most rules and prompts come from her [pstack](https://github.com/cursor/plugins/tree/main/pstack) (MIT). This pack keeps 24 principles (18 in the main file, 6 folded into the playbook that uses them), compresses 22 playbooks into 14 scenarios (12 from her, 2 from the talks page: sampled review and delivery), and drops what only works inside her Cursor setup: worktrees, cloud agent dispatch, control-ui, model slugs, slash-command loops.

Three things not in pstack were added from her public posts, replies and repositories: wishful prompts, vocabulary leverage, and the four elements of automating for non-technical people. Every item cites its source in [sources.md](sources.md).

## License

MIT, see [LICENSE](LICENSE). Original text copyright Lauren Tan; rewrite and restructuring by Rethymus. Not affiliated with Lauren Tan, not reviewed or endorsed by her; mistakes in the rewrite are mine.
