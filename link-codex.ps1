#requires -Version 7.0

[CmdletBinding()]
param(
    [string[]]$Name,
    [string]$Destination = (Join-Path ([Environment]::GetFolderPath('UserProfile')) '.agents/skills')
)

$ErrorActionPreference = 'Stop'
if (-not $IsWindows) {
    throw 'Этот скрипт создаёт junction только в Windows. Для других хостов см. docs/hosts.md.'
}

$sourceRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot 'skills')).Path
$destinationRoot = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Destination)
$sources = @(Get-ChildItem -LiteralPath $sourceRoot -Directory | Where-Object {
    Test-Path -LiteralPath (Join-Path $_.FullName 'SKILL.md') -PathType Leaf
} | Sort-Object Name)

if ($Name) {
    $selected = foreach ($skillName in ($Name | Select-Object -Unique)) {
        $source = $sources | Where-Object Name -eq $skillName
        if (-not $source) {
            throw "Навык не найден: $skillName"
        }
        $source
    }
    $sources = @($selected)
}

function Assert-DirectPath {
    param([string]$Path)

    $cursor = $Path
    while ($cursor) {
        $item = Get-Item -LiteralPath $cursor -Force -ErrorAction SilentlyContinue
        if ($item -and ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
            throw "Укажи реальный путь без родительских ссылок: $cursor"
        }
        $parent = Split-Path -Parent $cursor
        if ($parent -eq $cursor) { break }
        $cursor = $parent
    }
}

Assert-DirectPath $sourceRoot
Assert-DirectPath $destinationRoot

$sourcePrefix = $sourceRoot.TrimEnd('\') + '\'
if ($destinationRoot.Equals($sourceRoot, [StringComparison]::OrdinalIgnoreCase) -or
    $destinationRoot.StartsWith($sourcePrefix, [StringComparison]::OrdinalIgnoreCase)) {
    throw "Каталог назначения находится внутри исходных навыков: $destinationRoot"
}

if ((Test-Path -LiteralPath $destinationRoot) -and
    -not (Test-Path -LiteralPath $destinationRoot -PathType Container)) {
    throw "Каталог назначения занят файлом: $destinationRoot"
}

$existing = if (Test-Path -LiteralPath $destinationRoot -PathType Container) {
    @(Get-ChildItem -LiteralPath $destinationRoot -Force)
} else {
    @()
}

$plan = foreach ($source in $sources) {
    $path = Join-Path $destinationRoot $source.Name
    $item = $existing | Where-Object Name -eq $source.Name
    if ($item) {
        $resolved = $null
        if ($item.PSIsContainer -and $item.LinkType -in @('Junction', 'SymbolicLink')) {
            try {
                $resolved = $item.ResolveLinkTarget($true)
            } catch {
                $resolved = $null
            }
        }
        if ($resolved -and $resolved.FullName.Equals($source.FullName, [StringComparison]::OrdinalIgnoreCase)) {
            continue
        }
        throw "Путь уже занят: $path. Скрипт не заменяет файлы, каталоги и ссылки на другой источник."
    }
    [pscustomobject]@{ Path = $path; Target = $source.FullName }
}

[IO.Directory]::CreateDirectory($destinationRoot) | Out-Null
foreach ($entry in $plan) {
    New-Item -ItemType Junction -Path $entry.Path -Target $entry.Target | Out-Null
    Write-Output "Junction: $($entry.Path) -> $($entry.Target)"
}

foreach ($source in $sources) {
    $link = Get-Item -LiteralPath (Join-Path $destinationRoot $source.Name) -Force
    $resolved = $link.ResolveLinkTarget($true)
    if (-not $resolved -or -not $resolved.FullName.Equals($source.FullName, [StringComparison]::OrdinalIgnoreCase)) {
        throw "Не удалось подтвердить цель ссылки: $($link.FullName)"
    }
}

Write-Output "Проверено подключённых навыков: $($sources.Count)"