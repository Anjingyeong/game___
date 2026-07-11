[CmdletBinding()]
param(
    [string]$SourceVideo,
    [string]$FinalVideo
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$ffmpeg = Get-Command ffmpeg -ErrorAction Stop
$projectRoot = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
if ([string]::IsNullOrWhiteSpace($SourceVideo)) {
    $SourceVideo = Join-Path $projectRoot 'nyang_360_before_metadata.mp4'
}
if ([string]::IsNullOrWhiteSpace($FinalVideo)) {
    $FinalVideo = Join-Path $projectRoot 'nyang_360_youtube_ready.mp4'
}
$sourcePath = [System.IO.Path]::GetFullPath($SourceVideo)
$finalPath = [System.IO.Path]::GetFullPath($FinalVideo)
$filterPath = Join-Path $PSScriptRoot 'nyang-360-equirectangular.filter'
$fontPath = 'C\:/Windows/Fonts/malgun.ttf'

if ($sourcePath -eq $finalPath) {
    throw '원본과 메타데이터 주입본의 경로는 반드시 달라야 합니다.'
}

$filter = @"
[0:v]drawgrid=width=240:height=120:thickness=2:color=0x1A5A7A@0.35,
drawbox=x=0:y=638:w=iw:h=4:color=0x73D8FF@0.85:t=fill,
drawbox=x=957:y=0:w=6:h=ih:color=0x73D8FF@0.4:t=fill,
drawtext=fontfile='$fontPath':text='FRONT / YAW 0':x=850:y=650:fontsize=32:fontcolor=0xD9F7FF:box=1:boxcolor=0x00131D@0.75:boxborderw=12,
drawbox=x=260:y=548:w=120:h=120:color=0x00C8FF@0.9:t=fill:enable='lt(t,3)',
drawtext=fontfile='$fontPath':text='LEFT TARGET':x=215:y=690:fontsize=32:fontcolor=white:box=1:boxcolor=0x00131D@0.75:boxborderw=8:enable='lt(t,3)',
drawbox=x=1540:y=548:w=120:h=120:color=0xFF4FC3@0.9:t=fill:enable='lt(t,3)',
drawtext=fontfile='$fontPath':text='RIGHT TARGET':x=1485:y=690:fontsize=32:fontcolor=white:box=1:boxcolor=0x00131D@0.75:boxborderw=8:enable='lt(t,3)',
drawbox=x=260:y=528:w=120:h=160:color=0xFF7300@0.9:t=fill:enable='between(t,3,5.95)',
drawbox=x=1540:y=528:w=120:h=160:color=0xFF7300@0.9:t=fill:enable='between(t,3,5.95)',
drawtext=fontfile='$fontPath':text='AUTO FIRE 01  HIT':x=140:y=735:fontsize=30:fontcolor=0xFFF2A8:box=1:boxcolor=0x571600@0.85:boxborderw=8:enable='between(t,3,5.95)',
drawtext=fontfile='$fontPath':text='AUTO FIRE 01  HIT':x=1370:y=735:fontsize=30:fontcolor=0xFFF2A8:box=1:boxcolor=0x571600@0.85:boxborderw=8:enable='between(t,3,5.95)',
drawbox=x=900:y=120:w=120:h=120:color=0xB28CFF@0.9:t=fill:enable='between(t,3,6)',
drawtext=fontfile='$fontPath':text='UP TARGET':x=850:y=255:fontsize=32:fontcolor=white:box=1:boxcolor=0x00131D@0.75:boxborderw=8:enable='between(t,3,6)',
drawbox=x=900:y=720:w=120:h=120:color=0x8CFFB2@0.9:t=fill:enable='between(t,3,6)',
drawtext=fontfile='$fontPath':text='DOWN TARGET':x=830:y=670:fontsize=32:fontcolor=white:box=1:boxcolor=0x00131D@0.75:boxborderw=8:enable='between(t,3,6)',
drawbox=x=880:y=100:w=160:h=160:color=0xFF7300@0.9:t=fill:enable='between(t,6,8.95)',
drawbox=x=880:y=700:w=160:h=160:color=0xFF7300@0.9:t=fill:enable='between(t,6,8.95)',
drawtext=fontfile='$fontPath':text='AUTO FIRE 02  HIT':x=790:y=275:fontsize=30:fontcolor=0xFFF2A8:box=1:boxcolor=0x571600@0.85:boxborderw=8:enable='between(t,6,8.95)',
drawtext=fontfile='$fontPath':text='AUTO FIRE 02  HIT':x=790:y=665:fontsize=30:fontcolor=0xFFF2A8:box=1:boxcolor=0x571600@0.85:boxborderw=8:enable='between(t,6,8.95)',
drawbox=x=365:y=528:w=150:h=150:color=0xFFD85A@0.95:t=fill:enable='between(t,9,12)',
drawtext=fontfile='$fontPath':text='CAT TARGET':x=330:y=695:fontsize=32:fontcolor=white:box=1:boxcolor=0x00131D@0.75:boxborderw=8:enable='between(t,9,12)',
drawbox=x=1405:y=528:w=150:h=150:color=0xA8FF79@0.95:t=fill:enable='between(t,9,12)',
drawtext=fontfile='$fontPath':text='JELLY TARGET':x=1340:y=695:fontsize=32:fontcolor=white:box=1:boxcolor=0x00131D@0.75:boxborderw=8:enable='between(t,9,12)',
drawbox=x=345:y=508:w=190:h=190:color=0xFF7300@0.9:t=fill:enable='between(t,9,11.95)',
drawbox=x=1385:y=508:w=190:h=190:color=0xFF7300@0.9:t=fill:enable='between(t,9,11.95)',
drawtext=fontfile='$fontPath':text='AUTO FIRE 03  HIT':x=245:y=745:fontsize=30:fontcolor=0xFFF2A8:box=1:boxcolor=0x571600@0.85:boxborderw=8:enable='between(t,9,11.95)',
drawtext=fontfile='$fontPath':text='AUTO FIRE 03  HIT':x=1270:y=745:fontsize=30:fontcolor=0xFFF2A8:box=1:boxcolor=0x571600@0.85:boxborderw=8:enable='between(t,9,11.95)',
drawbox=x=40:y=470:w=220:h=220:color=0xFF365E@0.95:t=fill:enable='between(t,12,15)',
drawtext=fontfile='$fontPath':text='BOSS / REAR 180':x=20:y=715:fontsize=32:fontcolor=white:box=1:boxcolor=0x00131D@0.75:boxborderw=8:enable='between(t,12,15)',
drawbox=x=0:y=430:w=300:h=300:color=0xFF7300@0.95:t=fill:enable='gte(t,12)',
drawtext=fontfile='$fontPath':text='AUTO FIRE 04  BOSS HIT':x=10:y=750:fontsize=30:fontcolor=0xFFF2A8:box=1:boxcolor=0x571600@0.85:boxborderw=8:enable='gte(t,12)',
drawtext=fontfile='$fontPath':text='360 TEST COMPLETE':x=720:y=405:fontsize=54:fontcolor=0xFFF2A8:box=1:boxcolor=0x073045@0.86:boxborderw=18:enable='gte(t,12)',
drawtext=fontfile='$fontPath':text='0-3 FRONT  |  3 LEFT+RIGHT  |  6 UP+DOWN  |  9 CAT/JELLY  |  12 BOSS':x=250:y=56:fontsize=28:fontcolor=0xD9F7FF:box=1:boxcolor=0x00131D@0.75:boxborderw=8,
drawtext=fontfile='$fontPath':text='WASD OR MOUSE DRAG - MOVE VIEW  /  AUTO FIRE AT 3, 6, 9, 12 SEC':x=300:y=890:fontsize=28:fontcolor=0xD9F7FF:box=1:boxcolor=0x00131D@0.75:boxborderw=8[outv]
"@

[System.IO.File]::WriteAllText($filterPath, $filter, [System.Text.UTF8Encoding]::new($false))

Write-Host "1/2 equirectangular 원본 렌더링: $sourcePath"
& $ffmpeg.Source -y -f lavfi -i 'color=c=0x061923:s=1920x960:r=30:d=15' -f lavfi -i 'sine=frequency=440:sample_rate=48000:duration=15' -filter_complex_script $filterPath -map '[outv]' -map '1:a:0' -c:v libx264 -profile:v high -level:v 4.2 -pix_fmt yuv420p -preset medium -crf 20 -g 60 -c:a aac -b:a 128k -movflags +faststart -shortest $sourcePath
if ($LASTEXITCODE -ne 0) { throw "FFmpeg 렌더링에 실패했습니다. exit code: $LASTEXITCODE" }

Write-Host "2/2 Spatial Media Injector로 360° 메타데이터 주입: $finalPath"
& (Join-Path $projectRoot 'Run-360-Automation.ps1') -InputVideo $sourcePath -OutputVideo $finalPath
if ($LASTEXITCODE -ne 0) { throw "360° 메타데이터 주입에 실패했습니다. exit code: $LASTEXITCODE" }

Write-Host "완료: $finalPath"
