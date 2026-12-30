#!/bin/bash
# Refait toutes les images de la documentation à partir du projet : vues 3D, feuilles du schéma, couches de cuivre (environ 40 s)
cd "$(dirname "$0")/../kicad"; I=../docs/images; K="/c/Program Files/KiCad/10.0/bin/kicad-cli.exe"; B=carte_analogique.kicad_pcb; T=$(mktemp -d); mkdir -p $I/schema $I/couches
rendu() { "$K" pcb render --width 1800 --height 1200 --quality basic --background opaque -o "$I/$1.png" "${@:3}" "$2" >/dev/null 2>&1 || echo "ERREUR : $1"; }
"/c/Program Files/KiCad/10.0/bin/python.exe" -X utf8 - <<'PY' 2>/dev/null
import pcbnew; b = pcbnew.LoadBoard("carte_analogique.kicad_pcb")
for r in ("J701", "MK501"): b.FindFootprintByReference(r).Models().clear()   # sans l'écran ni le micro, pour voir dessous
b.Save("_sans.kicad_pcb")
PY
rendu vue3d $B --zoom 1.35 & rendu vue3d_dos $B --zoom 1.35 --side bottom & rendu vue3d_oblique $B --zoom 1.2 --rotate "-45,0,20" & rendu vue3d_sans_ecran _sans.kicad_pcb --zoom 1.35 & wait
rm -f _sans.kicad_pcb _sans.kicad_prl _sans.kicad_pro
"$K" sch export pdf -o ../docs/schema.pdf carte_analogique.kicad_sch >/dev/null 2>&1; pdftoppm -r 110 -png ../docs/schema.pdf $T/p
n=1; for f in $T/p-*.png; do mv "$f" $I/schema/$(printf %02d $n).png; n=$((n+1)); done
i=1; for c in F.Cu In1.Cu In2.Cu B.Cu; do bash ../outils/vue.sh "$(cygpath -m "$PWD/$I/couches/$i.png")" $c,Edge.Cuts 200 >/dev/null 2>&1; i=$((i+1)); done
rm -rf $T; ls $I $I/schema $I/couches | tr '\n' ' '; echo
