# Engineering Work Hub: Development History

## Background and requirements evolution
The initial goal was to systematize current engineering work: daily tasks, multiple projects, technical knowledge, and achievements for reports/performance reviews. The user chose an integrated system (option D), then selected Obsidian + Markdown, Windows-only and high AI automation (1B - 2A - 3C), followed by a standalone Python AI Agent (B).

## V1: Local work management
**Delivered:** Obsidian Vault skeleton, Markdown task files, Python CLI, PowerShell launcher, dashboard, daily focus and weekly/monthly reports, project and knowledge templates.

**Key decisions:** Markdown as source of truth; explicit task status changes; rule-based top-three prioritization. No AI in V1.

## V2: Ollama/Qwen integration
**Delivered:** Local Ollama client, AI classification, breakdown, prioritization, English weekly report and achievement suggestions. Results saved under `10-AI-Drafts`.

**Key decisions:** AI proposes only; does not silently update tasks. User already has Ollama and Qwen installed.

## V2.1: Project updates and review
**Delivered:** Linked breakdown drafts, `pending`, `preview`, `apply`, `history`, `project` commands, task backups, project activity log and project summary.

**Key decisions:** Explicit approval for applying breakdown content. AI activity is not the same as actual project progress. Existing V2 drafts without linkage cannot be automatically applied.

## V3 architecture discussion
The user identified the limitation of `if/elif` command dispatch and asked how to add tasks continuously without editing code. We selected a declarative plugin/skill design: YAML skill definitions, Python Skill Loader/Validator, Tool Registry, Prompt Builder, Ollama Skill Router, Workflow Engine and approval boundary.

**Design principle:** Python understands and validates the skill format; Qwen interprets the skill's purpose and generates suggestions. Adding a skill that uses existing tools should not require changing the Agent Core.

## V3.1: Extensible Agent (this release)
**Delivered:** `agent_v3.py`, YAML skill discovery/validation, read-only tool allowlist, prompt interpolation, Ollama natural-language routing, sequential workflows, sample skills, CLI launcher, tests and documentation.

**Safety decisions:** No dynamic Python loading from YAML; no write tools; no automatic application of V3.1 AI drafts. Existing V2.1 approval flow remains separate.

## Verification
- V1 lifecycle test, V2 Ollama mock tests and V2.1 approval/backup test are included.
- V3.1 adds tests for dynamic skill loading, invalid tools, rendering, router validation and workflows with mocked AI.
- Actual Windows PowerShell and live Ollama execution must be verified on the user's machine.

## Future backlog
1. Structured output schema per skill and deterministic validation of model results.
2. General approval/rollback system for all skill outputs.
3. Workflow parameter mapping, branching, retry/resume and checkpoints.
4. Optional Gerrit/Git/CMake read-only tools subject to permission policy.
5. Optional scheduler, searchable knowledge index and enhanced Obsidian dashboards.
