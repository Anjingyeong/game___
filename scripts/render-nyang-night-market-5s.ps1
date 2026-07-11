[CmdletBinding()]
param(
    [string]$OutDir
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$ffmpeg = Get-Command ffmpeg -ErrorAction Stop
$ffprobe = Get-Command ffprobe -ErrorAction Stop
$projectRoot = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
if ([string]::IsNullOrWhiteSpace($OutDir)) {
    $OutDir = Join-Path $projectRoot 'art-tests\nyang-night-market-5s'
}
$outDir = [System.IO.Path]::GetFullPath($OutDir)
$stillsDir = Join-Path $outDir 'stills'
New-Item -ItemType Directory -Force -Path $outDir | Out-Null
New-Item -ItemType Directory -Force -Path $stillsDir | Out-Null

$fontPath = 'C\:/Windows/Fonts/malgun.ttf'
$duration = 5
$fps = 30

$previewPath = Join-Path $outDir 'nyang_night_market_5s_preview.mp4'
$equirectPath = Join-Path $outDir 'nyang_night_market_5s_equirect.mp4'
$youtubePath = Join-Path $outDir 'nyang_night_market_5s_youtube360.mp4'
$previewFilterPath = Join-Path $PSScriptRoot 'nyang-night-market-5s-preview.filter'
$equirectFilterPath = Join-Path $PSScriptRoot 'nyang-night-market-5s-equirect.filter'

# --- 16:9 flat preview (FRONT booth view) ---
$previewFilter = @"
[0:v]drawbox=x=0:y=0:w=iw:h=ih:color=0x0A0B1A@1:t=fill,
drawbox=x=0:y=0:w=iw:h=220:color=0x14132A@1:t=fill,
drawbox=x=0:y=500:w=iw:h=220:color=0x120C1A@1:t=fill,
drawbox=x=40:y=80:w=18:h=40:color=0xFF9A3C@0.95:t=fill,
drawbox=x=200:y=60:w=18:h=50:color=0xFFB14A@0.9:t=fill,
drawbox=x=360:y=90:w=18:h=35:color=0xFF9A3C@0.9:t=fill,
drawbox=x=900:y=70:w=18:h=45:color=0xFFB14A@0.95:t=fill,
drawbox=x=1100:y=85:w=18:h=40:color=0xFF9A3C@0.9:t=fill,
drawbox=x=80:y=420:w=220:h=140:color=0x2A1830@0.95:t=fill,
drawbox=x=980:y=430:w=220:h=130:color=0x241528@0.95:t=fill,
drawbox=x=480:y=380:w=320:h=200:color=0x1E2238@0.98:t=fill,
drawbox=x=490:y=390:w=300:h=12:color=0x3DFFF0@0.85:t=fill,
drawbox=x=490:y=558:w=300:h=12:color=0xFF4FC3@0.75:t=fill,
drawtext=fontfile='$fontPath':text='NYANG NIGHT MARKET RANGE':x=430:y=30:fontsize=36:fontcolor=0xFFD85A:box=1:boxcolor=0x1A0A20@0.8:boxborderw=10,
drawtext=fontfile='$fontPath':text='FRONT BOOTH / YAW 0':x=470:y=410:fontsize=28:fontcolor=0xD9F7FF:box=1:boxcolor=0x00131D@0.75:boxborderw=8,
drawbox=x=160:y=250:w=110:h=110:color=0xFFD85A@0.95:t=fill:enable='lt(t,1.5)',
drawbox=x=1010:y=250:w=110:h=110:color=0xFFD85A@0.95:t=fill:enable='lt(t,1.5)',
drawtext=fontfile='$fontPath':text='CAT L':x=175:y=375:fontsize=26:fontcolor=white:box=1:boxcolor=0x1A0A20@0.8:boxborderw=6:enable='lt(t,1.5)',
drawtext=fontfile='$fontPath':text='CAT R':x=1025:y=375:fontsize=26:fontcolor=white:box=1:boxcolor=0x1A0A20@0.8:boxborderw=6:enable='lt(t,1.5)',
drawbox=x=145:y=230:w=140:h=160:color=0xFF7300@0.95:t=fill:enable='between(t,1.5,3.5)',
drawbox=x=995:y=230:w=140:h=160:color=0xFF7300@0.95:t=fill:enable='between(t,1.5,3.5)',
drawtext=fontfile='$fontPath':text='HIT!':x=175:y=285:fontsize=40:fontcolor=0xFFF2A8:box=1:boxcolor=0x571600@0.9:boxborderw=8:enable='between(t,1.5,3.5)',
drawtext=fontfile='$fontPath':text='HIT!':x=1025:y=285:fontsize=40:fontcolor=0xFFF2A8:box=1:boxcolor=0x571600@0.9:boxborderw=8:enable='between(t,1.5,3.5)',
drawtext=fontfile='$fontPath':text='AUTO FIRE x2':x=520:y=480:fontsize=28:fontcolor=0xFFF2A8:box=1:boxcolor=0x571600@0.85:boxborderw=8:enable='between(t,1.5,3.5)',
drawtext=fontfile='$fontPath':text='CLEAR - 5s ART TEST':x=400:y=300:fontsize=48:fontcolor=0xFFF2A8:box=1:boxcolor=0x073045@0.9:boxborderw=16:enable='gte(t,3.5)',
drawtext=fontfile='$fontPath':text='0-1.5 START | 1.5-3.5 HIT | 3.5-5 END':x=300:y=660:fontsize=24:fontcolor=0xD9F7FF:box=1:boxcolor=0x00131D@0.75:boxborderw=8[outv]
"@

# --- 2:1 equirectangular full sphere ---
$equirectFilter = @"
[0:v]drawbox=x=0:y=0:w=iw:h=ih:color=0x0A0B1A@1:t=fill,
drawbox=x=0:y=0:w=iw:h=180:color=0x12122A@1:t=fill,
drawbox=x=0:y=700:w=iw:h=260:color=0x100C18@1:t=fill,
drawgrid=width=240:height=120:thickness=1:color=0x2A3A5A@0.25,
drawbox=x=0:y=638:w=iw:h=3:color=0xFF9A3C@0.55:t=fill,
drawbox=x=957:y=0:w=6:h=ih:color=0x3DFFF0@0.35:t=fill,
drawbox=x=40:y=40:w=22:h=50:color=0xFF9A3C@0.95:t=fill,
drawbox=x=280:y=30:w=22:h=55:color=0xFFB14A@0.9:t=fill,
drawbox=x=520:y=45:w=22:h=45:color=0xFF9A3C@0.9:t=fill,
drawbox=x=760:y=25:w=22:h=60:color=0xFFB14A@0.95:t=fill,
drawbox=x=1140:y=35:w=22:h=50:color=0xFF9A3C@0.9:t=fill,
drawbox=x=1380:y=28:w=22:h=55:color=0xFFB14A@0.95:t=fill,
drawbox=x=1620:y=40:w=22:h=48:color=0xFF9A3C@0.9:t=fill,
drawbox=x=1860:y=32:w=22:h=52:color=0xFFB14A@0.9:t=fill,
drawbox=x=60:y=720:w=260:h=160:color=0x2A1830@0.95:t=fill,
drawbox=x=400:y=740:w=220:h=140:color=0x241528@0.95:t=fill,
drawbox=x=1280:y=730:w=240:h=150:color=0x2A1830@0.95:t=fill,
drawbox=x=1600:y=750:w=260:h=140:color=0x241528@0.95:t=fill,
drawbox=x=780:y=420:w=360:h=220:color=0x1E2238@0.98:t=fill,
drawbox=x=790:y=430:w=340:h=14:color=0x3DFFF0@0.9:t=fill,
drawbox=x=790:y=616:w=340:h=14:color=0xFF4FC3@0.8:t=fill,
drawtext=fontfile='$fontPath':text='FRONT / YAW 0  SAEGYEOK BOOTH':x=790:y=500:fontsize=28:fontcolor=0xD9F7FF:box=1:boxcolor=0x00131D@0.75:boxborderw=10,
drawtext=fontfile='$fontPath':text='NYANG NIGHT MARKET RANGE 360':x=560:y=40:fontsize=40:fontcolor=0xFFD85A:box=1:boxcolor=0x1A0A20@0.82:boxborderw=12,
drawtext=fontfile='$fontPath':text='REAR MARKET LANE':x=20:y=200:fontsize=26:fontcolor=0xFF4FC3:box=1:boxcolor=0x1A0A20@0.75:boxborderw=8,
drawtext=fontfile='$fontPath':text='REAR MARKET LANE':x=1680:y=200:fontsize=26:fontcolor=0xFF4FC3:box=1:boxcolor=0x1A0A20@0.75:boxborderw=8,
drawbox=x=300:y=500:w=130:h=130:color=0xFFD85A@0.95:t=fill:enable='lt(t,1.5)',
drawbox=x=1480:y=500:w=130:h=130:color=0xFFD85A@0.95:t=fill:enable='lt(t,1.5)',
drawtext=fontfile='$fontPath':text='CAT L':x=320:y=650:fontsize=30:fontcolor=white:box=1:boxcolor=0x1A0A20@0.8:boxborderw=8:enable='lt(t,1.5)',
drawtext=fontfile='$fontPath':text='CAT R':x=1500:y=650:fontsize=30:fontcolor=white:box=1:boxcolor=0x1A0A20@0.8:boxborderw=8:enable='lt(t,1.5)',
drawbox=x=280:y=480:w=170:h=180:color=0xFF7300@0.95:t=fill:enable='between(t,1.5,3.5)',
drawbox=x=1460:y=480:w=170:h=180:color=0xFF7300@0.95:t=fill:enable='between(t,1.5,3.5)',
drawtext=fontfile='$fontPath':text='HIT!':x=310:y=540:fontsize=44:fontcolor=0xFFF2A8:box=1:boxcolor=0x571600@0.9:boxborderw=10:enable='between(t,1.5,3.5)',
drawtext=fontfile='$fontPath':text='HIT!':x=1490:y=540:fontsize=44:fontcolor=0xFFF2A8:box=1:boxcolor=0x571600@0.9:boxborderw=10:enable='between(t,1.5,3.5)',
drawtext=fontfile='$fontPath':text='AUTO FIRE  L+R  HIT':x=780:y=560:fontsize=30:fontcolor=0xFFF2A8:box=1:boxcolor=0x571600@0.88:boxborderw=10:enable='between(t,1.5,3.5)',
drawtext=fontfile='$fontPath':text='CLEAR - 5s ART TEST COMPLETE':x=620:y=450:fontsize=42:fontcolor=0xFFF2A8:box=1:boxcolor=0x073045@0.9:boxborderw=18:enable='gte(t,3.5)',
drawtext=fontfile='$fontPath':text='0-1.5 START  |  1.5-3.5 HIT  |  3.5-5 END':x=520:y=100:fontsize=28:fontcolor=0xD9F7FF:box=1:boxcolor=0x00131D@0.75:boxborderw=8,
drawtext=fontfile='$fontPath':text='WASD / DRAG ON YOUTUBE 360  -  NYANG NIGHT MARKET RANGE':x=420:y=880:fontsize=26:fontcolor=0xD9F7FF:box=1:boxcolor=0x00131D@0.75:boxborderw=8[outv]
"@

[System.IO.File]::WriteAllText($previewFilterPath, $previewFilter, [System.Text.UTF8Encoding]::new($false))
[System.IO.File]::WriteAllText($equirectFilterPath, $equirectFilter, [System.Text.UTF8Encoding]::new($false))

Write-Host "1/5 preview 1280x720: $previewPath"
$previewColor = "color=c=0x0A0B1A:s=1280x720:r=${fps}:d=${duration}"
$previewTone = "sine=frequency=523.25:sample_rate=48000:duration=${duration}"
& $ffmpeg.Source -y `
    -f lavfi -i $previewColor `
    -f lavfi -i $previewTone `
    -filter_complex_script $previewFilterPath `
    -map '[outv]' -map '1:a:0' `
    -c:v libx264 -profile:v high -level:v 4.1 -pix_fmt yuv420p -preset medium -crf 20 -g 60 `
    -c:a aac -b:a 128k -movflags +faststart -shortest `
    $previewPath
if ($LASTEXITCODE -ne 0) { throw "Preview render failed. exit=$LASTEXITCODE" }

Write-Host "2/5 equirect 1920x960: $equirectPath"
$equirectColor = "color=c=0x0A0B1A:s=1920x960:r=${fps}:d=${duration}"
$equirectTone = "sine=frequency=440:sample_rate=48000:duration=${duration}"
& $ffmpeg.Source -y `
    -f lavfi -i $equirectColor `
    -f lavfi -i $equirectTone `
    -filter_complex_script $equirectFilterPath `
    -map '[outv]' -map '1:a:0' `
    -c:v libx264 -profile:v high -level:v 4.2 -pix_fmt yuv420p -preset medium -crf 20 -g 60 `
    -c:a aac -b:a 128k -movflags +faststart -shortest `
    $equirectPath
if ($LASTEXITCODE -ne 0) { throw "Equirect render failed. exit=$LASTEXITCODE" }

Write-Host "3/5 stills from equirect"
$stills = @(
    @{ Time = '0.5'; Name = 'start-0.5s.png' },
    @{ Time = '2.5'; Name = 'hit-2.5s.png' },
    @{ Time = '4.5'; Name = 'end-4.5s.png' }
)
foreach ($s in $stills) {
    $path = Join-Path $stillsDir $s.Name
    & $ffmpeg.Source -y -ss $s.Time -i $equirectPath -frames:v 1 -update 1 -q:v 2 $path
    if ($LASTEXITCODE -ne 0) { throw "Still extract failed for $($s.Name). exit=$LASTEXITCODE" }
    Write-Host "  still: $path"
}

Write-Host "4/5 spherical metadata inject: $youtubePath"
$env:PATH = 'C:\msys64\ucrt64\bin;' + $env:PATH
& (Join-Path $projectRoot 'Run-360-Automation.ps1') -InputVideo $equirectPath -OutputVideo $youtubePath
if ($LASTEXITCODE -ne 0) { throw "Metadata inject failed. exit=$LASTEXITCODE" }

Write-Host "5/5 probe durations"
function Get-DurationSec([string]$Path) {
    $raw = & $ffprobe.Source -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 $Path
    return [double]::Parse(($raw | Select-Object -First 1).ToString().Trim(), [System.Globalization.CultureInfo]::InvariantCulture)
}
function Get-Size([string]$Path) {
    $raw = & $ffprobe.Source -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0:s=x $Path
    return ($raw | Select-Object -First 1).ToString().Trim()
}

$previewDur = Get-DurationSec $previewPath
$equirectDur = Get-DurationSec $equirectPath
$youtubeDur = Get-DurationSec $youtubePath
$previewSize = Get-Size $previewPath
$equirectSize = Get-Size $equirectPath
$youtubeSize = Get-Size $youtubePath

Write-Host "preview:  $previewSize  ${previewDur}s"
Write-Host "equirect: $equirectSize  ${equirectDur}s"
Write-Host "youtube:  $youtubeSize  ${youtubeDur}s"
Write-Host "DONE: $outDir"
