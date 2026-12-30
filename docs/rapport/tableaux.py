"""Génère les tableaux des annexes (brochage et liste des pièces) à partir des fichiers du dépôt.

Lancer depuis docs/rapport : python tableaux.py
Écrit annexe_brochage.tex et annexe_pieces.tex, inclus par annexes.tex.
"""
import csv
import os

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.abspath(os.path.join(ICI, "..", ".."))


def echappe(t):
    """Échappe les caractères spéciaux de LaTeX."""
    remplace = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_",
                "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
    return "".join(remplace.get(c, c) for c in t)


def coupe(t):
    """Échappe puis autorise la coupure de ligne après les séparateurs longs."""
    t = echappe(t)
    t = t.replace("\\_", "\\_\\allowbreak{}")
    return t.replace(":", ":\\allowbreak{}").replace(";", ";\\allowbreak{}")


def lire(chemin):
    with open(chemin, encoding="utf-8") as f:
        return list(csv.reader(f))


def brochage():
    lignes = lire(os.path.join(RACINE, "broches.csv"))[1:]
    sortie = [
        r"\begin{longtable}{>{\ttfamily\small}p{1.5cm}>{\raggedright\arraybackslash}p{5.0cm}>{\ttfamily\small\raggedright\arraybackslash}p{4.5cm}>{\raggedright\arraybackslash}p{3.0cm}}",
        r"\caption{Brochage du STM32G474 et affectation des broches}\label{tab:brochage} \\",
        r"\toprule",
        r"Broche & Fonction & Signal du microcontrôleur & Bloc \\",
        r"\midrule",
        r"\endfirsthead",
        r"\toprule",
        r"Broche & Fonction & Signal du microcontrôleur & Bloc \\",
        r"\midrule",
        r"\endhead",
        r"\midrule \multicolumn{4}{r}{\emph{Suite page suivante}} \\",
        r"\endfoot",
        r"\bottomrule",
        r"\endlastfoot",
    ]
    for broche, fonction, signal, bloc in lignes:
        sortie.append(f"{echappe(broche)} & {coupe(fonction)} & {coupe(signal) or '---'} & {echappe(bloc)} \\\\")
    sortie.append(r"\end{longtable}")
    return "\n".join(sortie) + "\n"


def pieces():
    lignes = lire(os.path.join(RACINE, "fabrication", "carte_analogique-bom.csv"))[1:]
    sortie = [
        r"\begin{longtable}{>{\raggedright\arraybackslash}p{1.3cm}>{\raggedright\arraybackslash}p{2.2cm}>{\raggedright\arraybackslash}p{4.6cm}>{\raggedright\arraybackslash}p{2.0cm}>{\raggedright\arraybackslash}p{3.9cm}}",
        r"\caption{Liste des pièces montées par JLCPCB (fichier \texttt{carte\_analogique-bom.csv})}\label{tab:pieces} \\",
        r"\toprule",
        r"Quantité & Valeur & Repères & Référence LCSC & Empreinte \\",
        r"\midrule",
        r"\endfirsthead",
        r"\toprule",
        r"Quantité & Valeur & Repères & Référence LCSC & Empreinte \\",
        r"\midrule",
        r"\endhead",
        r"\midrule \multicolumn{5}{r}{\emph{Suite page suivante}} \\",
        r"\endfoot",
        r"\bottomrule",
        r"\endlastfoot",
    ]
    total = 0
    for valeur, repères, empreinte, lcsc, quantite in lignes:
        total += int(quantite)
        rep = ", ".join(x.strip() for x in repères.split(","))
        sortie.append(
            f"{quantite} & {echappe(valeur)} & \\small {echappe(rep)} & {echappe(lcsc)} & \\scriptsize {coupe(empreinte)} \\\\")
    sortie.append(r"\midrule")
    sortie.append(rf"\multicolumn{{5}}{{l}}{{Total : {len(lignes)} références, {total} pièces montées}} \\")
    sortie.append(r"\end{longtable}")
    return "\n".join(sortie) + "\n", len(lignes), total


if __name__ == "__main__":
    with open(os.path.join(ICI, "annexe_brochage.tex"), "w", encoding="utf-8") as f:
        f.write("% Généré par tableaux.py à partir de broches.csv\n" + brochage())
    tex, n, t = pieces()
    with open(os.path.join(ICI, "annexe_pieces.tex"), "w", encoding="utf-8") as f:
        f.write("% Généré par tableaux.py à partir de fabrication/carte_analogique-bom.csv\n" + tex)
    print(f"brochage : {len(lire(os.path.join(RACINE, 'broches.csv')))-1} lignes ; pièces : {n} références, {t} pièces")
