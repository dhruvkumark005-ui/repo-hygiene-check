[CmdletBinding()]
param([switch]$NoPath)

$ErrorActionPreference = 'Stop'
$binaryName = 'repoquality.exe'
$sourceBinary = Join-Path $PSScriptRoot $binaryName
$installDirectory = Join-Path ([Environment]::GetFolderPath('LocalApplicationData')) 'Programs\RepoQualityKit'
$targetBinary = Join-Path $installDirectory $binaryName

if (-not (Test-Path -LiteralPath $sourceBinary -PathType Leaf)) {
    throw "Cannot find $binaryName beside this installer. Extract the complete release ZIP first."
}

New-Item -ItemType Directory -Path $installDirectory -Force | Out-Null
Copy-Item -LiteralPath $sourceBinary -Destination $targetBinary -Force
$version = & $targetBinary --version
if ($LASTEXITCODE -ne 0) {
    Remove-Item -LiteralPath $targetBinary -Force -ErrorAction SilentlyContinue
    throw 'The installed executable did not pass its version check. Installation was rolled back.'
}

if (-not $NoPath) {
    $userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
    $pathEntries = @($userPath -split ';' | Where-Object { $_.Trim() })
    $alreadyPresent = $pathEntries | Where-Object { $_.TrimEnd('\') -ieq $installDirectory.TrimEnd('\') }
    if (-not $alreadyPresent) {
        [Environment]::SetEnvironmentVariable('Path', ((@($pathEntries) + $installDirectory) -join ';'), 'User')
    }
    $processPathEntry = @($env:Path -split ';' | Where-Object {
        $_.TrimEnd('\') -ieq $installDirectory.TrimEnd('\')
    })
    if ($processPathEntry.Count -eq 0) { $env:Path = "$env:Path;$installDirectory" }
}

Write-Host "Installed $version to $installDirectory" -ForegroundColor Green
if ($NoPath) {
    Write-Host ('Run it with: "' + $targetBinary + '" <repository-path>')
} else {
    Write-Host 'Open a new PowerShell window, then run: repoquality <repository-path>'
}
