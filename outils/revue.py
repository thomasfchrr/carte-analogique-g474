"""Dossier de revue PDF : schéma, 4 couches, pastilles, sérigraphie, vues 3D, chaleur, prix. Appelé par revue.sh avec le Python de KiCad.
revue.py dossier_de_travail : écrit commun.tex, revue_complete.tex et revue_carte.tex, et la vue éclatée des couches si PIL est là (autre Python, option « eclate »)."""
import sys, os
T = sys.argv[1]; ICI = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); D = ICI+"/../docs"
if sys.argv[2:] == ["eclate"]:   # les quatre couches empilées en perspective, puis chacune mise en avant
    from PIL import Image, ImageDraw, ImageChops
    im = []
    for i in range(1, 5):
        a = Image.open(f"{D}/images/couches/{i}.png").convert("RGB"); a = a.resize((1400, round(1400*a.height/a.width))); g = ImageChops.invert(a.convert("L")).point(lambda v: 255 if v > 12 else 90); a.putalpha(g); im.append(a)
    def pose(fond, a, y, actif):
        w, h = a.size
        if not actif: a = a.copy(); a.putalpha(a.getchannel("A").point(lambda v: v//6))
        # projection isométrique : x -> (0,87 ; 0,30), y -> (-0,62 ; 0,34)
        A, B, C, E = .87, -.62, .30, .34; det = A*E-B*C; ox, oy = 940, y
        q = a.transform(fond.size, Image.AFFINE, (E/det, -B/det, (-E*ox+B*oy)/det, -C/det, A/det, (C*ox-A*oy)/det), Image.BICUBIC)
        d = ImageDraw.Draw(fond, "RGBA"); coin = [(ox, oy), (ox+A*w, oy+C*w), (ox+A*w+B*h, oy+C*w+E*h), (ox+B*h, oy+E*h)]
        d.polygon(coin, fill=(255, 255, 255, 170 if actif else 60)); fond.alpha_composite(q); d.line(coin+coin[:1], fill=(60, 60, 60, 255 if actif else 110), width=3)
    for n in range(5):
        f = Image.new("RGBA", (2220, 2020), "white")
        for k in (3, 2, 1, 0): pose(f, im[k], 40+k*370, n in (0, k+1))
        f.convert("RGB").resize((1110, 1010)).save(f"{T}/eclate{n}.png")
    sys.exit()
import pcbnew
b = pcbnew.LoadBoard(ICI+"/../kicad/carte_analogique.kicad_pcb"); mm = pcbnew.ToMM; E = 2.25   # agrandissement sur la page
def nom(n): return {"BB1_VIN": "VIN", "BB1_VOUT": "VOUT", "BB1_SWA": "SWA", "BB1_SWB": "SWB"}.get(n, n.replace("BB1_", ""))
def etiquettes(couche):   # nom de chaque plan, au point le plus loin de ses bords
    o = []
    for z in b.Zones():
        l = b.GetLayerID(couche)
        if z.IsTeardropArea() or not z.IsOnLayer(l): continue
        p = z.GetFilledPolysList(l)
        for i in range(p.OutlineCount()):
            s = pcbnew.SHAPE_POLY_SET(p.Outline(i)); a = s.Area()/1e12
            if a < (40 if couche != "F.Cu" else 12): continue
            for h in range(p.HoleCount(i)): s.AddHole(p.Hole(i, h))
            q = s.BBox(); m = (0, 0, 0); pas = 1.0 if a > 500 else .4; y = mm(q.GetTop())
            while y < mm(q.GetBottom()):
                x = mm(q.GetLeft())
                while x < mm(q.GetRight()):
                    v = pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))
                    if s.Contains(v):
                        r = s.Outline(0).Distance(v, True)
                        for h in range(s.HoleCount(0)): r = min(r, s.Hole(0, h).Distance(v, True))
                        if r > m[0]: m = (r, x, y)
                    x += pas
                y += pas
            if m[0]: o.append((nom(z.GetNetname().split("/")[-1]), m[1]-96.5, 149-m[2]))
    return "".join(rf"\node[plan] at ({x*E:.1f}mm,{y*E:.1f}mm) {{{n.replace('_', chr(92)+'_')}}};" for n, x, y in o)
def page(titre, fichier, texte, plans=""):   # plusieurs fichiers séparés par une virgule : superposés
    vues = "".join(r"\node[inner sep=0,anchor=south west] at (0,0) {\includegraphics[trim=96.5mm 61mm 96.5mm 71mm,clip,width=%.1fmm]{%s}};" % (104*E, f) for f in fichier.split(","))
    return rf"\page{{{titre}}}{{{texte}}}\begin{{center}}\begin{{tikzpicture}}{vues}{plans}\end{{tikzpicture}}\end{{center}}"+"\n"
def couche(n, titre, fichier, texte, c): return page(titre, fichier, texte, etiquettes(c)+rf"\node[anchor=south west,inner sep=0] at ({104*E+1:.1f}mm,0) {{\includegraphics[width=27mm]{{eclate{n}.png}}}};")
tete = r"""\documentclass[a4paper,landscape,10pt]{article}
\usepackage[a4paper,landscape,left=8mm,right=8mm,top=7mm,bottom=7mm]{geometry}\usepackage[T1]{fontenc}\usepackage[utf8]{inputenc}\usepackage[french]{babel}\usepackage{lmodern,graphicx,tikz,pdfpages,booktabs}\usetikzlibrary{babel}\usepackage[hidelinks]{hyperref}
\renewcommand{\familydefault}{\sfdefault}\pagestyle{empty}\setlength{\parindent}{0pt}
\tikzset{plan/.style={fill=white,fill opacity=.82,text opacity=1,inner sep=1.2pt,font=\bfseries\scriptsize}}
\newcommand{\page}[2]{\clearpage\phantomsection\addcontentsline{toc}{section}{#1}{\Large\bfseries #1}\hfill{\small\thepage}\par\smallskip{\small #2}\par\smallskip}
\pdfsuppressptexinfo=-1
\begin{document}\shorthandoff{;:!?}
"""
def garde(titre): return r"""{\Huge\bfseries """+titre+r"""}\par\medskip
Carte analogique STM32G474, version 1.2, 30/12/2026. Jamais fabriquée : les chiffres viennent de simulations.\par\medskip
\begin{minipage}[t]{.60\textwidth}\vspace{0pt}\includegraphics[width=\linewidth]{"""+D+r"""/images/vue3d_oblique.png}\end{minipage}\hfill
\begin{minipage}[t]{.37\textwidth}\vspace{0pt}\small\renewcommand{\contentsname}{\normalsize Pages}\tableofcontents\end{minipage}\par\medskip
\small Tout le schéma et toutes les couches sont en vectoriel : zoomer autant que voulu.
"""
schema = r"\includepdf[pages=1,pagecommand={\phantomsection\addcontentsline{toc}{section}{Schéma, 10 feuilles}},fitpaper=false]{"+D+r"/schema.pdf}\includepdf[pages=2-]{"+D+"/schema.pdf}\n"
def photo(titre, f, texte, h=165): return rf"\page{{{titre}}}{{{texte}}}\begin{{center}}\includegraphics[width=\textwidth,height={h}mm,keepaspectratio]{{{f}}}\end{{center}}"+"\n"
v = [t for t in b.GetTracks() if t.GetClass() == "PCB_VIA"]
carte = (photo("Vue 3D du dessus", D+"/images/vue3d.png", "Écran, micro et bobine en place.")
 + photo("Vue 3D sans l'écran ni le micro", D+"/images/vue3d_sans_ecran.png", "On voit le débogueur sous l'écran, et l'étage audio sous le micro.")
 + photo("Vue 3D du dessous", D+"/images/vue3d_dos.png", "Aucune pièce de ce côté.")
 + photo("Les quatre couches de cuivre, vue éclatée", "eclate0.png", "De haut en bas : signaux et courant fort, masse, puissance, signaux lents et masse. La hauteur entre les couches est exagérée.")
 + couche(1, "Cuivre 1, dessus : signaux sensibles et courant fort", "c1.pdf", r"À regarder : rectangles SWA et SWB autour de la bobine, entrée à gauche, sortie à droite, paire USB.", "F.Cu")
 + couche(2, "Cuivre 2, intérieur : masse", "c2.pdf", r"À regarder : plan entier, aucune piste, aucune coupure sous les mesures.", "In1.Cu")
 + couche(3, "Cuivre 3, intérieur : puissance", "c3.pdf", r"À regarder : forme des plans 3,3 V, 5 V, VIN et VOUT. Aucune piste.", "In2.Cu")
 + couche(4, "Cuivre 4, dessous : signaux lents et masse", "c4.pdf", r"Vu à travers la carte, dans le même sens que le dessus. À regarder : rien de bruyant près des mesures AIN1, AIN2 et IL.", "B.Cu")
 + page("Pastilles et emplacement des pièces", "pads.pdf", "Pastilles en violet, corps et référence de chaque pièce. Toutes les références sont lisibles ici, même celles sans place sur la carte.")
 + page("Sérigraphie du dessus", "pads0.pdf,seri.pdf", "Ce qui sera imprimé, avec les pastilles.")
 + page(f"Vias et perçages : {len(v)} vias", "pads0.pdf", "Vias en rouge. Tous percés à 0,3 mm, pour rester au prix de base.", "".join(rf"\fill[red!80!black] ({(mm(t.GetPosition().x)-96.5)*E:.1f}mm,{(149-mm(t.GetPosition().y))*E:.1f}mm) circle (.55mm);" for t in v))
 + photo("Carte de chaleur", D+"/figures/thermique.png", "Simulée, air immobile à 25 °C. Pertes des transistors reprises du calcul 1.1. Limite des puces : 150 °C. Dans un boîtier à 40 °C, ajouter 15 °C."))
prix = r"""\page{Prix et points à relire}{Devis réel JLCPCB du 30/12/2026, hors livraison et taxes. Rien n'est commandé.}\medskip
\begin{minipage}[t]{.44\textwidth}\vspace{0pt}\begin{tabular}{lrr}\toprule 5 circuits & 2 montées & 5 montées\\\midrule Circuits nus & 7,52 \texteuro & 7,52 \texteuro\\Mise en route & 7,74 \texteuro & 7,74 \texteuro\\Pochoir & 1,46 \texteuro & 1,46 \texteuro\\Pièces & 6,81 \texteuro & 15,54 \texteuro\\Pose & 1,65 \texteuro & 3,67 \texteuro\\Four sous azote & 0,81 \texteuro & 0,85 \texteuro\\\midrule\textbf{Total} & \textbf{25,98 \texteuro} & \textbf{36,78 \texteuro}\\\bottomrule\end{tabular}\par\medskip
\textbf{Gain du stock}\par Bobine soudée à la main : 4,15 \texteuro{} pour cinq cartes montées.\par Puces et prises USB : environ 19,50 \$ par carte, au prix du catalogue.\end{minipage}\hfill
\begin{minipage}[t]{.52\textwidth}\vspace{0pt}\textbf{À relire en priorité}\begin{enumerate}\setlength{\itemsep}{2pt}
\item Schéma du convertisseur : grilles, shunt, sens des diodes.
\item Boucles courtes autour de Q301, Q302, Q303 et Q304, avec C345 et C346.
\item Paire de mesure du shunt, de R350 jusqu'au G474.
\item Condensateurs de découplage du G474 et du F103.
\item Place pour souder à la main U101, U201, U1, L301 et les prises USB.
\item Ordre des broches de l'écran et du micro, comparé à tes modules.
\item Textes des bornes, boutons et LED.
\end{enumerate}\medskip\textbf{À mesurer sur la bobine}\par Côté du boîtier (12 mm estimés), hauteur, et saturation : 3 A au moins.\end{minipage}
"""
for f, c in (("revue_complete", garde("Dossier de revue complet")+schema+carte+prix), ("revue_carte", garde("Revue de la carte")+carte+prix)): open(f"{T}/{f}.tex", "w", encoding="utf-8").write(tete+c+"\\end{document}\n")
print("textes écrits")
