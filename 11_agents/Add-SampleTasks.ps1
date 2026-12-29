# Add-SampleTasks.ps1
# Create 10 sample tasks for Engineering Work Hub V1

$ErrorActionPreference = "Stop"

Set-Location (Split-Path -Parent $PSScriptRoot)  # vault root, where work.ps1 lives

# Initialize vault
& .\work.ps1 init

$tasks = @(
    @{
        Title = "Implement MBS to CMake conversion"
        Project = "MBS-to-CMake"
        Priority = "P1"
        Status = "in-progress"
        NextAction = "Review compiler and linker option mapping"
    },
    @{
        Title = "Implement E2E testing framework"
        Project = "MBS-to-CMake"
        Priority = "P1"
        Status = "todo"
        NextAction = "Prepare sample projects for automated testing"
    },
    @{
        Title = "Verify converted CMake build results"
        Project = "MBS-to-CMake"
        Priority = "P1"
        Status = "todo"
        NextAction = "Compare original and converted project builds"
    },
    @{
        Title = "Investigate CC-RX compiler options"
        Project = "Compiler Integration"
        Priority = "P2"
        Status = "in-progress"
        NextAction = "Compare CC-RX options with generated CMake commands"
    },
    @{
        Title = "Investigate CC-RL linker behavior"
        Project = "Compiler Integration"
        Priority = "P2"
        Status = "todo"
        NextAction = "Prepare minimal reproducible project"
    },
    @{
        Title = "Improve cross-platform PowerShell scripts"
        Project = "Test Automation"
        Priority = "P2"
        Status = "todo"
        NextAction = "Test scripts on Windows and Ubuntu"
    },
    @{
        Title = "Investigate e2 studio automation"
        Project = "IDE Automation"
        Priority = "P2"
        Status = "todo"
        NextAction = "Evaluate SWTBot integration approach"
    },
    @{
        Title = "Review Gerrit changes"
        Project = "Code Review"
        Priority = "P1"
        Status = "todo"
        NextAction = "Review pending changes and provide feedback"
    },
    @{
        Title = "Document CMake conversion limitations"
        Project = "MBS-to-CMake"
        Priority = "P2"
        Status = "todo"
        NextAction = "Collect known unsupported project settings"
    },
    @{
        Title = "Prepare weekly engineering report"
        Project = "Engineering Management"
        Priority = "P2"
        Status = "todo"
        NextAction = "Summarize completed tasks and technical blockers"
    }
)

foreach ($task in $tasks) {

    Write-Host "Creating: $($task.Title)" -ForegroundColor Cyan

    & .\work.ps1 add `
        --title $task.Title `
        --project $task.Project `
        --priority $task.Priority `
        --status $task.Status `
        --next-action $task.NextAction

    if ($LASTEXITCODE -ne 0) {
        throw "Failed to create task: $($task.Title)"
    }
}

# Generate dashboard
& .\work.ps1 dashboard

# Generate daily plan
& .\work.ps1 today

# Show all tasks
& .\work.ps1 list

Write-Host ""
Write-Host "Sample tasks created successfully!" -ForegroundColor Green