[CmdletBinding()]
param(
    [Parameter(Mandatory = $true, Position = 0)]
    [ValidateNotNullOrEmpty()]
    [string]$InputVideo,

    [Parameter(Position = 1)]
    [string]$OutputVideo,

    [switch]$SkipAspectRatioCheck
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function Get-BigEndianUInt32 {
    param([byte[]]$Bytes, [int]$Offset)

    return ([uint32]$Bytes[$Offset] -shl 24) -bor
        ([uint32]$Bytes[$Offset + 1] -shl 16) -bor
        ([uint32]$Bytes[$Offset + 2] -shl 8) -bor
        [uint32]$Bytes[$Offset + 3]
}

function Get-BigEndianUInt64 {
    param([byte[]]$Bytes, [int]$Offset)

    $high = [uint64](Get-BigEndianUInt32 -Bytes $Bytes -Offset $Offset)
    $low = [uint64](Get-BigEndianUInt32 -Bytes $Bytes -Offset ($Offset + 4))
    return ($high -shl 32) -bor $low
}

function Get-Mp4Atoms {
    param([byte[]]$Bytes, [int]$Start, [int]$End)

    $atoms = [System.Collections.Generic.List[object]]::new()
    $offset = $Start
    while ($offset + 8 -le $End) {
        $size = [uint64](Get-BigEndianUInt32 -Bytes $Bytes -Offset $offset)
        $type = [System.Text.Encoding]::ASCII.GetString($Bytes, $offset + 4, 4)
        $headerSize = 8
        if ($size -eq 1) {
            if ($offset + 16 -gt $End) { break }
            $size = Get-BigEndianUInt64 -Bytes $Bytes -Offset ($offset + 8)
            $headerSize = 16
        }
        if ($size -eq 0) { $size = [uint64]($End - $offset) }
        if ($size -lt $headerSize -or $size -gt [uint64]($End - $offset)) { break }

        $atoms.Add([pscustomobject]@{
            Type = $type
            Offset = $offset
            DataOffset = $offset + $headerSize
            End = $offset + [int]$size
        })
        $offset += [int]$size
    }
    return $atoms
}

function Get-VideoDimensions {
    param([string]$Path)

    [byte[]]$bytes = [System.IO.File]::ReadAllBytes($Path)
    $rootAtoms = Get-Mp4Atoms -Bytes $bytes -Start 0 -End $bytes.Length
    $moov = $rootAtoms | Where-Object Type -eq 'moov' | Select-Object -First 1
    if ($null -eq $moov) { throw 'MP4의 moov atom을 찾지 못했습니다.' }

    $tracks = Get-Mp4Atoms -Bytes $bytes -Start $moov.DataOffset -End $moov.End | Where-Object Type -eq 'trak'
    foreach ($track in $tracks) {
        $trackAtoms = Get-Mp4Atoms -Bytes $bytes -Start $track.DataOffset -End $track.End
        $tkhd = $trackAtoms | Where-Object Type -eq 'tkhd' | Select-Object -First 1
        $mdia = $trackAtoms | Where-Object Type -eq 'mdia' | Select-Object -First 1
        if ($null -eq $tkhd -or $null -eq $mdia) { continue }

        $mediaAtoms = Get-Mp4Atoms -Bytes $bytes -Start $mdia.DataOffset -End $mdia.End
        $hdlr = $mediaAtoms | Where-Object Type -eq 'hdlr' | Select-Object -First 1
        if ($null -eq $hdlr -or $hdlr.DataOffset + 12 -gt $hdlr.End) { continue }
        $handlerType = [System.Text.Encoding]::ASCII.GetString($bytes, $hdlr.DataOffset + 8, 4)
        if ($handlerType -ne 'vide') { continue }

        $version = $bytes[$tkhd.DataOffset]
        $dimensionOffset = if ($version -eq 0) { 76 } elseif ($version -eq 1) { 88 } else { throw "지원하지 않는 tkhd 버전: $version" }
        if ($tkhd.DataOffset + $dimensionOffset + 8 -gt $tkhd.End) { throw '영상 트랙의 크기 정보를 읽을 수 없습니다.' }
        $width = (Get-BigEndianUInt32 -Bytes $bytes -Offset ($tkhd.DataOffset + $dimensionOffset)) / 65536
        $height = (Get-BigEndianUInt32 -Bytes $bytes -Offset ($tkhd.DataOffset + $dimensionOffset + 4)) / 65536
        return [pscustomobject]@{ Width = $width; Height = $height }
    }
    throw 'MP4에서 video 트랙을 찾지 못했습니다.'
}

$inputPath = [System.IO.Path]::GetFullPath($InputVideo)
if (-not (Test-Path -LiteralPath $inputPath -PathType Leaf)) { throw "입력 영상이 없습니다: $inputPath" }
if ([System.IO.Path]::GetExtension($inputPath).ToLowerInvariant() -notin '.mp4', '.mov') { throw 'MP4 또는 MOV 파일만 지원합니다.' }

if ([string]::IsNullOrWhiteSpace($OutputVideo)) {
    $baseName = [System.IO.Path]::GetFileNameWithoutExtension($inputPath)
    $extension = [System.IO.Path]::GetExtension($inputPath)
    $outputPath = Join-Path ([System.IO.Path]::GetDirectoryName($inputPath)) "$baseName.youtube-360$extension"
} else {
    $outputPath = [System.IO.Path]::GetFullPath($OutputVideo)
}
if ($inputPath -eq $outputPath) { throw '원본 보존을 위해 입력과 출력 파일은 달라야 합니다.' }

$dimensions = Get-VideoDimensions -Path $inputPath
$isEquirectangular = [math]::Abs($dimensions.Width - (2 * $dimensions.Height)) -lt 0.01
if (-not $SkipAspectRatioCheck -and -not $isEquirectangular) {
    throw "2:1 equirectangular 영상이 아닙니다: $($dimensions.Width)x$($dimensions.Height). Godot/Blender에서 2:1 구면 영상으로 다시 렌더링하거나 -SkipAspectRatioCheck를 명시하세요."
}

$python = Get-Command py -ErrorAction SilentlyContinue
if ($null -eq $python) {
    $python = Get-Command python -ErrorAction Stop
}
$injector = Join-Path $PSScriptRoot '..\vendor\spatial-media\spatialmedia\__main__.py'
if (-not (Test-Path -LiteralPath $injector -PathType Leaf)) { throw 'Spatial Media Injector가 없습니다. vendor/spatial-media를 복구하세요.' }

Write-Host "입력: $inputPath ($($dimensions.Width)x$($dimensions.Height))"
Write-Host "출력: $outputPath"
& $python.Source $injector -i --stereo=none $inputPath $outputPath
if ($LASTEXITCODE -ne 0) { throw "360° 메타데이터 주입에 실패했습니다. exit code: $LASTEXITCODE" }

$inspectionLines = & $python.Source $injector $outputPath 2>&1
if ($LASTEXITCODE -ne 0) { throw "생성된 파일 검사에 실패했습니다. exit code: $LASTEXITCODE" }
$inspection = [string]::Join([Environment]::NewLine, [string[]]$inspectionLines)
if ($inspection -notmatch 'Spherical = true' -or $inspection -notmatch 'ProjectionType = equirectangular') {
    throw "생성 파일에 필요한 360° 메타데이터가 확인되지 않았습니다.`n$inspection"
}

$reportPath = [System.IO.Path]::ChangeExtension($outputPath, '.youtube-360-report.txt')
@(
    'YouTube 360° 준비 완료'
    "Input: $inputPath"
    "Output: $outputPath"
    "Dimensions: $($dimensions.Width)x$($dimensions.Height)"
    "Equirectangular 2:1 verified: $isEquirectangular"
    ''
    'Injector inspection:'
    $inspection
) | Set-Content -LiteralPath $reportPath -Encoding utf8

Write-Host "완료: $outputPath"
Write-Host "검사 보고서: $reportPath"
