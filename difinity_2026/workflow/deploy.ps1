# Deploy the stores dbt project to Fabric with the Fabric CLI, then run it.
# Needs: pip install ms-fabric-cli, and fab auth login (the tenant of the `power` workspace).
#   .\deploy.ps1          deploy and run
#   .\deploy.ps1 -NoRun   deploy only
param([switch]$NoRun)
Set-Location $PSScriptRoot
$lake = "power.Workspace/demo.Lakehouse/Files/dbt/stores"

function Invoke-Fab {
    fab @args
    if ($LASTEXITCODE -ne 0) { throw "fab $args failed" }
}

# 1. The dbt project -> the lakehouse Files. fab cp has no recursive copy from a local folder
#    yet, so one folder and one file at a time. The old copy is removed first.
fab rm -f $lake 2>$null | Out-Null
foreach ($dir in "", "/models", "/tests") { Invoke-Fab mkdir "$lake$dir" }
$files = @("dbt_project.yml", "profiles.yml") +
         (Get-ChildItem models, tests -File | ForEach-Object { "$($_.Directory.Name)/$($_.Name)" })
foreach ($file in $files) {
    $folder = Split-Path $file -Parent
    $target = if ($folder) { "$lake/$folder/" } else { "$lake/" }
    Invoke-Fab cp -f $file $target
}

# 2. The notebook (the launcher) and the pipeline (the schedule, with its timeout).
#    deploy.yml keeps unpublish off: nothing else in the workspace is touched.
Invoke-Fab deploy --config deploy.yml --target_env demo -f

# 3. Run the pipeline and wait for it.
if (-not $NoRun) {
    Invoke-Fab job run power.Workspace/run_stores.DataPipeline --timeout 1800
}

# 4. The schedule: daily at 06:00 UTC, created only once (each run-sch call adds another schedule).
$pipeline = "power.Workspace/run_stores.DataPipeline"
if ((fab job run-list $pipeline --schedule) -match "No schedules found") {
    Invoke-Fab job run-sch $pipeline --type daily --interval 06:00 `
        --start 2026-12-01T00:00:00 --end 2027-12-31T23:59:00 --enable
}
fab job run-list $pipeline --schedule
