"""Écrit docs/composants.md : chaque référence, sa pièce, son prix, son type de frais chez JLCPCB et la raison du choix.
Refuse une pièce sans raison : une référence ajoutée au schéma doit être justifiée ici. Prix et stocks : copie locale du catalogue JLCPCB."""
import collections, json, os, re, sqlite3, sys, time
sys.stdout.reconfigure(encoding="utf-8"); ICI = os.path.dirname(os.path.abspath(__file__)); P = json.load(open(ICI+"/pieces.json", encoding="utf-8"))
BASE = os.path.expandvars("%APPDATA%/konnect/jlcpcb.db"); base = sqlite3.connect(BASE)
# (famille, valeur ou début de valeur, références concernées ou None) : raison
POURQUOI = [
 ("Puces", "STM32G474VET6", None, "Timer HRTIM à pas de 184 ps, 5 ADC, 7 comparateurs et 6 amplis internes : il remplace un contrôleur de buck-boost, un ampli de courant, une référence et un générateur de signaux. Boîtier LQFP100 pour garder 20 broches libres. **En stock.**"),
 ("Puces", "STM32F103CBT6", None, "Sonde de débogage DAPLink avec port série, comme sur une Nucleo. 128 Ko de flash : le firmware officiel tient, ce qui n'est pas le cas dans un C8T6. **En stock.**"),
 ("Puces", "LD39050PU33", None, "5 V vers 3,3 V, 500 mA, 0,4 V de chute au plus, bruit de 30 µV, stable avec des condensateurs céramique. Préféré à l'AMS1117, qui chute de 1,1 V et demande un gros condensateur. **En stock** (récupéré sur des Nucleo, marquage 3905 33)."),
 ("Puces", "W25Q64JVSSIQ", None, "8 Mo en Quad-SPI pour enregistrer du son ou des mesures. Boîtier SOIC large de 5,3 mm. **En stock.**"),
 ("Puces", "MCP6002", None, "Double ampli rail à rail en entrée et en sortie, 1 MHz, sous 3,3 V : il isole les sorties du DAC. Sa sortie supporte 30 mA, d'où les 2 kΩ en série."),
 ("Puces", "SRV05-4", None, "Protège D+, D-, et le 5 V de chaque prise USB contre l'électricité statique. Capacité de quelques pF : sans effet sur l'USB 12 Mbit/s."),
 ("Transistors", "AO3401A", None, "Type P, 30 V, 4 A, moins de 50 mΩ sous 10 V. Un transistor P en haut de chaque bras se commande sans tension plus haute que l'entrée : ni driver, ni alimentation de grille. Même référence partout (bras, fusible, inversion, USB, audio) : une seule bobine à monter."),
 ("Transistors", "AO3400A", None, "Type N, 30 V, 5,7 A, moins de 35 mΩ sous 4,5 V et seuil de 1,45 V au plus : une broche du G474 l'ouvre directement en 3,3 V."),
 ("Transistors", "MMBT3904", None, "Petit transistor rapide : décale la commande 3,3 V du G474 vers la grille des transistors P. Aussi dans le verrou et la précharge du fusible."),
 ("Transistors", "SS8050", None, "1,5 A de crête : charge vite la grille des transistors P. Essai comparatif : un MMBT2222A tient 40 V mais commute trop lentement (conduction croisée de 18 vers 20 V)."),
 ("Transistors", "SS8550", None, "Complément du SS8050 pour ouvrir la grille. Sert aussi à comparer les tensions des deux prises USB et à mémoriser la coupure du fusible."),
 ("Diodes", "SS34", None, "Schottky 40 V, 3 A : conduit pendant les temps morts du bras B, et seule à fort rapport élévateur (5 V vers 20 V)."),
 ("Diodes", "1N4148WS", ("D301", "D302"), "Sécurité : la grille d'un transistor P ne peut pas dépasser sa source. En simulation, la carte marche aussi sans elles."),
 ("Diodes", "BAT54S", None, "Deux diodes en série entre masse et 3,3 V analogique : limite la tension sur les broches de mesure."),
 ("Diodes", "1N4148WS", ("D307",), "Verrou du fusible. Une BAT54 fuit assez à chaud pour ouvrir le transistor, pas une 1N4148."),
 ("Diodes", "BZT52C12", None, "Limite à 12 V la grille du transistor d'inversion Q306, donné pour 12 V."),
 ("Diodes", "BZT52C5V6", None, "Limite la grille du transistor du fusible : son courant de court-circuit reste borné."),
 ("Diodes", "SMAJ20A", None, "Écrête les surtensions aux deux borniers. Ne conduit pas à 20 V (claquage à 22,2 V au moins) et limite plus tôt que la SMAJ22A de la version 0.4."),
 ("Diodes", "rouge", None, "LED indicatrices. Une seule couleur pour une seule référence ; 1 kΩ donne environ 1,3 mA."),
 ("Bobine et ferrites", "22u 5A", None, "**En stock** : récupérée sur une carte de moniteur, marquée « 220 », 12 x 12 mm, à souder à la main. Montée par JLCPCB, une bobine ajouterait 4,15 € pour cinq cartes, dont 2,90 € de frais fixes. 22 µH à 200 kHz donnent 1 A d'ondulation au pire cas. **Saturation inconnue**, 3 A nécessaires : premiers essais avec la limite de courant à 3 A."),
 ("Bobine et ferrites", "600R 500mA", None, "Filtre de sortie du haut-parleur : arrête les fronts du classe D avant les fils. 500 mA pour 210 mA de crête."),
 ("Bobine et ferrites", "600R", None, "Sépare le 3,3 V analogique du 3,3 V numérique, comme le demande le guide ST AN5093. La valeur est notre choix : 600 Ω à 100 MHz, chute négligeable à quelques mA."),
 ("Quartz", "16MHz", None, "Horloge du G474 : 16 / 4 x 85 / 2 = 170 MHz. Boîtier 3225 à 4 pastilles, blindage à la masse."),
 ("Quartz", "8MHz", None, "Horloge du F103, imposée par le firmware DAPLink (8 x 9 = 72 MHz)."),
 ("Condensateurs", "100n", ("C345", "C346"), "Boucle rapide de chaque bras, collés aux transistors : la commutation ne passe plus par le shunt. De 5 V vers 20 V, le rendement passe de 24 à 83 %."),
 ("Résistances", "0", ("R361", "R362"), "Relient les grilles des transistors P à leur étage de commande. Un condensateur de 100 nF à cette place, jusqu'à la version 1.0, laissait la grille dériver : un transistor à seuil bas chauffait jusqu'à s'emballer."),
 ("Condensateurs", "100n", ("C116", "C117"), "Anti-rebond des boutons RST et USER : un appui donne un seul front (44 à 58 sans lui)."),
 ("Condensateurs", "100n", ("C342",), "Fusible électronique : avec R347 et R348, ouvre Q307 à vitesse constante. L'appel de courant au branchement reste à 0,41 A."),
 ("Condensateurs", "100n", None, "Découplage : un par broche d'alimentation, au plus près, comme le demandent les fiches."),
 ("Condensateurs", "10u/50V", None, "Réserve rapide du convertisseur. 50 V pour 20 V utiles, car une céramique perd plus de la moitié de sa valeur près de sa tension maximale."),
 ("Condensateurs", "220u/35V", None, "Réserve lente et amortissement de la régulation (C364 : 30 à 500 mΩ de résistance interne, 47 µF au moins, [simulé](simulations.md#condensateurs-du-stock--secs-trop-petits-ou-oubliés) ; C353 peu critique). Empreinte 8 x 10 mm. **En stock**, à souder à la main."),
 ("Condensateurs", "22u/25V", None, "66 µF en série avec le haut-parleur : bloque la tension continue. Coupe sous 300 Hz."),
 ("Condensateurs", "10u", None, "Réserve : 5 V des prises (11 µF au total, l'USB en admet 10 au branchement)."),
 ("Condensateurs", "4.7u/25V", None, "Ampli audio, et 3,3 V analogique où il amortit la ferrite. 4,7 µF et pas 10 : ST conseille 22 µF au plus derrière le régulateur ([bilan](conception.md#bilan-du-33-v))."),
 ("Condensateurs", "4.7u", None, "Réserve de chaque processeur (valeur de la fiche ST), et retard d'ouverture du fusible."),
 ("Condensateurs", "1u", None, "Entrée et sortie du régulateur (1 µF demandé), VDDA et VREF+ (1,5 µF au plus pour la référence interne), VDDA du F103."),
 ("Condensateurs", "10n", ("C702", "C703"), "Contacts de l'encodeur (valeur de la fiche ALPS)."),
 ("Condensateurs", "100n", ("C704",), "Anti-rebond du poussoir de l'encodeur : 10 nF laissaient 30 à 44 fronts par appui."),
 ("Condensateurs", "10n", ("C305", "C307"), "Grille des transistors P : empêche les fronts de l'autre transistor de les rallumer."),
 ("Condensateurs", "10n", ("C507",), "Filtre du haut-parleur, avec 10 Ω en série pour éviter la résonance."),
 ("Condensateurs", "10n", None, "Fusible électronique : évite une coupure sur une pointe de quelques microsecondes."),
 ("Condensateurs", "2.2n", None, "Grille de Q302 : empêche le découpage de le rallumer. 1 nF : pertes doublées avec un transistor au seuil bas. 4,7 nF : trop lent avec une broche du G474 faible."),
 ("Condensateurs", "220p", None, "Filtre des mesures devant l'ADC : fournit la charge que l'échantillonneur prend d'un coup."),
 ("Condensateurs", "100p", None, "Filtre l'entrée de l'ampli de courant sans le ralentir."),
 ("Condensateurs", "10p", None, "Charge du quartz de 16 MHz : 5 pF en série plus 4 pF de pistes, pour 9 pF demandés."),
 ("Condensateurs", "33p", None, "Charge du quartz de 8 MHz : 16,5 pF en série plus les pistes, pour 20 pF demandés."),
 ("Résistances", "10m 1%", None, "Mesure du courant de bobine : 20 mW à 1,4 A. **En stock** (R010, 1 W)."),
 ("Résistances", "100m 1W", None, "Deux en série : 0,2 Ω, soit environ 0,6 V à 3 A, le seuil d'un SS8550. **En stock** (R100)."),
 ("Résistances", "10k", ("R101", "R102", "R103", "R202", "R203", "R204", "R304", "R503", "R505"), "Rappels : chaque commande a un niveau connu quand le processeur démarre."),
 ("Résistances", "10k", ("R309", "R316"), "Tirent la grille des transistors P vers leur source au repos, une fois Q312 et Q315 bloqués."),
 ("Résistances", "10k", ("R108", "R207"), "Courant des transistors qui comparent les deux prises USB."),
 ("Résistances", "10k", ("R346", "R348"), "Fusible électronique : seuil du verrou, et ouverture lente de Q307."),
 ("Résistances", "10k", ("R605", "R606"), "Protège les entrées de mesure : 20 V branchés par erreur ne donnent que 1,7 mA."),
 ("Résistances", "10k", ("R703", "R704", "R705"), "Rappel des contacts de l'encodeur (valeur de la fiche ALPS)."),
 ("Résistances", "10k", ("R360",), "Vide la sortie en quelques secondes après l'arrêt. Perd 40 mW à 20 V."),
 ("Résistances", "10k", None, "Bas des ponts diviseurs de mesure, et haut de celui qui surveille la prise USB."),
 ("Résistances", "68k", None, "Avec 10 kΩ, divise par 7,8 : 22,6 V d'entrée ou de sortie donnent les 2,9 V de pleine échelle. R349 abaisse le seuil du fusible quand sa sortie s'effondre."),
 ("Résistances", "15k", None, "Avec 10 kΩ, ramène le 5 V de la prise à 3 V pour prévenir le G474 que son câble est branché."),
 ("Résistances", "39k", None, "Ampli de courant : avec 1 kΩ et 20 kΩ, gain de 20 et zéro à 1,49 V. Mesure de -7 A à +7 A."),
 ("Résistances", "20k", ("R355",), "Contre-réaction de l'ampli de courant : 20 k / 1 k donne un gain de 20."),
 ("Résistances", "20k", None, "Avec 47 kΩ, n'autorise l'ouverture du fusible que si la précharge dépasse 2 V."),
 ("Résistances", "1k", ("R601", "R602", "R603", "R604"), "Deux en série par sortie GEN : 20 V branchés par erreur font passer 10 mA au plus, le MCP6002 en admet 30. Deux boîtiers partagent la chaleur."),
 ("Résistances", "1k", ("R351", "R354"), "Entrées de l'ampli de courant."),
 ("Résistances", "1k", None, "Courant des LED (1,3 mA), et base du transistor du fusible."),
 ("Résistances", "5.1k", None, "Une par ligne CC : la norme USB-C les impose pour recevoir le 5 V."),
 ("Résistances", "22", None, "Adapte les lignes USB du F103. Le G474 les a déjà en interne."),
 ("Résistances", "1.5k", ("R211",), "Annonce la sonde au PC sur D+, commandée par une broche comme le veut DAPLink."),
 ("Résistances", "1.5k", None, "Étage de grille : fixe la limite de 6 V."),
 ("Résistances", "2.2k", None, "Étage de grille et verrou du fusible."),
 ("Résistances", "470", None, "Étage de grille : rapide sans trop consommer (1 kΩ coupait deux fois moins vite)."),
 ("Résistances", "47", ("R307", "R314"), "Étage de grille : courant du décaleur, limite la commande à 6 V."),
 ("Résistances", "47", None, "Grilles de l'ampli classe D : adoucit les fronts."),
 ("Résistances", "10", ("R506",), "Amortit le filtre du haut-parleur : sans elle, il triple les parasites de 1 à 5 MHz."),
 ("Résistances", "10", None, "Grille des transistors du bas : amortit les oscillations sans ralentir la broche du G474."),
 ("Résistances", "100", None, "Série sur SWDIO (valeur du montage DAPLink) et sur SWCLK : limitent le courant si une seconde sonde parle en même temps."),
 ("Résistances", "4.7k", ("R701", "R702"), "Rappels de l'I2C : 0,7 mA, tient 400 kHz avec le câble court de l'écran."),
 ("Résistances", "4.7k", ("R311",), "Rappel de grille de Q304, plus fort que celui de Q302 : en mode BOOT, le G474 tire sa broche vers le haut (I2C3)."),
 ("Résistances", "4.7k", None, "Fusible électronique : R356 précharge les condensateurs, R344 entretient le verrou."),
 ("Résistances", "47k", ("R109", "R208"), "Rappel de grille des transistors USB."),
 ("Résistances", "47k", None, "Haut du pont qui surveille la précharge du fusible."),
 ("Résistances", "100k", None, "Rappels à très faible courant : grille d'inversion, ouverture lente du fusible, ligne de données du micro."),
 ("Résistances", "1M", None, "Garde le fusible fermé quand rien n'est branché."),
 ("Connecteurs et commandes", "RST", None, "Bouton de remise à zéro du G474."), ("Connecteurs et commandes", "BOOT", None, "Démarre le G474 en mode USB DFU : programmation sans sonde."), ("Connecteurs et commandes", "USER", None, "Bouton libre."),
 ("Connecteurs et commandes", "USB-C", None, "Une prise pour le G474, une pour la sonde ; l'une ou l'autre alimente la carte. **En stock.**"),
 ("Connecteurs et commandes", "Extension", None, "Barrette mâle 2 x 10 : 2 PWM, SPI, CAN, UART, 7 broches libres, 3,3 V, 5 V et masse."),
 ("Connecteurs et commandes", "SWD F103", None, "Première programmation de la sonde."), ("Connecteurs et commandes", "SWD G474", None, "Quatre pastilles nues : sonde externe de secours, à relier par des fils soudés. Jamais en même temps que celle de la carte."),
 ("Connecteurs et commandes", "ENTREE", None, "Bornier à vis 5,08 mm."), ("Connecteurs et commandes", "SORTIE", None, "Bornier à vis 5,08 mm."), ("Connecteurs et commandes", "Haut-parleur", None, "Haut-parleur de 8 Ω, 0,25 W ou plus."),
 ("Connecteurs et commandes", "Generateur", None, "Barrette des générateurs et des entrées de mesure, avec une masse par voie."), ("Connecteurs et commandes", "OLED", None, "Barrette femelle : l'écran se retire. **Module en stock.**"),
 ("Connecteurs et commandes", "Module INMP441", None, "Deux barrettes femelles. Micro numérique : le bruit du découpage ne l'atteint pas. **Module en stock.**"), ("Connecteurs et commandes", "EC11", None, "Encodeur avec poussoir : règle la tension de sortie."),
 ("Mécanique et test", "Kelvin", None, "Rien à souder : deux ponts de cuivre qui prennent la mesure sur les pastilles du shunt."), ("Mécanique et test", "M3", None, "Trous reliés à la masse."), ("Mécanique et test", "", "TP", "Point de test pour pince d'oscilloscope."),
]
def raison(p):
    for fam, v, refs, t in POURQUOI:
        if refs == "TP" and p["ref"].startswith("TP") or v and refs != "TP" and not p["ref"].startswith("TP") and (p["val"] == v or v[0].isalpha() and len(v) > 2 and p["val"].startswith(v)) and (refs is None or p["ref"] in refs): return fam, t
G = collections.OrderedDict(); manque = []
for p in P:
    r = raison(p)
    if not r: manque.append(p["ref"]+" "+p["val"]); continue
    G.setdefault((r[0], "Points de test" if p["ref"].startswith("TP") else p["val"], p["lcsc"], r[1]), []).append(p["ref"])
assert not manque, "pièces sans raison écrite : "+", ".join(manque)
def refs(l):   # C101, C102, C103 -> C101 à C103
    l = sorted(l, key=lambda r: (re.sub(r"\d", "", r), int(re.sub(r"\D", "", r)))); o = []; i = 0
    while i < len(l):
        j = i
        while j+1 < len(l) and int(re.sub(r"\D", "", l[j+1])) == int(re.sub(r"\D", "", l[j]))+1 and l[j+1][0] == l[j][0]: j += 1
        o += [f"{l[i]} à {l[j]}"] if j-i > 1 else l[i:j+1]; i = j+1
    return ", ".join(o)
def val(v, f):   # 100m 1W -> 100 mΩ, 1 W
    m, u = re.match(r"([\d.]+)([pnumkMR]?)(?:Hz)?(?:[ /](.*))?$", v), {"Condensateurs": "F", "Résistances": "Ω", "Bobine et ferrites": "H", "Quartz": "Hz"}.get(f)
    if not (m and u): return v
    p, u = ("", "Ω") if m[2] == "R" else (m[2].replace("u", "µ"), u)
    return m[1].replace(".", ",")+" "+p+u+(", "+re.sub(r"(\d)([A-Za-z%])", r"\1 \2", m[3], count=1) if m[3] else "")
prix = 0; ext = []; o = []; fams = list(dict.fromkeys(f for f, *_ in POURQUOI))
for f in fams:
    ls = [(k, r) for k, r in G.items() if k[0] == f]
    if not ls: continue
    o += [f"\n## {f}\n", "| Références | Valeur | Pièce (LCSC) | Prix | Pourquoi |", "|---|---|---|---|---|"]
    for (_, v, l, t), r in ls:
        q = base.execute("select MFR_Part, Library_Type, Price from components where LCSC=?", (l,)).fetchone() if l else None; u = float(re.search(r"([\d.]+)$", str(q[2]).split(",")[0]).group(1)) if q else 0
        if q: prix += u*len(r)
        if q and q[1] == "Extended": ext.append(l)
        o.append(f"| {refs(r)} | {val(v, f)} | {q[0]+' ('+l+')' if q else 'à fournir'} | {('%.3f $' % u).replace('.', ',') if q else ''} | {t}{' **Frais de 3 $.**' if q and q[1] == 'Extended' else ''} |")
n = sum(1 for p in P if p["lcsc"]); d = len({p["lcsc"] for p in P if p["lcsc"]})
tete = f"""# Composants : quoi et pourquoi

Page écrite par `outils/nomenclature.py` à partir du schéma. Le script refuse une pièce dont le choix n'est pas justifié.

- **{len(P)} composants**, dont {n} montés par JLCPCB ({d} références différentes). Les autres viennent du stock ou se soudent à la main.
- **{len(ext) or "Aucune"} référence avec frais au montage** : tout ce que JLCPCB monte est au catalogue sans frais (« Basic » ou « Preferred »).
- **Pièces déjà en stock utilisées en priorité** : ne pas racheter ce qu'on possède est le premier levier de prix. Détail dans [Fabrication](fabrication.md#ce-que-le-stock-fait-gagner).
- Pièces à faire monter : environ **{('%.2f' % prix).replace('.', ',')} $ par carte**, hors frais et montage. Prix du catalogue local, copié le {time.strftime('%d/%m/%Y', time.localtime(os.path.getmtime(BASE)))}.
- **Taille :** 0402 pour les signaux et le découplage. 0603 pour la puissance, le fusible et l'ampli (chaleur, retouches), et pour 1 µF et 4,7 µF, qui perdent moins de capacité sous tension. Le 0201 n'existe pas au catalogue sans frais.
"""
assert not ext, f"références avec frais : {ext}"
open(ICI+"/../docs/composants.md", "w", encoding="utf-8", newline="\n").write(tete+"\n".join(o)+"\n"); print(len(P), "pièces,", d, "références JLC,", ext, "%.2f $" % prix)
