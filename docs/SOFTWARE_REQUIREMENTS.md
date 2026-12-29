# Engineering Work Hub: Software Requirements

## 1. Purpose
A local-first personal engineering work management system for a Windows user. Manage projects, tasks, knowledge and achievements in an Obsidian Markdown Vault; support Ollama/Qwen AI analysis while keeping the user in control of changes.

## 2. User decisions and constraints
- Platform: **Obsidian + Markdown** (choice 1B).
- Device: **Windows** (choice 2A).
- Automation: **High automation with AI** (choice 3C).
- AI integration: **Separate Python Agent** (choice B), rather than only an Obsidian plugin.
- Ollama and Qwen are already installed on the user's computer. Exact model tag not provided; configure in `11_agents/common/ai_config.json`.
- The user wants extensible tasks without adding new `if/elif` branches for every skill.
- The user requests source for **V3.1** and a Markdown record of requirements and software development history.

## 3. Functional requirements
| ID | Requirement | Status in V3.1 |
|---|---|---|
| FR-01 | Store tasks and projects as Markdown with YAML frontmatter | Implemented (V1) |
| FR-02 | Task status, priority, due date and next action | Implemented (V1) |
| FR-03 | Daily plan, dashboard, weekly/monthly summary | Implemented (V1, rule-based) |
| FR-04 | AI task classification, breakdown, prioritization, reports, achievements | Implemented as draft suggestions (V2) |
| FR-05 | Review, explicitly approve and log applied breakdown suggestions | Implemented for V2.1 linked drafts |
| FR-06 | Back up task before applying a suggestion | Implemented (V2.1) |
| FR-07 | Discover skills dynamically from YAML | Implemented (V3.1) |
| FR-08 | Validate skills and restrict tools to allowlist | Implemented (V3.1) |
| FR-09 | Natural-language AI skill routing | Implemented (V3.1) |
| FR-10 | Sequential multi-skill workflows | Implemented (V3.1) |
| FR-11 | Add a new skill using existing tools without modifying Agent Core | Implemented (V3.1) |
| FR-12 | General AI write-back with review/rollback for every skill | Not implemented; future work |
| FR-13 | Background scheduling and autonomous task execution | Not implemented; future work |

## 4. Non-functional requirements
- Local Ollama endpoint only (`127.0.0.1:11434` or `localhost:11434`).
- User-controlled write operations; no autonomous status/deadline changes.
- Portable Markdown data and minimal dependencies (`PyYAML` for V3.1).
- Clear validation errors for unknown skills, tools, placeholders and arguments.
- AI-generated text must be treated as unverified until reviewed.
- Follow organizational rules for sensitive project data and plugins.

## 5. Data and interfaces
- Task: `03-Tasks/TASK-XXX.md` with fields `id`, `title`, `project`, `status`, `priority`, `created`, `due`, `completed`, `next_action`.
- AI draft: `10-AI-Drafts/*.md`.
- V2.1 history and backup: `11-AI-History/`.
- Skill: `skills/<name>/skill.yaml`, with `name`, `description`, `inputs`, `tools`, `prompt`, `permissions`.
- Workflow: `workflows/<name>.yaml`, with ordered `steps`.
- CLI: `work.ps1`, `11_agents/agent.ps1` (versions v2, v2_1, v3_1; default set by `CURRENT_VERSION` in `agent.py`).

## 6. Acceptance scenarios
1. `agent.ps1 skills` lists skills without calling Ollama.
2. Add a valid `skills/new_skill/skill.yaml` using existing tools; it appears in `skills` without changing Python.
3. Invalid or unregistered tool causes validation failure.
4. `run breakdown --task-id TASK-001` reads task and writes only an AI draft.
5. `ask "Analyze risks of TASK-001"` selects a registered skill; invalid model output is rejected.
6. `workflow task_review --task-id TASK-001` runs breakdown then risk analysis, passing prior output to the second step.
7. No V3.1 command changes task status or deadline.

## 7. Known limitations
- V3.1 workflows share the same input argument dictionary across steps; no general variable mapping or branching.
- Router output depends on Qwen and may fail JSON parsing; there is no automatic retry.
- V3.1 draft output is separate from V2.1's linked-apply format.
- No integration with Gerrit, Git or external project systems in this version.
- No claim of end-to-end Windows/Ollama testing: unit tests use a mocked model response.
