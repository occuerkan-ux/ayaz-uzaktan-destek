# Derlenmis programi Microsoft Store paketine (MSIX) cevirir ve derleme makinesinde kurup acarak dener.
param([string]$Kaynak = './cikti', [string]$Surum = '1.0.1.0')
$ErrorActionPreference = 'Stop'
$ad = 'AyazBilisim'
$yayinci = 'CN=1EB8BEA9-E083-45B3-BA13-16718310640A'
$paket = 'AyazBiliim.AyazBiliimUzaktanDestek'
$bin = Get-ChildItem 'C:\Program Files (x86)\Windows Kits\10\bin\10.*\x64\makeappx.exe' | Sort-Object FullName | Select-Object -Last 1 | ForEach-Object DirectoryName
if (-not (Test-Path "$Kaynak/$ad.exe")) { throw 'program yok' }
New-Item -ItemType Directory -Force "$Kaynak/Assets", ./teslim, ./deneme | Out-Null
pip install pillow | Out-Null
python ayaz/ayaz_store_gorsel.py "$Kaynak/Assets"
if ($LASTEXITCODE -ne 0) { throw 'gorseller' }
$bilisim = "Ayaz Bili$([char]0x15F)im"
@"
<?xml version="1.0" encoding="utf-8"?>
<Package xmlns="http://schemas.microsoft.com/appx/manifest/foundation/windows10" xmlns:uap="http://schemas.microsoft.com/appx/manifest/uap/windows10" xmlns:rescap="http://schemas.microsoft.com/appx/manifest/foundation/windows10/restrictedcapabilities" IgnorableNamespaces="uap rescap">
  <Identity Name="$paket" Publisher="$yayinci" Version="$Surum" ProcessorArchitecture="x64" />
  <Properties>
    <DisplayName>$bilisim Uzaktan Destek</DisplayName>
    <PublisherDisplayName>$bilisim</PublisherDisplayName>
    <Logo>Assets\StoreLogo.png</Logo>
  </Properties>
  <Dependencies>
    <TargetDeviceFamily Name="Windows.Desktop" MinVersion="10.0.17763.0" MaxVersionTested="10.0.26100.0" />
VCLIBS
  </Dependencies>
  <Resources>
    <Resource Language="tr-TR" />
  </Resources>
  <Applications>
    <Application Id="$ad" Executable="$ad.exe" EntryPoint="Windows.FullTrustApplication">
      <uap:VisualElements DisplayName="$bilisim" Description="$bilisim uzaktan destek" BackgroundColor="#164A3C" Square150x150Logo="Assets\Square150x150Logo.png" Square44x44Logo="Assets\Square44x44Logo.png">
        <uap:DefaultTile Wide310x150Logo="Assets\Wide310x150Logo.png" />
      </uap:VisualElements>
    </Application>
  </Applications>
  <Capabilities>
    <Capability Name="internetClient" />
    <rescap:Capability Name="runFullTrust" />
  </Capabilities>
</Package>
"@.Replace("VCLIBS`r`n", '').Replace("VCLIBS`n", '') | Out-File "$Kaynak/AppxManifest.xml" -Encoding utf8
& "$bin\makeappx.exe" pack /o /d $Kaynak /p ./teslim/Ayaz-Bilisim-Store.msix
if ($LASTEXITCODE -ne 0) { throw 'paketlenemedi' }

# Deneme: gecici sertifikayla imzali kopya kurulur ve acilir. Store'a giden dosya imzasizdir, imzayi Microsoft atar.
$s = New-SelfSignedCertificate -Type Custom -Subject $yayinci -KeyUsage DigitalSignature -CertStoreLocation Cert:\CurrentUser\My -TextExtension @('2.5.29.37={text}1.3.6.1.5.5.7.3.3', '2.5.29.19={text}')
Export-Certificate -Cert $s -FilePath ./deneme.cer | Out-Null
Import-Certificate -FilePath ./deneme.cer -CertStoreLocation Cert:\LocalMachine\TrustedPeople | Out-Null
Copy-Item ./teslim/Ayaz-Bilisim-Store.msix ./deneme.msix
& "$bin\signtool.exe" sign /fd SHA256 /sha1 $s.Thumbprint ./deneme.msix
if ($LASTEXITCODE -ne 0) { throw 'deneme imzasi' }
Import-Module Appx -UseWindowsPowerShell -ErrorAction SilentlyContinue
Add-AppxPackage ./deneme.msix
$p = Get-AppxPackage $paket
Start-Process "shell:AppsFolder\$($p.PackageFamilyName)!$ad"
Start-Sleep 40
Get-Process $ad -ErrorAction SilentlyContinue | Format-Table Id, ProcessName, MainWindowTitle, Path | Out-String | Tee-Object ./deneme/surec.txt
try {
  Add-Type -AssemblyName System.Windows.Forms, System.Drawing
  $e = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
  $r = New-Object System.Drawing.Bitmap $e.Width, $e.Height
  [System.Drawing.Graphics]::FromImage($r).CopyFromScreen($e.Location, [System.Drawing.Point]::Empty, $e.Size)
  $r.Save("$PWD/deneme/ekran.png")
} catch { Write-Host "ekran alinamadi: $_" }
Get-ChildItem "$env:APPDATA/$ad/log", "$env:LOCALAPPDATA/Packages/$($p.PackageFamilyName)/LocalCache/Roaming/$ad/log" -Recurse -Filter *.log -ErrorAction SilentlyContinue | ForEach-Object { Copy-Item $_.FullName "./deneme/$($_.Name)" -Force }
if (-not (Get-Process $ad -ErrorAction SilentlyContinue)) { throw 'program acilmadi' }
# Zaten acik: pencereyi kapatinca arkada islem kalmamali
./ayaz/ayaz_kapanma.ps1 -Ad $ad
Get-FileHash ./teslim/*.msix | Format-List
