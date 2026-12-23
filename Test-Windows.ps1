param([switch]$WaitForBuild)
$ErrorActionPreference='Stop'
$log=Join-Path $PSScriptRoot 'BuildLogs'
$end=(Get-Date).AddHours(24)
if($WaitForBuild){
 do{
  $last=Get-Content "$log\status.txt" -Tail 1
  if($last -match 'Build error'){throw $last}
  if($last -match 'BuildCookRun finished'){break}
  if((Get-Date) -gt $end){throw 'No completed build was found in time.'}
  Start-Sleep -Seconds 60
 }while($true)
}
$game=Join-Path $PSScriptRoot 'WindowsBuild032\SunkenUE.exe'
if(!(Test-Path -LiteralPath $game)){$game=Join-Path $PSScriptRoot 'WindowsBuild032\Windows\SunkenUE.exe'}
if(!(Test-Path -LiteralPath $game)){throw "Missing $game"}
$folder=Split-Path $game
$testDir=Join-Path $log 'TestProfile32'
New-Item -Path $testDir -ItemType Directory -Force | Out-Null
$started=(Get-Date).AddSeconds(-2)
$process=Start-Process -FilePath $game -WorkingDirectory $folder -ArgumentList ('-SpireCheck -unattended -nosplash -windowed -ResX=2560 -ResY=1600 -RenderOffscreen -UserDir="'+$testDir+'"') -WindowStyle Hidden -PassThru
$limit=(Get-Date).AddMinutes(12)
$search=@("$testDir\Saved\SpireCheck")
do{
 Start-Sleep -Seconds 5
 foreach($path in $search){
  $report=Get-Item -LiteralPath "$path\result.txt" -ErrorAction SilentlyContinue
  if(!$report -or $report.LastWriteTime -lt $started){continue}
  $result=Get-Content -LiteralPath $report.FullName -Raw
  $result|Set-Content "$log\game-test.txt" -Encoding utf8
  Write-Output $result
  $frames=@(Get-ChildItem -LiteralPath $path -Filter '*.png' |Where-Object LastWriteTime -ge $started)
  $frames|Copy-Item -Destination $log
  if(!$result.StartsWith('PASS')){throw 'The automated game run failed.'}
  if($frames.Count -lt 149){throw 'Incomplete screenshot set.'}
  foreach($number in 1..149){
   $prefix='{0:D2}-' -f $number
   if(!($frames | Where-Object {$_.Name.StartsWith($prefix)})){throw "Missing capture $prefix"}
  }
  foreach($frame in $frames){
   $stream=[System.IO.File]::OpenRead($frame.FullName)
   try {
    $header=New-Object byte[] 24
    if($stream.Read($header,0,24) -ne 24){throw 'Unable to read PNG header'}
    $width=[System.Net.IPAddress]::NetworkToHostOrder([BitConverter]::ToInt32($header,16))
    $height=[System.Net.IPAddress]::NetworkToHostOrder([BitConverter]::ToInt32($header,20))
    if($width -ne 2560 -or $height -ne 1600){throw "Unexpected size ${width}x${height} in $($frame.Name)"}
   }finally{$stream.Dispose()}
  }
  Write-Output "Verified $($frames.Count) captures at 2560x1600."
  return
 }
 if($process.HasExited -and ((Get-Date)-$started).TotalMinutes -gt 2){break}
}while((Get-Date) -lt $limit)
throw 'No new game report. Check packaged game and rendering logs.'

