# Dener: (1) eski kurulu servis yeni program acilinca kalkiyor mu, (2) pencere kapaninca arkada islem kaliyor mu.
param([string]$Exe = '', [string]$Ad = 'AyazDestek', [string]$Eski = '', [string]$Ac = '')
$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force ./deneme | Out-Null
function Durum($n) {
  $p = Get-CimInstance Win32_Process | Where-Object { $_.Name -like 'Ayaz*' } | Select-Object ProcessId, Name, CommandLine
  $v = Get-Service $Ad -ErrorAction SilentlyContinue
  "== $n | servis: $($v.Status)`n$($p | Format-Table -AutoSize -Wrap | Out-String -Width 300)" | Tee-Object -Append ./deneme/durum.txt | Out-Host
}
function Resim($n) {
  try {
    Add-Type -AssemblyName System.Windows.Forms, System.Drawing
    $e = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
    $r = New-Object System.Drawing.Bitmap $e.Width, $e.Height
    [System.Drawing.Graphics]::FromImage($r).CopyFromScreen($e.Location, [System.Drawing.Point]::Empty, $e.Size)
    $r.Save("$PWD/deneme/$n.png")
  } catch { Write-Host "ekran alinamadi: $_" }
}
if ($Eski) {
  Invoke-WebRequest $Eski -OutFile ./eski.exe
  Start-Process ./eski.exe -ArgumentList '--silent-install'
  Start-Sleep 90
  Durum 'eski surum kuruldu'
  $kuruldu = [bool](Get-Service $Ad -ErrorAction SilentlyContinue)
  Write-Host "eski servis var mi: $kuruldu"
  # Kullanicinin bilgisayarindaki durum: eski surumde servis durdurulmus, ayari kalmis
  Get-ChildItem "$env:APPDATA/$Ad/config", "C:/Windows/ServiceProfiles/LocalService/AppData/Roaming/$Ad/config" -Filter "${Ad}2.toml" -ErrorAction SilentlyContinue | ForEach-Object {
    Write-Host $_.FullName; Get-Content $_.FullName | Out-Host }
  $c = "$env:APPDATA/$Ad/config/${Ad}2.toml"
  New-Item -ItemType Directory -Force (Split-Path $c) | Out-Null
  $t = if (Test-Path $c) { Get-Content $c -Raw } else { '' }
  $t = if ($t -match '\[options\]') { $t -replace '\[options\]', "[options]`nstop-service = 'Y'" } else { "$t`n[options]`nstop-service = 'Y'`n" }
  [IO.File]::WriteAllText($c, $t)
}
if ($Exe) { Start-Process (Resolve-Path $Exe) }
elseif ($Ac) { Start-Process $Ac }
Start-Sleep 60
Durum 'yeni surum acik'; Resim 'acik'
if ($Eski -and (Get-Service $Ad -ErrorAction SilentlyContinue)) { throw 'eski servis kalkmadi' }
$w = @(Get-Process $Ad -ErrorAction SilentlyContinue | Where-Object MainWindowHandle -ne 0)
if (-not $w) { throw 'pencere yok' }
$w | ForEach-Object { $_.CloseMainWindow() | Out-Null }
Start-Sleep 25
Durum 'pencere kapatildi'; Resim 'kapali'
if (Get-Process $Ad -ErrorAction SilentlyContinue) { throw 'pencere kapandi ama program arkada calisiyor' }
$c = "$env:APPDATA/$Ad/config/${Ad}2.toml"
if ($Eski -and (Test-Path $c) -and ((Get-Content $c -Raw) -match "stop-service = 'Y'")) { throw 'servis durduruldu ayari kaldi' }
Write-Host 'TAMAM: arkada bir sey kalmadi'
