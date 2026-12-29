# Ouvre (ou rafraîchit) le schéma et la carte dans KiCad. Ne ferme que les fenêtres ouvertes par ce script, et jamais si elles ont des modifications non enregistrées.
param([string[]]$Quoi = @('sch','pcb'), [switch]$Ferme)
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$k = (Resolve-Path "$PSScriptRoot\..\kicad").Path; $bin = 'C:\Program Files\KiCad\10.0\bin'
foreach ($q in $Quoi) {
  $exe = @{sch='eeschema';pcb='pcbnew'}[$q]; $f = "$k\carte_analogique.kicad_$q"; $pidf = "$PSScriptRoot\.$q.pid"
  if (-not (Test-Path $f)) { "$q : pas encore de fichier"; continue }
  if (Test-Path $pidf) {
    $p = Get-Process -Id ([int](Get-Content $pidf)) -ErrorAction SilentlyContinue
    if ($p -and $p.ProcessName -eq $exe) {
      if ($p.MainWindowTitle.StartsWith('*')) { "$q : modifications non enregistrées dans KiCad, je n'y touche pas"; if ($Ferme) { exit 1 }; continue }
      [void]$p.CloseMainWindow(); if (-not $p.WaitForExit(8000)) { "$q : KiCad attend une réponse, je le laisse ouvert"; if ($Ferme) { exit 1 }; continue }
    }
  }
  if ($Ferme) { "$q : fermé"; continue }
  $autre = Get-Process $exe -ErrorAction SilentlyContinue | Where-Object MainWindowTitle -match 'carte_analogique'   # fenêtre ouverte par quelqu'un d'autre : le fichier est verrouillé
  if ($autre) { "$q : déjà ouvert dans une autre fenêtre ($($autre[0].Id)), à recharger à la main"; continue }
  $p = Start-Process "$bin\$exe.exe" "`"$f`"" -PassThru; $p.Id | Out-File $pidf -Encoding ascii
  $i = 0; while ($i -lt 40 -and $p.MainWindowTitle -notmatch 'carte_analogique') { Start-Sleep -Milliseconds 500; $p.Refresh(); $i++ }
  "$q : $($p.MainWindowTitle)"
}