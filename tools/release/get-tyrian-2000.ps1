# Downloads the freeware game Tyrian3D plays on (Tyrian 2000) and the fan level Camanis 2 from the archive of the old
# Tyrian fan site, and puts them beside the game (data, custom\camanis2). Each file is checked by its SHA-256 before it is
# kept. The same files as tools/fetch_data.sh takes in the source.
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
Add-Type -AssemblyName System.IO.Compression.FileSystem
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$from = 'https://jkdf2.net/JKBot/JKArchive/JKDF2/JKDF2/Websites/Tyrian'
$game = Split-Path -Parent $PSScriptRoot
$temp = Join-Path ([IO.Path]::GetTempPath()) ("tyrian3d-" + [Guid]::NewGuid().ToString('N'))

function Get-Zip($name) {
	$zip = Join-Path $temp $name
	Write-Host "Downloading $from/$name"
	Invoke-WebRequest -UseBasicParsing -Uri "$from/$name" -OutFile $zip
	$folder = Join-Path $temp ([IO.Path]::GetFileNameWithoutExtension($name))
	[IO.Compression.ZipFile]::ExtractToDirectory($zip, $folder)
	$folder
}

function Copy-Checked($folder, $list, $to) {
	New-Item -ItemType Directory -Force $to | Out-Null
	$all = Get-ChildItem -LiteralPath $folder -Recurse -File
	foreach ($line in $list) {
		$sum, $name = $line -split '  ', 2
		$found = $all | Where-Object { $_.Name -eq $name } |
			Where-Object { (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash -eq $sum } | Select-Object -First 1
		if (-not $found) { throw "The download has no good copy of $name." }
		Copy-Item -LiteralPath $found.FullName -Destination (Join-Path $to $name)
	}
}

New-Item -ItemType Directory $temp | Out-Null
try {
	$sums = Get-Content (Join-Path $PSScriptRoot 'tyrian2000.sha256') | Where-Object { $_ }
	Copy-Checked (Get-Zip 'TyrianFull.zip') $sums (Join-Path $game 'data')
	Write-Host "Tyrian 2000: $($sums.Count) files in $(Join-Path $game 'data')"

	$camanis = Join-Path $game 'custom\camanis2'
	Copy-Checked (Get-Zip 'KFH.zip') @(
		'df76c1323c541da30c5c0a3acb50279dd7ca09a59b43734d75289af0e240fe31  levels4.dat',
		'54fda4d0ebdb97d94140aef4d83adfc9f7ff6429f90491ab61283b83d518cb14  tyrian4.lvl') $camanis
	Set-Content -LiteralPath (Join-Path $camanis 'name.txt') 'Camanis 2'
	Write-Host "Camanis 2: in $camanis"
	Write-Host 'Done. Start tyrian3d.exe.'
} catch {
	Write-Host "It didn't work: $($_.Exception.Message)" -ForegroundColor Red
	Write-Host "You can also download $from/TyrianFull.zip yourself and unpack its files into $(Join-Path $game 'data')."
	exit 1
} finally {
	Remove-Item -LiteralPath $temp -Recurse -Force -ErrorAction SilentlyContinue
}
