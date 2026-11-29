<#
.SYNOPSIS
    Installs the Myanmar Bibles bundles into ProPresenter 7 on Windows.

.DESCRIPTION
    Copies each bundle from bibles/ into the ProPresenter Bibles folder and
    MERGES its entry into BibleData.proPref, keeping every translation that is
    already installed. The old instructions told you to delete BibleData.proPref
    and drop a replacement in, which silently removed your other Bibles.

    Close ProPresenter before running, and run this from an elevated PowerShell
    prompt (ProgramData\RenewedVision usually needs administrator rights).

    With no -Languages it lists the languages and asks which to install, so a
    church installs only the Bibles it reads. Run it again to add more.

.PARAMETER Languages
    Language codes to install without asking, from "languages" in bibles.json
    (for example ctd,eng), or "all".

.PARAMETER BiblesPath
    Override the ProPresenter Bibles folder.

.PARAMETER WhatIf
    Show what would change without writing anything.

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File tools\install-windows.ps1

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File tools\install-windows.ps1 -Languages ctd,eng
#>
[CmdletBinding(SupportsShouldProcess = $true)]
param(
    [string[]]$Languages,
    [string]$BiblesPath = (Join-Path $env:ProgramData 'RenewedVision\ProPresenter\Bibles')
)

$ErrorActionPreference = 'Stop'

$repoRoot = Split-Path -Parent $PSScriptRoot
# -Encoding UTF8: Windows PowerShell 5.1 otherwise reads the file as ANSI and
# garbles the Burmese names.
$manifest = Get-Content (Join-Path $repoRoot 'bibles.json') -Raw -Encoding UTF8 | ConvertFrom-Json
# Let the console show Burmese names (needs a font with Myanmar script, as
# Windows Terminal and Windows 10+ consoles have).
try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch { }

try { $Host.UI.RawUI.WindowTitle = 'Myanmar Bibles for ProPresenter - Khual Web Service' } catch { }
Write-Host ''
Write-Host '  ==================================================' -ForegroundColor DarkYellow
Write-Host '    Myanmar Bibles for ProPresenter' -ForegroundColor Yellow
Write-Host '    by Khual Web Service  -  khual.net' -ForegroundColor Gray
Write-Host '  ==================================================' -ForegroundColor DarkYellow

if (Get-Process -Name 'ProPresenter' -ErrorAction SilentlyContinue) {
    throw 'ProPresenter is running. Quit it first, then run this script again.'
}

# --- which languages -------------------------------------------------------
# Only languages that have a Bible here, in the order bibles.json lists them.
$offered = @($manifest.languages | Where-Object {
    $code = $_.code
    @($manifest.bibles | Where-Object { $_.language -eq $code }).Count -gt 0
})

function Get-Choice([string]$answer) {
    # Turns "1 15", "1,15" or "a" into language codes; $null if not valid.
    $answer = $answer.Trim()
    if ($answer -eq '') {
        return @($offered | Where-Object { $_.default } | ForEach-Object { $_.code })
    }
    if ($answer -match '^(a|all)$') { return @($offered | ForEach-Object { $_.code }) }
    $codes = @()
    foreach ($token in ($answer -split '[\s,;]+' | Where-Object { $_ })) {
        $number = 0
        if (-not [int]::TryParse($token, [ref]$number) -or $number -lt 1 -or $number -gt $offered.Count) {
            return $null
        }
        $codes += $offered[$number - 1].code
    }
    return @($codes | Select-Object -Unique)
}

if ($Languages) {
    $wanted = @($Languages | ForEach-Object { $_ -split ',' } | ForEach-Object { $_.Trim().ToLower() } | Where-Object { $_ })
    if ($wanted -contains 'all') {
        $selected = @($offered | ForEach-Object { $_.code })
    } else {
        $unknown = @($wanted | Where-Object { $_ -notin @($offered | ForEach-Object { $_.code }) })
        if ($unknown.Count) {
            throw "Unknown language code(s): $($unknown -join ', '). Use: $(($offered | ForEach-Object { $_.code }) -join ', '), or all."
        }
        $selected = $wanted
    }
} else {
    Write-Host ''
    Write-Host 'Which Bibles do you want to install?'
    Write-Host ''
    for ($i = 0; $i -lt $offered.Count; $i++) {
        $code = $offered[$i].code
        $abbrs = ($manifest.bibles | Where-Object { $_.language -eq $code } | ForEach-Object { $_.abbreviation }) -join ', '
        Write-Host ('  {0,2}  {1,-20} {2}' -f ($i + 1), $offered[$i].name, $abbrs)
        foreach ($named in @($manifest.bibles | Where-Object { $_.language -eq $code -and $_.local_name })) {
            Write-Host ('{0,28}{1} = {2}' -f '', $named.abbreviation, $named.local_name)
        }
    }
    $defaults = ($offered | Where-Object { $_.default } | ForEach-Object { $_.name }) -join ' and '
    Write-Host ''
    Write-Host 'Type the numbers you want, with spaces between them (for example: 1 15).'
    Write-Host "Type A for all of them. Press Enter alone for $defaults."
    while ($true) {
        $selected = Get-Choice (Read-Host 'Your choice')
        if ($null -ne $selected -and $selected.Count) { break }
        Write-Host "Please type numbers from 1 to $($offered.Count), or A."
    }
}

$bibles = @($manifest.bibles | Where-Object { $_.language -in $selected })
Write-Host "`nInstalling: $(($bibles | ForEach-Object { $_.abbreviation }) -join ', ')`n"

if (-not (Test-Path $BiblesPath)) {
    if ($PSCmdlet.ShouldProcess($BiblesPath, 'Create Bibles folder')) {
        New-Item -ItemType Directory -Path $BiblesPath -Force | Out-Null
    }
}

$prefFile = Join-Path $BiblesPath 'BibleData.proPref'

# Read the entries that are already installed so nothing gets lost.
$entries = [System.Collections.Generic.List[string]]::new()
if (Test-Path $prefFile) {
    $backup = "$prefFile.backup-$(Get-Date -Format 'yyyyMMdd-HHmmss')"
    if ($PSCmdlet.ShouldProcess($prefFile, "Back up to $(Split-Path -Leaf $backup)")) {
        Copy-Item $prefFile $backup
        Write-Host "Backed up existing BibleData.proPref to $backup"
    }
    $existing = Get-Content $prefFile -Raw
    if ($existing -match 'InstalledBiblesNew=\[(.*)\];') {
        foreach ($match in [regex]::Matches($Matches[1], '"([^"]*)"')) {
            $entries.Add($match.Groups[1].Value)
        }
    }
}

foreach ($bible in $bibles) {
    # Readable folder here, UUID folder once installed - ProPresenter requires
    # the installed folder to be named for the UUID in BibleData.proPref.
    $source = Join-Path (Join-Path $repoRoot 'bibles') $bible.abbreviation
    $target = Join-Path $BiblesPath $bible.uuid

    if (-not (Test-Path $source)) {
        Write-Warning "Skipping $($bible.abbreviation): $source not found"
        continue
    }

    if ($PSCmdlet.ShouldProcess($target, "Install $($bible.abbreviation) - $($bible.name)")) {
        if (Test-Path $target) { Remove-Item $target -Recurse -Force }
        New-Item -ItemType Directory -Path $target -Force | Out-Null
        # USX_1 is only there for older ProPresenter builds; USX is what current
        # versions read, so the install stays lean. Copy-Item -Exclude does not
        # filter directories reliably, so the top level is walked by hand.
        Get-ChildItem -LiteralPath $source | Where-Object { $_.Name -ne 'USX_1' } |
            ForEach-Object { Copy-Item -LiteralPath $_.FullName -Destination $target -Recurse -Force }
        Write-Host "Installed $($bible.abbreviation) - $($bible.name)"
    }

    # Drop any entry with the same UUID or the same abbreviation, then re-add.
    $stale = $entries | Where-Object {
        $parts = $_ -split '\|'
        $parts[0] -eq $bible.uuid -or $parts[1] -eq $bible.abbreviation
    }
    foreach ($item in @($stale)) { $entries.Remove($item) | Out-Null }
    $entries.Add("$($bible.uuid)|$($bible.abbreviation)|$($bible.name)|1")
}

$quoted = ($entries | ForEach-Object { '"' + $_ + '"' }) -join ','
$contents = "InstalledBiblesNew=[$quoted];"

if ($PSCmdlet.ShouldProcess($prefFile, 'Write merged BibleData.proPref')) {
    # ProPresenter reads this as plain ASCII - no BOM.
    [System.IO.File]::WriteAllText($prefFile, $contents, [System.Text.UTF8Encoding]::new($false))
    Write-Host "`nBibleData.proPref now lists $($entries.Count) translation(s)."
}

Write-Host 'Done. Start ProPresenter and open the Bible view.'
Write-Host 'Help and updates: https://khual.net/myanmar-bibles' -ForegroundColor Gray
Write-Host 'Made free for churches by Khual Web Service - khual.net' -ForegroundColor DarkYellow
