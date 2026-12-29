# Engineering Work Hub V1

Local-first work management for Windows, Obsidian and Python 3.10+. No pip dependencies, cloud account or Ollama required for V1.

## Quick start (PowerShell)
1. Extract this ZIP to a folder you control, e.g. `C:\Work\Engineering-Work-Hub-V1`.
2. Install Python 3.10+ and Obsidian. In PowerShell check `py -3 --version`.
3. From the extracted folder run `./work.ps1 init` (or `py -3 work_agent.py init`).
4. Run `./work.ps1 add --title "Investigate linker issue" --project "Compiler Integration" --priority P1 --due 2027-01-08`.
5. Run `./work.ps1 list`, `./work.ps1 today`, `./work.ps1 dashboard`, `./work.ps1 report weekly`.
6. In Obsidian choose **Open folder as vault** and select the extracted `Engineering-Work-Hub-V1` folder. Open `00-Dashboard/Home.md`.

If PowerShell blocks scripts, use `py -3 work_agent.py ...` directly. No need to change execution policy.

## Commands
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

## Obsidian setup
Core plugins: enable Templates (template folder `08-Templates`), Daily notes if desired. Optional community plugin **Dataview** can render the query in `00-Dashboard/Live-Tasks.md`; without it the CLI-generated `Home.md` still works. Install plugins only if permitted by your organization's security policy.

## Safety and privacy
- Data stays in the local vault; V1 makes no network calls.
- Writes use a temporary file and atomic replacement; generated reports are overwritten when rerun. Keep the vault backed up with your approved method.
- `update` never deletes a task; `done` requires an explicit status update. The CLI never sends work content to AI.
- For company-sensitive notes, confirm internal policy before installing community plugins, enabling sync, or using future local/remote AI.
- Frontmatter uses a deliberately small YAML subset. Edit fields as plain single-line values; avoid colons followed by spaces or multiline metadata. Notes below frontmatter are preserved by `update`.

## Limitations / V2 roadmap
V1 has no Ollama integration or AI-generated recommendations. Weekly reports summarize tasks marked done whose `completed` date falls in the selected Monday-Sunday period; previously completed work without a completion date is not included. Project notes and dashboards are snapshots; regenerate after edits. One person/local vault only, no task dependencies or concurrent-write coordination.

## Test
`py -3 -m unittest discover -s tests -v`
