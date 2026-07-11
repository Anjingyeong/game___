[CmdletBinding()]
param(
    [Parameter(Mandatory = $true, Position = 0)]
    [ValidateNotNullOrEmpty()]
    [string]$InputVideo,

    [Parameter(Position = 1)]
    [string]$OutputVideo,

    [switch]$SkipAspectRatioCheck
)

$scriptPath = Join-Path $PSScriptRoot 'scripts\prepare-youtube-360.ps1'
& $scriptPath @PSBoundParameters
exit $LASTEXITCODE
