# Engineering Work Hub

Local-first work management for Windows, Obsidian and Python 3.10+. Current release: **V3.1**, which includes V1, V2 and V2.1 source and commands.

## Versions

| Version | Adds |
|---|---|
| V1 | Obsidian vault, Markdown tasks, Python CLI, dashboard, daily plan, weekly/monthly reports. No AI. |
| V2 | Local Ollama/Qwen commands: classify, breakdown, prioritize, weekly report, achievements. Results are drafts only. |
| V2.1 | Review and apply linked breakdown drafts with explicit approval, task backups, history and project summaries. |
| V3.1 | Extensible agent: YAML skills, read-only tool registry, natural-language routing, sequential workflows. |

Requirements: Python 3.10+ and Obsidian. Ollama with an installed Qwen model is needed only for AI commands. V1 has no pip dependencies; V3.1 requires PyYAML (`requirements.txt`).

## Quick start (PowerShell)
1. Extract this ZIP to a folder you control, e.g. `C:\Work\Engineering-Work-Hub`.
2. Install Python 3.10+ and Obsidian. In PowerShell check `py -3 --version`.
3. From the extracted folder run `./work.ps1 init` (or `py -3 work_agent.py init`).
4. Run `./work.ps1 add --title "Investigate linker issue" --project "Compiler Integration" --priority P1 --due 2027-01-08`.
5. Run `./work.ps1 list`, `./work.ps1 today`, `./work.ps1 dashboard`, `./work.ps1 report weekly`.
6. In Obsidian choose **Open folder as vault** and select the extracted folder. Open `00-Dashboard/Home.md`.

If PowerShell blocks scripts, use `py -3 work_agent.py ...` directly. No need to change execution policy.

## Commands (V1)
```
./work.ps1 init
./work.ps1 add --title "Create E2E test plan" --project "MBS-to-CMake" --priority P1 --due 2027-01-08
./work.ps1 list [--status todo] [--project MBS-to-CMake]
./work.ps1 show TASK-001
./work.ps1 update TASK-001 --status in-progress --next-action "Prepare sample projects"
./work.ps1 update TASK-001 --priority P2 --due 2027-01-15
./work.ps1 today
./work.ps1 dashboard
./work.ps1 report weekly [--week 2027-01-04]
./work.ps1 report monthly [--month 2027-01]
./work.ps1 projects
./work.ps1 check
```
Use `--due none` to clear a due date. Statuses: `inbox`, `todo`, `in-progress`, `blocked`, `waiting`, `done`. Priorities: P0 (critical), P1, P2, P3. `today` picks at most three open tasks using priority, overdue status and due date; this is deterministic, not AI.

## Vault layout
- `00-Dashboard`: generated overview; regenerate with `dashboard`.
- `01-Inbox`: quick capture note.
- `02-Projects`: project overview notes (auto-created on first task).
- `03-Tasks`: one Markdown file per task.
- `04-Daily`: generated focus notes.
- `05-Knowledge`: technical notes.
- `06-Achievements`: impact evidence.
- `07-Reports`: weekly and monthly reports.
- `08-Templates`: Obsidian note templates.
- `09-Automation`: reserved for future AI prompts and scripts.
- `10-AI-Drafts`: AI output from V2 and later. Never applied automatically.
- `11-AI-History`: V2.1 event log and task backups. Created on first use.

## Obsidian setup
Core plugins: enable Templates (template folder `08-Templates`), Daily notes if desired. Optional community plugin **Dataview** can render the query in `00-Dashboard/Live-Tasks.md`; without it the CLI-generated `Home.md` still works. Install plugins only if permitted by your organization's security policy.

## AI setup (V2)
- Ollama must be running locally at `http://127.0.0.1:11434`.
- Run `ollama list` to find your installed model name. Edit `11_agents/common/ai_config.json` -> `model` to **exactly** that name (e.g. `qwen2.5:3b`, `qwen2.5:7b`, `qwen3:4b`). The default is `qwen2.5:3b`; the model is not bundled.
- Up to `max_tasks` tasks are included in AI requests; each note excerpt is capped by `max_chars_per_task`. Adjust these in `11_agents/common/ai_config.json` if needed.

## AI drafts (V2)
```powershell
.\11_agents\agent.ps1 --version v2 classify --title "Investigate CC-RX linker options" --details "Compare original and generated command lines"
.\11_agents\agent.ps1 --version v2 breakdown TASK-001
.\11_agents\agent.ps1 --version v2 prioritize
.\11_agents\agent.ps1 --version v2 report weekly
.\11_agents\agent.ps1 --version v2 report weekly --week 2027-01-04
.\11_agents\agent.ps1 --version v2 achievements
```
AI results print to the console and save to `10-AI-Drafts/`. They **never** overwrite tasks, deadlines, dashboards or official reports. Review AI drafts before copying anything into the vault.

## Review and apply breakdown drafts (V2.1)
```powershell
.\11_agents\agent.ps1 --version v2 breakdown TASK-001
.\11_agents\agent.ps1 --version v2_1 pending
.\11_agents\agent.ps1 --version v2_1 preview TASK-001
.\11_agents\agent.ps1 --version v2_1 apply TASK-001
.\11_agents\agent.ps1 --version v2_1 history
.\11_agents\agent.ps1 --version v2_1 project "MBS-to-CMake"
```
- `breakdown` saves a linked draft, logs generation in `11-AI-History/events.jsonl`, and appends an AI activity entry to `02-Projects/<project>/Activity-Log.md`.
- `preview` shows the newest unapplied breakdown draft for the task.
- `apply` asks you to type **YES**; then backs up the task under `11-AI-History/backups`, appends the suggestion to task notes, and records the action. `--yes` skips the prompt and is intended for an already approved automation workflow.
- `project` regenerates `02-Projects/<project>/Tasks.md` from tasks and linked AI drafts. It does not overwrite project `Overview.md`.
- V2 `classify`, `prioritize`, `report weekly`, `achievements` still create draft suggestions only. **Only `breakdown` can be applied.** No status, priority or due date is changed.
- Existing unlinked V2 drafts lack task metadata and cannot be applied automatically. Rerun `breakdown TASK-ID` to generate a linked draft.

### Rollback (V2.1)
For an applied change, inspect `agent.ps1 --version v2_1 history` to locate its `backup` path. Restore the backup manually after reviewing any later changes; restoring an old backup overwrites subsequent edits. Audit history is append-only; there is no automatic rollback command.

## Agent (V3.1)

### Installation on Windows
1. Back up your existing Obsidian Vault.
2. Extract ZIP to a **new** folder. To upgrade an existing Vault, copy only the `11_agents/v3_1/` folder, `requirements.txt`, `skills/`, `workflows/` and this README into it, then set `CURRENT_VERSION = 'v3_1'` in `11_agents/agent.py`. Keep your current `11_agents/common/ai_config.json`, tasks, reports and notes. `11_agents/common/` and V1 `work_agent.py` must remain in place.
3. From the Vault root in PowerShell:
```powershell
py -3 -m pip install -r requirements.txt
ollama list
.\11_agents\agent.ps1 skills
.\11_agents\agent.ps1 run breakdown --task-id TASK-001
.\11_agents\agent.ps1 ask "Analyze risks of TASK-001"
.\11_agents\agent.ps1 workflow task_review --task-id TASK-001
.\11_agents\agent.ps1 run project_summary --project "MBS-to-CMake"
```
4. If your model is not `qwen2.5:3b`, set the exact installed model name in `11_agents/common/ai_config.json`. Ollama must be running locally on port 11434.

### Add a skill without changing Python
Create `skills/my_skill/skill.yaml` with `name: my_skill`, `description`, `inputs`, `tools`, `permissions: {write: false}`, and `prompt`. Use placeholders `{{read_task}}`, `{{read_project}}`, `{{list_tasks}}`, `{{previous_result}}`, or input names. Only registered tools are allowed.

### Workflows
Create `workflows/my_flow.yaml` with `name: my_flow` and `steps: [{skill: breakdown}, {skill: risk_analysis}]`. Each step receives the previous AI result via `{{previous_result}}` if its prompt uses it. All steps share the same CLI arguments, so their required inputs must be compatible.

## Upgrading an existing vault
1. **Back up** your existing Vault first.
2. Extract the new ZIP to a **separate** folder and copy only the files listed for your upgrade into the Vault root. Keep existing `ai_config.json`, `03-Tasks`, projects, notes and reports.
   - To V2.1: the `11_agents/v2_1/` and `11_agents/v2/` folders, `V2.1-README.md`. `11_agents/common/`, `agent.py`, `agent.ps1` and `work_agent.py` stay unchanged.
   - To V3.1: the `11_agents/v3_1/` folder, `requirements.txt`, `skills/`, `workflows/`, `README.md`; set `CURRENT_VERSION` in `11_agents/agent.py`.
   - Each version is a self-contained folder (`v2`, `v2_1`, `v3_1`). To retire an old version, delete its folder by hand; `.\11_agents\agent.ps1 --list-versions` shows what is installed.
3. From PowerShell in the Vault root run `ollama list` and confirm the model name in `11_agents/common/ai_config.json`.

## Safety and privacy
- Data stays in the local vault. V1 makes no network calls.
- Writes use a temporary file and atomic replacement; generated reports are overwritten when rerun. Keep the vault backed up with your approved method.
- `update` never deletes a task; `done` requires an explicit status update. The CLI never sends work content to AI.
- AI requests go only to the local Ollama loopback URL (`127.0.0.1:11434` or `localhost:11434`). No internet calls from these scripts.
- Task contents and notes are sent to your local Ollama process. Follow your employer's policy on sensitive work information and local AI use.
- AI output is a draft. The installed model may produce incorrect suggestions; confirm all dates, completion claims and impact metrics.
- AI cannot infer missing business impact. The achievement command asks for evidence gaps instead of invented results.
- No V2/V2.1/V3.1 command changes task status, priority or deadline, except the explicitly approved `agent.ps1 --version v2_1 apply`.
- No automatic task creation from AI responses, no automatic write-back and no scheduler.
- YAML files are parsed with `yaml.safe_load`; no dynamic Python imports or arbitrary shell execution. The V3.1 tool registry contains only read tools, and skill YAML cannot grant write access.
- Frontmatter uses a deliberately small YAML subset. Edit fields as plain single-line values; avoid colons followed by spaces or multiline metadata. Notes below frontmatter are preserved by `update`.
- For company-sensitive notes, confirm internal policy before installing community plugins, enabling sync, or using local/remote AI.

## Limitations
- **V1:** Weekly reports summarize tasks marked done whose `completed` date falls in the selected Monday-Sunday period; previously completed work without a completion date is not included. Project notes and dashboards are snapshots; regenerate after edits. One person/local vault only, no task dependencies or concurrent-write coordination.
- **V2.1:** `apply` appends the entire AI suggestion as a **reviewed note**, not individual executable subtasks. `auto-log` records AI draft generation only; it does not imply project progress. Running `project` again overwrites `Tasks.md` in the matching project subfolder, so do not keep handwritten content in that generated file. No autonomous task completion, deadline modification or silent writeback.
- **V3.1:** Workflows share the same input argument dictionary across steps; no general variable mapping or branching. Router output depends on the model and may fail JSON parsing; there is no automatic retry. Workflows run sequentially and stop on error, with no rollback of drafts already saved. V3.1 drafts are not compatible with the V2.1 `apply` format. No Gerrit, Git or external project integration. Unit tests use a mocked model response; end-to-end Windows/Ollama testing must be verified on your machine.
- **General:** No general approval/rollback system for all skill outputs yet (planned), and no background scheduling.

## Tests
`py -3 -m unittest discover -s tests -v`
