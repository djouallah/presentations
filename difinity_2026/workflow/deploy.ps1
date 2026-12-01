# Deploy the stores dbt project to Fabric with the Fabric CLI, then run it.
# Needs: pip install ms-fabric-cli, and fab auth login (the tenant of the `workshop` workspace).
#   .\deploy.ps1          deploy and run
#   .\deploy.ps1 -NoRun   deploy only
param([switch]$NoRun)
Set-Location $PSScriptRoot
$ws = "workshop.Workspace"
$files = "$ws/demo.Lakehouse/Files"
$pipeline = "$ws/run_stores.DataPipeline"

function Invoke-Fab {
    fab @args
    if ($LASTEXITCODE -ne 0) { throw "fab $args failed" }
}

# 1. The lakehouse, the notebook (the launcher) and the pipeline (with its timeout).
#    deploy.yml keeps unpublish off: nothing else in the workspace is touched.
Invoke-Fab deploy --config deploy.yml --target_env demo -f

# 2. The data and the dbt project -> the lakehouse Files. fab cp has no recursive copy from a
#    local folder yet, so one folder and one file at a time. The old project copy is removed first.
fab mkdir "$files/stores" 2>$null | Out-Null
Invoke-Fab cp -f data/sales.csv "$files/stores/"
$project = "$files/dbt/stores"
fab rm -f $project 2>$null | Out-Null
fab mkdir "$files/dbt" 2>$null | Out-Null   # fab mkdir doesn't create parent folders
foreach ($dir in "", "/models", "/tests") { Invoke-Fab mkdir "$project$dir" }
$sources = @("dbt_project.yml", "profiles.yml") +
           (Get-ChildItem models, tests -File | ForEach-Object { "$($_.Directory.Name)/$($_.Name)" })
foreach ($file in $sources) {
    $folder = Split-Path $file -Parent
    $target = if ($folder) { "$project/$folder/" } else { "$project/" }
    Invoke-Fab cp -f $file $target
}

# 3. Run the pipeline and wait for it.
if (-not $NoRun) {
    Invoke-Fab job run $pipeline --timeout 1800
}

# 4. The schedule: daily at 06:00 UTC, created only once (each run-sch call adds another schedule).
if ((fab job run-list $pipeline --schedule) -match "No schedules found") {
    Invoke-Fab job run-sch $pipeline --type daily --interval 06:00 `
        --start 2026-12-01T00:00:00 --end 2027-12-31T23:59:00 --enable
}
fab job run-list $pipeline --schedule
