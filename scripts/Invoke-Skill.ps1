<#
.SYNOPSIS
PowerShell runner for standalone skill repository dat-monte-carlo-risk-simulation.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/dat-monte-carlo-risk-simulation'
)

$ErrorActionPreference = 'Stop'
$SkillId = '221'
$SkillSlug = 'dat-monte-carlo-risk-simulation'
$RepoUrl = 'https://github.com/vbc-official/dat-monte-carlo-risk-simulation.git'

$RequiredInputs = @(
    @{ Field = 'Model Equation'; Detail = 'Formula linking uncertain input variables to the target KPI (revenue, cost, duration).' },
    @{ Field = 'Input Distributions'; Detail = 'Min/most-likely/max or mean/std for each uncertain driver.' },
    @{ Field = 'Correlations (Optional)'; Detail = 'Known positive or negative relationships between input drivers.' },
    @{ Field = 'Simulation Count & Seed'; Detail = 'Number of trials (typically 10,000+) and random seed for reproducibility.' }
)
$Checklist = @(
    'Reproducible Python (NumPy) simulation script with fixed random seed.',
    'Input distribution table documenting parameters and assumptions.',
    'Output summary (P10, P50, Mean, P90, and probability of meeting plan/target).',
    'Sensitivity ranking (top drivers of outcome variance).'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Monte Carlo Simulation for Revenue, Inventory, and Timeline Uncertainty'
            Category = 'Data Analytics & Spreadsheets'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
