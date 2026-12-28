[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
$installDirectory = Join-Path ([Environment]::GetFolderPath('LocalApplicationData')) 'Programs\RepoQualityKit'
$targetBinary = Join-Path $installDirectory 'repoquality.exe'

if (Test-Path -LiteralPath $targetBinary -PathType Leaf) {
    Remove-Item -LiteralPath $targetBinary -Force
}
$userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
if ($userPath) {
    $remaining = @($userPath -split ';' | Where-Object {
        $_.Trim() -and $_.TrimEnd('\') -ine $installDirectory.TrimEnd('\')
    })
    [Environment]::SetEnvironmentVariable('Path', ($remaining -join ';'), 'User')
}
if (Test-Path -LiteralPath $installDirectory -PathType Container) {
    $children = @(Get-ChildItem -LiteralPath $installDirectory -Force)
    if ($children.Count -eq 0) { Remove-Item -LiteralPath $installDirectory -Force }
}
Write-Host 'Repo Quality Kit has been uninstalled from this Windows user account.' -ForegroundColor Green
Write-Host 'Your repositories and report files were not modified.'
