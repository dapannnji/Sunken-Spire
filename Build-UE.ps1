param([string]$EngineRoot="", [switch]$CheckOnly)
$ErrorActionPreference='Stop'
$project=Join-Path $PSScriptRoot 'SunkenUE.uproject'
$localSdk=Join-Path (Split-Path $PSScriptRoot) 'UE5-Setup\AutoSDK'
if(Test-Path "$localSdk\HostWin64\Win64\Windows Kits\NETFXSDK\4.6.2\Include\um\mscoree.h"){$env:UE_SDKS_ROOT=$localSdk}
$install=Get-ItemProperty 'HKLM:\SOFTWARE\EpicGames\Unreal Engine\5.7' -ErrorAction SilentlyContinue
$roots=@($EngineRoot,$install.InstalledDirectory,'D:\Epic Games\UE_5.7','D:\UE_5.7','D:\Program Files\Epic Games\UE_5.7','C:\Program Files\Epic Games\UE_5.7')
$manifest=Join-Path $env:ProgramData 'Epic\UnrealEngineLauncher\LauncherInstalled.dat'
if(Test-Path $manifest){
 $roots+=@((Get-Content $manifest -Raw|ConvertFrom-Json).InstallationList|Where-Object AppName -eq 'UE_5.7'|Select-Object -ExpandProperty InstallLocation)
}
$base=$roots|Where-Object {$_ -and (Test-Path -LiteralPath (Join-Path $_ 'Engine\Binaries\Win64\UnrealEditor-Cmd.exe'))}|Select-Object -First 1
$vswhere=Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio\Installer\vswhere.exe'
$vs=''
if(Test-Path $vswhere){$vs=& $vswhere -latest -products '*' -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath}
$kit=(Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows Kits\Installed Roots' -ErrorAction SilentlyContinue).KitsRoot10
$sdk=if($kit){Get-ChildItem (Join-Path $kit 'Include') -Directory -ErrorAction SilentlyContinue|Where-Object {([version]$_.Name -ge [version]'10.0.22621.0') -and (Test-Path (Join-Path $_.FullName 'um\Windows.h'))}|Select-Object -First 1}
Write-Host "UE 5.7 = $base"
Write-Host "Visual C++ = $vs"
Write-Host "Windows SDK = $sdk"
$assets=Get-ChildItem "$PSScriptRoot\Content\Spire" -Filter *.spm
if($assets.Count -ne 154 -or ($assets|Where-Object {$_.Length -eq 0 -or $_.Length%108})){throw 'Mesh streams incomplete.'}
$shading=Get-ChildItem "$PSScriptRoot\Content\Spire" -Filter *.ao
if($shading.Count -ne 38){throw 'Expected 38 ambient visibility files.'}
foreach($ao in $shading){
 $mesh=Get-Item ([IO.Path]::ChangeExtension($ao.FullName,'spm'))
 if($mesh.Length -ne $ao.Length*36){throw "Stale ambient visibility for $mesh"}
}
foreach($n in 'Warden','Mask','Crown','Arm0','Arm1','Gauntlet','Palm','Digits','Claws','Fan','Willbreaker'){
 $mesh=Get-Item "$PSScriptRoot\Content\Spire\$n.spm"
 $uv=Get-Item ([IO.Path]::ChangeExtension($mesh.FullName,'buv'))
 if($uv.Length -ne $mesh.Length*2/9){throw "Stale boss UV for $n"}
}
Write-Host '154 mesh streams ready.'
if(!$base -or !$vs -or !$sdk){throw 'Missing build prerequisites. See README.md.'}
if($CheckOnly){return}
$editor=Join-Path $base 'Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
$build=Join-Path $base 'Engine\Build\BatchFiles\Build.bat'
$uat=Join-Path $base 'Engine\Build\BatchFiles\RunUAT.bat'
$output=Join-Path $PSScriptRoot 'WindowsBuild032'

$env:UE_LOCAL_DDC=Join-Path $PSScriptRoot 'LocalDDC'
[Environment]::SetEnvironmentVariable('UE-LocalDataCachePath',$env:UE_LOCAL_DDC,'Process')
& $build SunkenUEEditor Win64 Development "-Project=$project" -WaitMutex -MaxParallelActions=1 -NoUBA -NoPCH
if($LASTEXITCODE -ne 0){throw 'Editor compilation failed'}
$script=Join-Path $PSScriptRoot 'Tools\Bake.py'
& $editor $project '-run=pythonscript' "-script=$script" -unattended -nop4 -nosplash -NullRHI -ddc=InstalledNoZenLocalFallback -stdout -FullStdOutLogOutput
if($LASTEXITCODE -ne 0 -or !(Test-Path "$PSScriptRoot\Content\Art\M_Astral.uasset") -or !(Test-Path "$PSScriptRoot\Content\Art\M_Motes.uasset") -or !(Test-Path "$PSScriptRoot\Content\Art\M_TidalStone.uasset") -or !(Test-Path "$PSScriptRoot\Content\Art\M_Tide.uasset") -or !(Test-Path "$PSScriptRoot\Content\Art\M_Umbra.uasset") -or !(Test-Path "$PSScriptRoot\Content\Art\M_Regalia.uasset") -or !(Test-Path "$PSScriptRoot\Content\Art\M_Abbey.uasset") -or !(Test-Path "$PSScriptRoot\Content\Art\M_Veil.uasset") -or !(Test-Path "$PSScriptRoot\Content\Art\M_Boss.uasset") -or !(Test-Path "$PSScriptRoot\Content\Art\M_Sounder.uasset") -or !(Test-Path "$PSScriptRoot\Content\Art\M_Cascade.uasset") -or !(Test-Path "$PSScriptRoot\Content\Art\M_Omen.uasset")){throw 'Material generation failed'}
$failedShader=$false
& $uat BuildCookRun "-project=$project" -nop4 -platform=Win64 -clientconfig=Shipping "-ubtargs=-MaxParallelActions=1 -NoUBA -NoPCH" -build -cook -ddc=InstalledNoZenLocalFallback -nozenstore "-AdditionalCookerOptions=-NoZenStore -ddc=InstalledNoZenLocalFallback" -stage -pak -prereqs -nodebuginfo -archive "-archivedirectory=$output" -unattended -utf8output | ForEach-Object {
 if($_ -match 'Failed to compile Material /Game/Art/'){ $failedShader=$true }
 $_
}
if($failedShader){throw 'A game material failed to compile. See shader diagnostics above.'}
if($LASTEXITCODE -ne 0){throw 'BuildCookRun failed'}
Get-ChildItem -Recurse $output -Filter SunkenUE.exe|Select-Object -ExpandProperty FullName
