# Launcher for all agent versions. Version is chosen by CURRENT_VERSION in agent.py,
# or per call with: .\agent.ps1 --version v2_1 <command> ...
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$script = Join-Path $root 'agent.py'
if (Get-Command py -ErrorAction SilentlyContinue) { & py -3 $script @args }
elseif (Get-Command python -ErrorAction SilentlyContinue) { & python $script @args }
else { Write-Error 'Python 3.10+ not found'; exit 1 }
exit $LASTEXITCODE
