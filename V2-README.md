# V2: Ollama AI Integration (Windows)

V2 includes **all V1 files** and adds five local AI commands. No pip packages required.

## Upgrade existing V1 vault without losing tasks
1. Back up your existing V1 vault.
2. Extract V2 ZIP to a **new** folder.
3. Copy these files from V2 into your existing V1 vault root: `ai_agent.py`, `ollama_client.py`, `ai.ps1`, `ai_config.json`, `V2-README.md`. Optionally copy `10-AI-Drafts/README.md`.
4. Keep your existing `03-Tasks`, `02-Projects`, reports, knowledge, achievements and `work_agent.py` unchanged.
5. Run commands below from your existing vault folder.

For a fresh installation, extract V2 and open its folder as an Obsidian vault. The V1 commands still work.

## Configure
- Ollama must be running locally at `http://127.0.0.1:11434`.
- Run `ollama list` to find your installed model name. Edit `ai_config.json` -> `model` to **exactly** that name (e.g. `qwen2.5:3b`, `qwen2.5:7b`, `qwen3:4b`). The default is `qwen2.5:3b`; the model is not bundled.
- Check with `ollama run <model-name>` if necessary.

## Commands (PowerShell in vault root)
```powershell
.\ai.ps1 classify --title "Investigate CC-RX linker options" --details "Compare original and generated command lines"
.\ai.ps1 breakdown TASK-001
.\ai.ps1 prioritize
.\ai.ps1 report weekly
.\ai.ps1 report weekly --week 2027-01-04
.\ai.ps1 achievements
```
AI results print to the console and save to `10-AI-Drafts/`. They **never** overwrite tasks, deadlines, dashboards or official reports. Review AI drafts before copying anything into the vault.

## Privacy / limitations
- Requests go only to local Ollama loopback URL. No internet calls from these scripts.
- The installed Ollama model may produce incorrect suggestions. Confirm all dates, completion claims and impact metrics.
- Notes and task metadata are sent to your local Ollama process; follow employer policy on sensitive work information and local AI usage.
- Up to `max_tasks` tasks are included; each note excerpt is capped by `max_chars_per_task`. Adjust these in `ai_config.json` if needed.
- AI cannot infer missing business impact. The achievement command asks for evidence gaps instead of invented results.
- There is no automatic task creation from AI responses, no automatic write-back and no scheduler in V2.

## Tests
`py -3 -m unittest discover -s tests -v`
