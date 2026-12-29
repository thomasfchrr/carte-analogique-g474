"""Modèle 3D du module écran SSD1306 0,96 pouce (27,3 x 27,3 mm), posé sur le connecteur femelle J701. Cotes usuelles, à vérifier au pied à coulisse."""
import os
def boite(c, x0, y0, z0, x1, y1, z1):   # mm, repère de l'empreinte : broche 1 à l'origine, module vers -x
    p = [(x/2.54, y/2.54, z/2.54) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    return ("Shape { appearance Appearance { material Material { diffuseColor %s specularColor .3 .3 .3 shininess .4 } } geometry IndexedFaceSet { solid FALSE creaseAngle 0.5 coord Coordinate { point [ %s ] } "
            "coordIndex [ 3 2 1 0 -1, 4 5 6 7 -1, 0 1 5 4 -1, 1 2 6 5 -1, 2 3 7 6 -1, 3 0 4 7 -1 ] } }\n") % (c, ", ".join("%.4f %.4f %.4f" % q for q in p))
Y = -3.81; X = 1.9   # milieu des 4 broches ; bord haut du module
s = "#VRML V2.0 utf8\n"+boite(".05 .12 .35", X-27.3, Y-13.65, 11, X, Y+13.65, 12.2)          # circuit imprimé bleu
s += boite(".03 .03 .04", X-24.2, Y-13.35, 12.2, X-4.9, Y+13.35, 13.7)                          # dalle
s += boite(".10 .45 .75", X-18.5, Y-10.87, 13.7, X-7.6, Y+10.87, 13.75)                         # zone d'affichage
s += boite(".08 .08 .08", -1.27, Y-5.08, 8.5, 1.27, Y+5.08, 11)                                 # barrette mâle du module
for i in range(4): s += boite(".85 .7 .3", -.32, -2.54*i-.32, 3, .32, -2.54*i+.32, 13)
for x in (X-2, X-25.3):
    for y in (Y-11.65, Y+11.65): s += boite(".8 .8 .8", x-1.1, y-1.1, 12.2, x+1.1, y+1.1, 12.22)  # trous de fixation
open(os.path.dirname(os.path.abspath(__file__))+"/../kicad/carte.3dshapes/SSD1306.wrl", "w").write(s)
