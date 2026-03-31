# claude-skill-career-planner

[![Claude Code](https://img.shields.io/badge/Claude%20Code-skill-blueviolet?logo=anthropic)](https://claude.ai/code)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Agents](https://img.shields.io/badge/agents-multi-orange)](SKILL.md)
[![Language](https://img.shields.io/badge/language-中文-red)](SKILL.md)

**AI 多智能体职业规划 — a Claude Code skill.**

A multi-agent career planning system: Manager selects tracks, Scout agents research each track with real web search, Explorer finds hidden paths, Critic challenges the findings, and Manager synthesizes a final 30/60/90-day action plan.

---

## What it does

| Agent | Role |
|---|---|
| **Manager** | Selects 3–5 career tracks based on user background and question |
| **Scout × N** | One agent per track — does real web searches for job requirements, salary, entry paths |
| **Explorer** | Finds non-obvious opportunities (AI-era new roles, side-door paths, non-elite-school-friendly routes) |
| **Critic** | Challenges overly optimistic assessments, especially around school background impact |
| **Scout Response × N** | Each Scout defends or concedes to Critic challenges |
| **Critic Verdict** | Final arbitration, adjusts scores, produces ranked track list |
| **Manager Synthesize** | Writes the final report with ranked tracks, hidden opportunities, and action plan |

The final report is saved to disk. Run history is persisted via `memory.py` for continuity across sessions.

---

## Prerequisites

- [Claude Code CLI](https://claude.ai/code) installed and authenticated
- `ANTHROPIC_API_KEY` set in your environment
- WebSearch tool enabled in Claude Code (required for Scout and Explorer agents)

---

## Installation

```bash
git clone https://github.com/sephirx/claude-skill-career-planner.git ~/.claude/skills/career-planner
```

For memory persistence, also place `memory.py` at the expected path:

```bash
mkdir -p ~/career-planner
cp ~/.claude/skills/career-planner/memory.py ~/career-planner/memory.py
```

The skill calls `python ~/career-planner/memory.py save ...` after each run. Without this file in place, the run still completes — only history persistence is skipped.

---

## Usage

In any Claude Code session:

```
/career-planner <question>
```

**Optionally force specific tracks:**

```
/career-planner --tracks <track1,track2> <question>
```

**Examples:**

```
/career-planner 我现在该往哪个方向走
/career-planner 我差什么技能
/career-planner --tracks 量化交易,AI产品 这两个方向我更适合哪个
```

---

> [!NOTE]
> This repository is for distribution only. It is read-only for the public. Pull requests and issues may not be reviewed.
