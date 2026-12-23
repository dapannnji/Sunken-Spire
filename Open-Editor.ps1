param([string]$EngineRoot='C:\Program Files\Epic Games\UE_5.7')
$ErrorActionPreference='Stop'
$editor=Join-Path $EngineRoot 'Engine\Binaries\Win64\UnrealEditor.exe'
if(!(Test-Path $editor)){throw 'Unreal Editor missing. Specify the engine directory with -EngineRoot.'}
$sdk=Join-Path (Split-Path $PSScriptRoot) 'UE5-Setup\AutoSDK'
if(Test-Path "$sdk\HostWin64\Win64\Windows Kits\NETFXSDK\4.6.2\Include\um\mscoree.h"){$env:UE_SDKS_ROOT=$sdk}
[Environment]::SetEnvironmentVariable('UE-LocalDataCachePath',(Join-Path $PSScriptRoot 'LocalDDC'),'Process')
$project=Join-Path $PSScriptRoot 'SunkenUE.uproject'
& $editor $project -ddc=InstalledNoZenLocalFallback -NoZenStore -NoP4

