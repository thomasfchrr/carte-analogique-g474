"""Dessin des feuilles A4 : position de chaque pièce, fils et notes. Unité : 1,27 mm (A4 = 233 x 165).
V = pièce verticale (broche du haut), H = horizontale (broche de gauche), S = symbole centré, W = fil, P = alimentation, L = étiquette.
Une broche sans fil reçoit seule son étiquette. schema.py refuse un fil qui relie deux nets différents."""

def alimentation(f):
    f.cadre(12, 24, 172, 78, "Régulateur 3,3 V")
    f.W((22, 46), (80, 46)); f.P("+5V", 22, 46); [f.V(c, x, 46) for c, x in (("C1", 28), ("C2", 40), ("C3", 60))]
    f.S("U1", 90, 50, tr=(-7, -7), tv=(-2, -7)); f.W((80, 48), (76, 48), (76, 46)); f.W((100, 46), (150, 46)); f.P("+3V3", 150, 46)
    f.W((100, 52), (104, 52), (104, 54), (100, 54)); f.W((104, 54), (104, 56)); f.P("GND", 104, 56)
    f.V("C4", 114, 46); f.V("C5", 126, 46); f.V("R1", 140, 46); f.W((140, 52), (140, 58)); f.V("D1", 140, 58); f.L("LED_+3V3_A", 140, 56)
    f.note(176, 28, ["Pourquoi un LD39050 ?", "Régulateur de ton stock : 500 mA, faible chute,", "stable avec des condensateurs céramique.", "Il ne chauffe que de 1,7 V x courant :", "0,5 W à 300 mA.", "", "C1 et C2 : réserve du +5 V, limitée", "à 11 uF : l'USB en admet 10 au", "branchement.", "C3 et C4 : contre U1, sinon il peut", "osciller. La fiche admet 1 à 22 uF", "en sortie, toute la carte comprise."])
    f.cadre(12, 88, 90, 114, "Points de test"); [f.S(f"TP{i}", 10+14*i, 100) for i in range(1, 5)]
    f.cadre(98, 88, 172, 114, "Contrôle KiCad"); f.drapeau("GND", 112, 100); f.drapeau("+5V", 128, 100)
    f.note(140, 96, ["Ces drapeaux disent seulement", "à KiCad que ces nets sont", "alimentés. Aucune pièce."])
    f.note(14, 122, ["Chemin de l'énergie", "USB utilisateur ou USB débogueur  ->  +5V (feuille usb)  ->  U1  ->  +3V3  ->  ferrite FB101  ->  +3V3A (feuille microcontroleur).", "Le buck-boost a sa propre entrée et sa propre sortie : il n'est relié à la carte que par la masse et les signaux du G474."])

def usb(f):
    for dy, j, c1, c2, u, q, r1, r2, vb, nom in ((0, "J101", "R106", "R107", "U103", 101, "R108", "R109", "VBUS_USR", "USB utilisateur (relié au G474)"), (56, "J201", "R205", "R206", "U202", 201, "R207", "R208", "VBUS_DBG", "USB du débogueur (relié au F103)")):
        y = lambda v: v+dy
        W = lambda *p: f.W(*[(a, b+dy) for a, b in p])
        f.cadre(12, y(20), 160, y(68), nom); f.S(j, 26, y(44), tr=(-8, -17), tv=(-8, -15))
        W((38, 32), (122, 32)); f.drapeau(vb, 82, y(32), fil=False); f.L(vb, 90, y(32))
        W((38, 38), (42, 38)); f.H(c2, 42, y(38), bas=True); W((48, 38), (52, 38)); f.P("GND", 52, y(38))
        W((38, 36), (56, 36)); f.H(c1, 56, y(36), bas=True); W((62, 36), (65, 36), (65, 38)); f.P("GND", 65, y(38))
        W((38, 42), (48, 42), (48, 48), (68, 48)); W((38, 44), (42, 44), (42, 42)); W((38, 46), (68, 46)); W((38, 48), (42, 48), (42, 46))
        f.S(u, 72, y(46), tr=(3, 5)); W((72, 42), (72, 32)); W((68, 46), (82, 46)); W((68, 48), (82, 48))
        d = "G4" if dy == 0 else "F1"; f.L(f"USB_{d}_D+", 82, y(46), "d"); f.L(f"USB_{d}_D-", 82, y(48), "d")
        f.S(f"Q{q}", 126, y(34), 90, tr=(-3, -7)); W((130, 32), (150, 32)); f.P("+5V", 150, y(32))
        f.S(f"Q{q+1}", 112, y(50), 180); f.S(f"Q{q+2}", 136, y(50), m="x")
        W((110, 46), (110, 32)); W((138, 46), (138, 32)); W((116, 50), (132, 50)); W((120, 50), (120, 54), (110, 54)); f.V(r1, 110, y(54))
        W((126, 38), (126, 54), (138, 54)); f.V(r2, 138, y(54))
    f.V("R110", 146, 42, "VBUS_USR"); f.W((146, 48), (146, 52)); f.V("R111", 146, 52); f.L("VBUS_USR_S", 146, 50, "d")
    f.note(166, 24, ["Résistances de 5,1 k (CC1 et CC2)", "Elles annoncent un appareil au chargeur", "USB-C : sans elles, pas de 5 V.", "", "SRV05-4", "Protège D+ et D- contre les décharges", "électrostatiques. Au plus près de la prise.", "", "Transistors à la place d'une diode", "Une diode perdrait 0,3 à 0,5 V. Le MOSFET", "perd 0,05 V. Les deux SS8550 comparent la", "prise et le +5V : si le +5V vient de l'autre", "prise, le MOSFET se coupe. On peut donc", "brancher les deux USB ensemble.", "Simulé : simulation/deux_usb.py", "", "Vitesse : USB 2.0 full speed, 12 Mbit/s", "sur les deux prises.", "", "Résistance de rappel sur D+ (1,5 k)", "G474 : intégrée à la puce.", "F103 : R211, feuille debogueur.", "", "R110 et R111 : préviennent le G474 que", "son câble USB est branché."])

def microcontroleur(f):
    x, y = 80, 84
    f.S("U101", x, y, tr=(9, -60), tv=(9, 58))
    f.W((14, 18), (68, 18), (84, 18)); f.P("+3V3", 68, 18); [f.W((x+d, 26), (x+d, 18)) for d in (-6, -4, -2, 0, 2, 4)]; [f.V(f"C{100+i}", 6+8*i, 18) for i in range(1, 8)]
    f.W((86, 26), (86, 22), (146, 22)); [f.V(c, u, 22) for c, u in (("C108", 112), ("C109", 126), ("C110", 136))]; f.drapeau("+3V3A", 104, 22, fil=False); f.L("+3V3A", 94, 22, "h"); f.H("FB101", 146, 22, "+3V3A"); f.W((152, 22), (160, 22)); f.P("+3V3", 160, 22)
    f.W((62, 34), (14, 34)); f.V("C111", 14, 34); f.V("C112", 22, 34); f.L("VREF", 34, 34, "h")
    f.W((62, 42), (44, 42), (44, 44)); f.S("Y101", 44, 47, 270, tr=(3, -2.4), tv=(3, -0.6)); f.W((62, 44), (56, 44), (56, 50), (44, 50)); f.W((36, 42), (44, 42)); f.W((36, 50), (44, 50)); f.H("C114", 30, 42, "GND"); f.H("C115", 30, 50, "GND", bas=True)
    f.W((30, 42), (28, 42), (28, 50), (30, 50)); f.W((40, 47), (28, 47)); f.W((28, 50), (28, 52)); f.P("GND", 28, 52); f.L("G4_OSC_IN", 46, 42); f.L("G4_OSC_OUT", 48, 50)
    f.W((80, 140), (80, 142), (82, 142), (82, 140)); f.P("GND", 80, 142)
    f.W((62, 74), (49, 74)); f.L("QSPI_CLK", 49, 74, "g"); f.W((98, 84), (110, 84)); f.L("BOOT0", 110, 84); f.W((98, 128), (110, 128)); f.L("BTN_USER", 110, 128)   # à l'écart des étiquettes voisines
    f.cadre(120, 38, 222, 78, "Flash QSPI 8 Mo"); f.S("U102", 180, 60, tr=(9, 6.5), tv=(9, 9)); f.W((162, 46), (194, 46)); f.W((180, 50), (180, 46)); f.P("+3V3", 180, 46); f.V("C113", 194, 46); f.V("R101", 162, 46, "+3V3"); f.W((162, 52), (162, 54), (172, 54)); f.W((154, 54), (162, 54)); f.L("QSPI_CS", 154, 54, "g")
    f.note(122, 43, ["Flash de ton stock.", "6 fils au lieu de 4 :", "lecture 4 fois plus", "rapide qu'en SPI.", "R101 la garde", "désactivée pendant", "le démarrage."])
    f.cadre(120, 84, 222, 126, "Reset, démarrage, bouton, LED")
    f.W((134, 96), (150, 96)); f.L("NRST", 134, 96, "g"); f.V("C116", 140, 96); f.H("SW101", 150, 96); f.W((158, 96), (160, 96)); f.P("GND", 160, 96)
    f.W((134, 112), (150, 112)); f.L("BOOT0", 134, 112, "g"); f.V("R102", 140, 112); f.H("SW102", 150, 112); f.W((158, 112), (164, 112)); f.P("+3V3", 164, 112)
    f.W((182, 98), (200, 98)); f.L("BTN_USER", 182, 98, "g"); f.V("R103", 189, 92, "+3V3"); f.P("+3V3", 189, 92); f.V("C117", 196, 98); f.H("SW103", 200, 98); f.W((208, 98), (210, 98)); f.P("GND", 210, 98)
    for y_, r, d, n in ((113, "R104", "D101", "LED1"), (120, "R105", "D102", "LED2")): f.L(n, 180, y_, "g"); f.W((180, y_), (184, y_)); f.H(r, 184, y_); f.W((190, y_), (200, y_)); f.H(d, 200, y_, f"LED_{n}_A"); f.W((206, y_), (210, y_)); f.P("GND", 210, y_)
    f.note(10, 62, ["Découplage (C101 à C107)", "Un 100 nF par broche", "d'alimentation, collé à elle,", "et 4,7 uF en réserve.", "", "Alimentation analogique", "FB101 bloque le bruit du 3,3 V", "numérique, comme le demande", "ST (AN5093). VREF (2,9 V) est", "produite par le G474 : elle", "fixe la précision des mesures.", "", "Quartz 16 MHz", "C114 et C115 = 10 pF, car le", "quartz demande 9 pF avec", "environ 4 pF de pistes.", "", "BOOT0", "Tenir BOOT, appuyer sur RST :", "le G474 démarre en mode", "programmation par USB.", "", "NRST", "Rappel interne au G474 :", "pas de résistance à ajouter.", "", "USER : C117 efface les rebonds.", "", "Broches à laisser au repos", "PB10, PB11, PB13, PB14, PD14 : si", "elles commutent, elles perturbent", "VREF (erreur ST ES0430, 2.8.1)."])

def debogueur(f):
    f.S("U201", 80, 76, tr=(8, -34), tv=(8, 34)); f.W((76, 34), (148, 34)); f.V("C209", 148, 34); f.P("+3V3", 76, 34); [f.W((u, 44), (u, 34)) for u in (76, 78, 80, 82, 84)]; [f.V(f"C{201+i}", 98+10*i, 34) for i in range(5)]
    f.W((66, 50), (20, 50)); f.V("R202", 44, 44, "+3V3"); f.P("+3V3", 44, 44); f.V("C208", 20, 50); f.L("F1_NRST", 26, 50)
    f.H("R203", 54, 54, "GND"); f.W((60, 54), (66, 54)); f.P("GND", 54, 54, 270); f.L("F1_BOOT0", 60, 54)
    f.W((66, 58), (46, 58), (46, 62)); f.S("Y201", 46, 65, 270, tr=(3, -2.4), tv=(3, -0.6)); f.W((66, 60), (58, 60), (58, 68), (46, 68)); f.W((40, 58), (46, 58)); f.W((40, 68), (46, 68)); f.H("C206", 34, 58, "GND"); f.H("C207", 34, 68, "GND", bas=True)
    f.W((34, 58), (32, 58), (32, 68), (34, 68)); f.W((32, 68), (32, 70)); f.P("GND", 32, 70); f.L("F1_OSC_IN", 47, 58); f.L("F1_OSC_OUT", 47, 68)
    f.H("R204", 54, 76, "GND", bas=True); f.W((60, 76), (66, 76)); f.P("GND", 54, 76, 270); f.L("F1_BOOT1", 60, 76)
    f.H("D201", 48, 84, "LED_F1_LED1_A"); f.W((54, 84), (66, 84)); f.H("R212", 28, 84, "+3V3"); f.W((34, 84), (48, 84)); f.W((24, 84), (28, 84)); f.P("+3V3", 24, 84); f.L("F1_LED1", 57, 84); f.L("LED_F1_LED1_A", 35, 84)
    f.W((94, 68), (104, 68)); f.H("D202", 104, 68, "F1_LED2"); f.W((110, 68), (123, 68)); f.H("R213", 123, 68, "LED_F1_LED2_A"); f.W((129, 68), (133, 68)); f.P("+3V3", 133, 68); f.L("LED_F1_LED2_A", 111, 68); f.L("F1_LED2", 96, 68)
    f.W((94, 72), (118, 72)); f.H("R210", 118, 72, "F1_DM"); f.W((124, 72), (138, 72)); f.L("USB_F1_D-", 138, 72, "d"); f.W((94, 74), (126, 74)); f.H("R209", 126, 74, "F1_DP", bas=True); f.W((132, 74), (138, 74)); f.L("USB_F1_D+", 138, 74, "d")
    f.V("R211", 116, 74, "F1_DP"); f.W((94, 80), (116, 80)); f.L("F1_USB_PU", 100, 80); f.L("F1_DM", 95, 72); f.L("F1_DP", 109, 74)
    f.W((66, 96), (46, 96)); f.L("SWDIO", 46, 96, "g"); f.W((66, 98), (42, 98)); f.L("SWCLK_OUT", 54, 98); f.H("R214", 36, 98, "SWCLK", bas=True); f.L("SWCLK", 36, 98, "g"); f.H("R201", 51, 100, "SWDIO", bas=True); f.W((57, 100), (66, 100)); f.W((51, 100), (49, 100), (49, 96)); f.L("SWDIO_OUT", 57.5, 100)
    f.W((80, 108), (80, 110), (82, 110), (82, 108)); f.P("GND", 80, 110)
    f.cadre(166, 28, 222, 78, "Connecteurs SWD"); f.S("J202", 200, 42, tr=(-1, -6), tv=(-1, 7)); f.S("J203", 200, 62, tr=(-1, -8), tv=(-1, 9))
    f.note(12, 114, ["Rôle", "Ce F103 est la sonde de programmation : il relie le PC au G474 (programme, débogage) et ajoute un port série,", "comme sur une carte Nucleo. Logiciel CMSIS-DAP, reconnu par OpenOCD.", "", "Lignes SWDIO et SWCLK", "SWDIO passe par deux broches : PB14 envoie, à travers R201 (100 ohms), et PB12 lit la ligne. SWCLK passe par R214.", "Ces résistances limitent le courant si une sonde externe, soudée sur J203, parle en même temps que le F103."])
    f.note(146, 84, ["USB du F103", "R209 et R210 (22 ohms) adaptent la ligne.", "R211 (1,5 k) signale au PC un appareil full speed.", "Elle est commandée par PA15 : le logiciel peut se", "débrancher et se rebrancher sans toucher au câble.", "", "Quartz 8 MHz", "L'USB exige une horloge à 0,25 % près : l'oscillateur", "interne du F103 ne suffit pas.", "", "Connecteurs", "J202 sert une seule fois, pour programmer le F103.", "J203 : 4 pastilles nues reliées au G474, en secours.", "Une seule sonde à la fois : fermer OpenOCD avant."])

def buckboost_entree(f):
    f.S("J301", 16, 40, 180, tr=(-4, -5), tv=(-4, 4)); f.W((20, 38), (30, 38)); f.W((20, 40), (22, 40), (22, 42)); f.P("GND", 22, 42); f.L("BB1_EXT", 21, 38)
    f.S("Q306", 34, 40, 90, tr=(-3, -7)); f.W((38, 38), (64, 38)); f.V("R340", 34, 46); f.W((34, 44), (34, 46)); f.V("D305", 41, 38, "BB1_EXT_P"); f.W((41, 44), (34, 44)); f.L("BB1_PG", 35, 44); f.W((52, 38), (52, 44)); f.V("D311", 52, 44, "BB1_EXT_P", t="g"); f.L("BB1_EXT_P", 41, 38)
    f.H("R341", 64, 38, "BB1_EXT_P"); f.W((70, 38), (76, 38)); f.H("R342", 76, 38, "BB1_FM", bas=True); f.L("BB1_FM", 70.5, 38); f.W((82, 38), (122, 38)); f.L("BB1_EXT_S", 92, 38)
    f.S("Q307", 126, 40, 90, "y", tr=(-3, -7)); f.W((130, 38), (190, 38)); f.L("BB1_VIN", 190, 38, "d")
    f.S("Q308", 66, 60, 180); f.W((64, 56), (64, 38)); f.H("C343", 68, 52, "BB1_EXT_P"); f.W((64, 52), (68, 52)); f.W((74, 52), (76, 52), (76, 60)); f.W((70, 60), (134, 60)); f.L("BB1_FB", 88, 60)
    f.V("R343", 86, 46, "BB1_EXT_S"); f.W((86, 38), (86, 46)); f.W((86, 52), (86, 60))
    f.W((64, 64), (90, 64)); f.H("D307", 90, 64, "BB1_FC", bas=True); f.L("BB1_FC", 68, 64); f.W((96, 64), (126, 64)); f.L("BB1_FG", 114, 64)
    f.W((80, 60), (80, 66)); f.V("R344", 80, 66, "BB1_FB"); f.W((80, 72), (80, 76)); f.L("BB1_FK", 80, 76, "d2"); f.S("Q309", 78, 80); f.P("GND", 80, 84)
    f.W((64, 64), (64, 68)); f.V("R345", 64, 68, "BB1_FC"); f.W((64, 74), (64, 80), (74, 80)); f.V("R346", 64, 80, t="g"); f.V("C344", 69, 80); f.L("BB1_FL", 66, 80)
    f.W((126, 44), (126, 66)); f.V("R347", 126, 66); f.W((126, 72), (126, 76)); f.L("BB1_FE", 126, 74, "d2"); f.S("Q310", 128, 80, m="y"); f.P("GND", 126, 84); f.W((132, 80), (144, 80)); f.L("BB1_FA", 134, 80); f.V("R357", 144, 74, "BB1_VIN"); f.V("R358", 144, 80); f.H("R356", 104, 88, "BB1_EXT_S"); f.V("R359", 120, 38, "BB1_EXT_S", t="g"); f.V("D306", 98, 38, "BB1_EXT_S"); f.W((98, 44), (126, 44)); f.V("C341", 104, 50, "BB1_EXT_P"); f.L("BB1_EXT_P", 104, 50); f.W((104, 56), (104, 64))
    f.W((126, 54), (130, 54)); f.H("C342", 130, 54, "BB1_FG", bas=True); f.V("R348", 138, 44, "BB1_VIN"); f.W((138, 38), (138, 44)); f.W((136, 54), (138, 54), (138, 50)); f.L("BB1_FD", 138, 54, "d2"); f.H("R349", 134, 60, "BB1_FB", bas=True); f.W((140, 60), (150, 60), (150, 38))
    f.V("R301", 168, 38, "BB1_VIN"); f.W((168, 44), (168, 48)); f.V("R302", 168, 48); f.W((168, 48), (190, 48)); f.V("C301", 178, 48); f.L("BB1_VIN_S", 190, 48, "d")
    f.cadre(10, 24, 54, 60, "Bornier et protections"); f.cadre(56, 24, 156, 94, "Fusible électronique, 2 à 3 A"); f.cadre(160, 24, 222, 64, "Mesure de la tension d'entrée")
    f.note(12, 66, ["Q306 : si l'alimentation est", "branchée à l'envers, il reste", "coupé. D305 limite sa grille", "à 12 V.", "D311 écrête les surtensions", "à partir de 22 V."])
    f.note(160, 70, ["68 k et 10 k : 20 V deviennent 2,6 V,", "sous la limite de 2,9 V du convertisseur.", "C301 filtre le bruit de découpage."])
    f.note(12, 100, ["Fonctionnement du fusible", "1. R341 et R342 (0,2 ohm en tout) transforment le courant en tension. Q308 conduit à partir de 2 à 3 A.", "2. Q308 fait conduire Q309, qui entretient Q308 : les deux se verrouillent, même si le courant retombe.", "3. D307 remonte alors la grille de Q307, qui se coupe. Pour réarmer : débrancher l'entrée une dizaine de secondes.", "", "Précharge : R356 remplit d'abord les condensateurs. Q310 n'autorise Q307 que si VIN dépasse 2 V : sur un court-circuit, Q307 reste fermé.", "Puis C341, C342 et R347 ouvrent Q307 lentement (0,41 A au plus). R359 et la 1N4148 (fuite très faible) le gardent bien coupé.", "D306 limite la grille de Q307 à 5,6 V. C343 et C344 évitent les coupures dues aux parasites."])
    f.note(12, 128, ["Limites connues (simulation/fusible.py)", "Sous 4 V, il peut ne pas couper franchement : à 3,3 V, 0,3 A continue de passer.", "Un court-circuit sur la carte pendant l'ouverture (0,1 s à 20 V, 0,6 s à 5 V) reste risqué.", "Premiers essais : alimentation de laboratoire limitée à 1 A."])

def buckboost1(f):
    f.W((38, 34), (98, 34)); f.W((120, 34), (188, 34)); f.L("BB1_VIN", 38, 34, "g"); f.L("BB1_VOUT", 188, 34, "d")
    for k, s, r, q, c, d, hi, m in (("A", 1, 303, 311, 361, "D301", "BB1_VIN", None), ("B", -1, 310, 314, 362, "D302", "BB1_VOUT", "y")):
        X = lambda v: v if s > 0 else 226-v
        W = lambda *p: f.W(*[(X(a), b) for a, b in p])
        ori = lambda vert: ({"m": "x"} if vert else {}) if s > 0 else ({"rot": 180} if vert else {"m": "y"})
        def H(ref, x0, y, n, **o): f.H(ref, x0 if s > 0 else 226-x0-6, y, n if s > 0 else f.autre(ref, n), **o)
        n = lambda t: f"BB1_{t}{k}"
        g, dr = "g" if s > 0 else "d", "d" if s > 0 else "g"
        tq, tq2 = ({}, {}) if s > 0 else [dict(tr=(-2.5, y), tv=(-2.5, y+2), jr="right", jv="right") for y in (-7, 4.4)]; f.S(f"Q{301 if s > 0 else 303}", X(96), 44, **ori(1), **tq); W((98, 40), (98, 34)); f.S(f"Q{302 if s > 0 else 304}", X(96), 64, **ori(0), **tq2); W((98, 48), (98, 60)); W((98, 68), (98, 72))
        f.S(f"Q{q}", X(36), 60, **ori(0)); W((38, 64), (38, 67)); f.V(f"R{r+4}", X(38), 67); f.L(n("E"), X(38), 66, None if s > 0 else "g"); f.L(n("B"), X(26)-(0 if s > 0 else 6), 60); W((38, 34), (38, 38)); f.V(f"R{r+5}", X(38), 38, hi); W((38, 44), (38, 56))
        f.L(n("HI"), X(20), 60, g); H(f"R{r+2}", 20, 60, n("HI")); W((26, 60), (32, 60)); f.V(f"R{r+3}", X(28), 60)
        W((38, 50), (50, 50)); W((52, 44), (50, 44), (50, 56), (52, 56)); f.S(f"Q{q+1}", X(56), 44, **ori(0)); f.S(f"Q{q+2}", X(56), 56, **ori(1)); W((58, 40), (58, 34)); W((58, 48), (58, 52)); f.P("GND", X(58), 60)
        W((58, 50), (62, 50)); H(f"R{c}", 62, 50, n("O"), bas=True); W((68, 50), (89, 50), (89, 44), (92, 44))
        W((50, 44), (50, 38), (62, 38)); H(f"R{r+6}", 62, 38, n("X"), bas=True); W((68, 38), (72, 38), (72, 50)); f.V(d, X(78), 40, hi, t=dr); W((78, 34), (78, 40)); W((78, 46), (78, 50))
        W((92, 64), (78, 64)); H(f"R{r}", 72, 64, n("LI")); f.L(n("LI"), X(72), 64, g); f.V(f"R{r+1}", X(80), 64)
        f.L(n("X"), X(44)-(0 if s > 0 else 5), 50); f.L(n("GH"), X(80)-(0 if s > 0 else 6), 50); f.L(n("GL"), X(82)-(0 if s > 0 else 6), 64)
    f.V("C307", 89, 34, "BB1_VIN"); f.W((89, 40), (89, 44)); f.V("C303", 88, 64, "BB1_GLA"); f.W((88, 70), (88, 72), (98, 72)); f.V("C305", 137, 34, "BB1_VOUT"); f.W((137, 40), (137, 44))
    f.W((98, 54), (110, 54)); f.H("L301", 110, 54, "BB1_SWA"); f.W((116, 54), (128, 54)); f.S("TP301", 103, 54, 180); f.S("TP302", 123, 54, 180); f.V("D313", 118, 40, "BB1_VOUT", t="g"); f.W((118, 40), (118, 34), (120, 34)); f.W((118, 46), (118, 50), (128, 50))
    f.W((98, 34), (107, 34), (107, 60)); f.V("C345", 107, 60, "BB1_VIN"); f.W((107, 66), (107, 72)); f.W((120, 34), (120, 60)); f.V("C346", 120, 60, "BB1_VOUT", t="g"); f.W((120, 66), (120, 72))
    f.L("BB1_SWA", 99, 54); f.L("BB1_SWB", 119, 54); f.W((98, 72), (128, 72)); f.V("R350", 113, 72); f.L("BB1_SH", 104, 72)
    f.W((23, 91), (57, 91)); f.L("BB1_VIN", 23, 91, "g"); [f.V(c, u, 91) for c, u in (("C350", 26), ("C351", 34), ("C352", 45), ("C353", 57))]
    f.W((108, 90), (206, 90)); f.L("BB1_VOUT", 108, 90, "g"); [f.V(c, u, 90) for c, u in (("C360", 112), ("C361", 121), ("C362", 132), ("C363", 143), ("C364", 154), ("D312", 166))]; f.V("R360", 176, 90, "BB1_VOUT")
    f.W((57, 91), (71, 91)); f.S("TP305", 71, 91, 180, tr=(-1, 4), tv=(-1, 6)); f.S("TP306", 199, 90, 180, tr=(-1.5, 2), tv=(-1.5, 4), jr="right", jv="right"); f.S("TP307", 83, 104); f.P("GND", 83, 104); f.S("TP308", 91, 104); f.P("GND", 91, 104)
    f.V("R317", 183, 90, "BB1_VOUT"); f.W((183, 96), (183, 100)); f.V("R318", 183, 100); f.W((183, 100), (196, 100)); f.V("C306", 191, 100); f.L("BB1_VOUT_S", 196, 100, "d"); f.S("J302", 210, 90, tr=(-2, -4), tv=(-2, 5)); f.W((206, 92), (204, 92), (204, 94)); f.P("GND", 204, 94)
    f.L("BB1_SH", 20, 120, "g"); f.S("NT301", 22, 120, tr=(-2, 2), tv=(-2, 4)); f.W((24, 120), (34, 120)); f.L("BB1_SH_P", 25, 120); f.H("R351", 34, 120, "BB1_SH_P"); f.W((40, 120), (62, 120)); f.L("BB1_IP", 62, 120, "d"); f.V("R352", 44, 114, "VREF"); f.L("VREF", 44, 114, "h"); f.V("R353", 44, 120); f.V("C340", 54, 123, "BB1_IP"); f.W((54, 120), (54, 123)); f.W((54, 129), (54, 133))
    f.P("GND", 20, 133, 270); f.S("NT302", 22, 133, tr=(-2, 2), tv=(-2, 4)); f.W((24, 133), (34, 133)); f.L("BB1_SH_N", 25, 133); f.H("R354", 34, 133, "BB1_SH_N"); f.W((40, 133), (62, 133)); f.L("BB1_IM", 62, 133, "d"); f.W((44, 133), (44, 142), (48, 142)); f.H("R355", 48, 142, "BB1_IM"); f.W((54, 142), (62, 142)); f.L("BB1_IL", 62, 142, "d"); f.S("TP303", 58, 142);
    f.cadre(10, 17, 222, 83, "Pont de puissance : le bras A abaisse, le bras B élève"); f.cadre(10, 87, 76, 102, "Condensateurs d'entrée"); f.cadre(98, 87, 222, 112, "Sortie : condensateurs, surtension, mesure de tension"); f.cadre(10, 106.5, 76, 150, "Mesure du courant de la bobine, à 4 fils")
    f.note(12, 19.5, ["Commande des transistors", "Q301 et Q303 sont de type P : pas besoin d'une tension plus haute que l'entrée. Q311 et Q314, avec R307 et R314, limitent leur commande à 6 V.", "Q312/Q313 et Q315/Q316 chargent les grilles vite. R361 et R362 (0 ohm) relient les grilles : un condensateur à cette place les laissait dériver, et un transistor P à seuil bas chauffait. D301 et D302 : sécurité, la grille ne dépasse pas la source.", "C303, C305 et C307 évitent que le découpage rallume un transistor. D313 conduit pendant les temps morts du bras B. C345 et C346 : boucle rapide de chaque bras, sans passer par le shunt."])
    f.note(80, 116, ["Abaisseur : le bras A découpe, Q303 reste passant.", "Élévateur : le bras B découpe, Q301 reste passant.", "200 kHz, 22 uH : ondulation d'environ 1 A au pire cas.", "", "Mesure du courant : R350 (10 milliohms) côté masse,", "amplifiée 20 fois par l'ampli interne du G474 :", "0,2 V par ampère, 1,49 V à courant nul.", "Valable seulement quand Q302 ou Q304 conduit.", "Relever le zéro au démarrage : l'ampli peut", "décaler la mesure de 0,3 A.", "", "Limites : 1 A en sortie, 20 V au plus.", "Les transistors tiennent 30 V. Alarme à 3 A dans la bobine :", "elle ouvre les quatre transistors sans le programme."])

def audio(f):
    f.cadre(12, 22, 120, 68, "Micro numérique (module INMP441)")
    f.S("MK501", 54, 48, tr=(-8, -6), tv=(-8, 6)); f.W((44, 46), (32, 46)); f.L("MIC_WS", 32, 46, "g"); f.W((44, 48), (32, 48)); f.L("MIC_SCK", 32, 48, "g"); f.W((44, 50), (42, 50), (42, 54)); f.P("GND", 42, 54)
    f.W((64, 46), (68, 46), (68, 36), (90, 36)); f.P("+3V3", 68, 36); f.V("C501", 80, 36); f.V("C502", 90, 36); f.W((64, 48), (72, 48), (72, 54), (98, 54)); f.L("MIC_SD", 98, 54, "d"); f.V("R501", 78, 54); f.W((64, 50), (66, 50), (66, 54)); f.P("GND", 66, 54)
    f.note(126, 28, ["Pourquoi un module ?", "Le micro est numérique : le son arrive déjà converti,", "le bruit du découpage ne peut pas l'abîmer.", "Liaison I2S sur le périphérique SAI1 du G474.", "", "L/R à la masse : le micro parle sur la voie gauche.", "R501 garde la ligne à zéro pendant la voie droite."])
    f.cadre(12, 74, 172, 126, "Ampli classe D fait par le G474, haut-parleur 8 ohms")
    f.S("Q501", 80, 92, m="x"); f.S("Q502", 80, 108); f.W((82, 88), (82, 84), (96, 84)); f.P("+3V3", 82, 84); f.V("C503", 96, 84); f.W((82, 96), (82, 104)); f.P("GND", 82, 112)
    for y, r, rp, n, g in ((92, "R502", "R503", "HP_H", "HP_GH"), (108, "R504", "R505", "HP_L", "HP_GL")): f.L(n, 36, y, "g"); f.W((36, y), (40, y)); f.H(r, 40, y, n); f.W((46, y), (76, y)); f.L(g, 66, y)
    f.V("R503", 58, 86, "+3V3"); f.P("+3V3", 58, 86); f.V("R505", 58, 108)
    f.W((82, 100), (92, 100)); f.L("HP_SW", 84, 100); f.H("FB501", 92, 100, "HP_SW", bas=True); f.W((98, 100), (124, 100)); f.V("C507", 106, 100, "HP_F"); f.L("HP_F", 110, 100); f.W((106, 106), (106, 109)); f.L("HP_RC", 106, 108, "d2"); f.V("R506", 106, 109, "HP_RC")
    f.W((120, 92), (124, 92)); f.W((120, 108), (124, 108)); f.W((120, 92), (120, 100), (120, 108)); [f.H(c, 124, y, "HP_F") for c, y in (("C504", 92), ("C505", 100), ("C506", 108))]; [f.W((130, y), (134, y)) for y in (92, 108)]; f.W((134, 92), (134, 100), (134, 108)); f.W((130, 100), (150, 100)); f.L("SPK", 138, 100)
    f.S("J501", 154, 100, tr=(-2, -4), tv=(-1, 5)); f.W((150, 102), (148, 102), (148, 104)); f.P("GND", 148, 104)
    f.note(176, 78, ["Pourquoi pas une puce ?", "Aucun ampli audio dans les pièces", "sans frais de JLCPCB. Deux", "transistors et le G474 suffisent :", "0,1 W, assez pour un bip ou", "une voix.", "", "C504 à C506 : bloquent le continu,", "qui abîmerait le haut-parleur.", "Les graves sont coupés sous", "300 Hz environ."])
    f.note(14, 131, ["Filtre FB501, C507, R506 : il réduit les parasites au-dessus de 5 MHz. R506 est indispensable, sinon", "la ferrite et le condensateur résonnent. Simulé : simulation/filtre_hp.py.", "R503 et R505 gardent les deux transistors coupés tant que le G474 n'a pas démarré."])

def signaux(f):
    f.cadre(12, 22, 140, 78, "Générateur 2 voies")
    for y, u, r, t, d, g in ((40, 1, ("R601", "R602"), "TP601", "DAC1", "GEN1"), (62, 2, ("R603", "R604"), "TP602", "DAC2", "GEN2")):
        f.S("U601", 50, y, unite=u, tr=(-1, -6), tv=(4, -4) if u == 1 else (4, -4)); f.W((44, y-2), (36, y-2)); f.L(d, 36, y-2, "g"); f.W((44, y+2), (42, y+2), (42, y+8), (60, y+8), (60, y), (56, y)); f.W((60, y), (64, y)); f.H(r[0], 64, y, g+"_B"); f.W((70, y), (76, y)); f.L(g+"_R", 70.5, y); f.H(r[1], 76, y, g+"_R"); f.W((82, y), (92, y)); f.L(g, 92, y, "d"); f.L(g+"_B", 46, y+8)
    f.S("U601", 112, 50, unite=3, tr=(3, 2), tv=(3, 4)); f.W((112, 44), (112, 38), (124, 38)); f.L("+3V3A", 112, 38, "h"); f.V("C601", 124, 38)
    f.cadre(12, 84, 100, 140, "Entrées de mesure, 0 à 2,9 V")
    for y, r, c, d, n in ((104, "R605", "C602", "D601", "AIN1"), (128, "R606", "C603", "D602", "AIN2")):
        f.L(n+"_EXT", 30, y, "g"); f.W((30, y), (34, y)); f.H(r, 34, y); f.W((40, y), (78, y)); f.V(c, 46, y); f.S(d, 62, y-4, tr=(-4, -5), tv=(1, -5)); f.P("GND", 56, y-4, 270); f.L("+3V3A", 68, y-4, "d"); f.L(n, 78, y, "d")
    f.cadre(146, 22, 222, 60, "Connecteur"); f.S("J601", 190, 40, tr=(-1, -8), tv=(-6, 9))
    f.note(146, 66, ["Générateur", "Le G474 fabrique le signal, mais sa sortie est faible.", "Le MCP6002 (monté en suiveur) fournit le courant.", "Deux fois 1 k par voie : 20 V branchés par erreur", "ne font passer que 10 mA (le MCP6002 en admet 30).", "Impédance de sortie : 2 k, à compter dans les mesures.", "", "Entrées", "R605 et R606 (10 k) limitent le courant, les diodes", "renvoient toute tension trop haute ou négative", "vers les alimentations. 220 pF : filtre à 72 kHz.", "Chacune a son ADC (4 et 3), jamais partagé avec le", "convertisseur : une voie fausserait l'autre.", "", "Alimenté en +3V3A pour rester loin du bruit numérique."])

def interface(f):
    f.cadre(12, 22, 108, 66, "Écran OLED SSD1306 (I2C)")
    f.S("J701", 74, 48, tr=(-1, -6), tv=(-5, 7)); f.W((42, 34), (86, 34)); f.P("+3V3", 42, 34); f.V("R702", 42, 38, "+3V3"); f.W((42, 34), (42, 38)); f.W((42, 44), (42, 52)); f.V("R701", 52, 38, "+3V3"); f.W((52, 34), (52, 38)); f.W((52, 44), (52, 50))
    f.W((70, 50), (34, 50)); f.L("I2C_SCL", 34, 50, "g"); f.W((70, 52), (34, 52)); f.L("I2C_SDA", 34, 52, "g"); f.W((70, 48), (62, 48), (62, 34)); f.P("GND", 70, 46, 270); f.V("C701", 86, 34)
    f.cadre(12, 72, 108, 128, "Encodeur rotatif avec bouton"); f.S("SW701", 62, 94, tr=(-3, -7), tv=(-3, 7))
    f.W((56, 92), (26, 92)); f.L("ENC_A", 26, 92, "g"); f.V("R703", 46, 82, "+3V3"); f.P("+3V3", 46, 82); f.W((46, 88), (46, 92)); f.V("C702", 32, 92); f.P("GND", 56, 94, 270)
    f.W((56, 96), (52, 96), (52, 114), (26, 114)); f.L("ENC_B", 26, 114, "g"); f.V("R704", 44, 104, "+3V3"); f.P("+3V3", 44, 104); f.W((44, 110), (44, 114)); f.V("C703", 32, 114)
    f.W((68, 92), (94, 92)); f.L("ENC_SW", 94, 92, "d"); f.V("R705", 76, 82, "+3V3"); f.P("+3V3", 76, 82); f.W((76, 88), (76, 92)); f.V("C704", 86, 92); f.W((68, 96), (70, 96), (70, 98)); f.P("GND", 70, 98)
    f.cadre(114, 22, 222, 66, "Connecteur d'extension"); f.S("J102", 170, 42, tr=(-2, -11), tv=(-3, 13)); [f.S(f"TP{101+i}", 124+9*i, 54) for i in range(0)]
    f.cadre(114, 72, 222, 94, "Points de test et vis de fixation"); [f.S(f"TP{101+i}", 124+14*i, 82) for i in range(3)]; [f.S(f"H{i}", 154+15*i, 82) for i in range(1, 5)]
    f.note(114, 100, ["4,7 k sur SCL et SDA : le bus I2C ne sait que tirer vers zéro, ces", "résistances le ramènent à 3,3 V.", "10 k et 10 nF par contact (fiche ALPS) : ils effacent les rebonds de l'encodeur.", "Les 4 vis sont reliées à la masse.", "SYNC1 et SYNC2 : sorties pour déclencher un oscilloscope."])
    f.note(14, 134, ["Extension : 3,3 V, 5 V, PWM, SPI, CAN, port série et 7 broches libres du G474. Tout est en 3,3 V."])

TITRES = {"alimentation": "Alimentation 3,3 V", "usb": "Prises USB-C et sélection du 5 V", "microcontroleur": "Microcontrôleur STM32G474", "debogueur": "Débogueur STM32F103 (CMSIS-DAP)", "buckboost_entree": "Buck-boost 1/2 : entrée et fusible",
          "buckboost1": "Buck-boost 2/2 : puissance", "audio": "Audio : micro et haut-parleur", "signaux": "Générateur et mesures", "interface": "Écran, encodeur, extension"}
DESCRIPTIFS = {"carte_analogique": "Vue d'ensemble : les blocs et leurs liaisons", "alimentation": "5 V vers 3,3 V, 500 mA, régulateur LD39050", "usb": "Deux prises USB-C, protections, choix de la source 5 V", "microcontroleur": "STM32G474, découplage, quartz, mémoire flash, boutons", "debogueur": "Sonde DAPLink et port série, comme sur une Nucleo", "buckboost_entree": "Bornier 3,3 à 20 V, inversion, surtension, fusible électronique", "buckboost1": "Pont à 4 transistors, bobine, mesures, sortie 1,8 à 20 V", "audio": "Micro numérique I2S et ampli classe D à deux transistors", "signaux": "2 sorties GEN, 2 entrées AIN, protégées jusqu'à 20 V", "interface": "Écran OLED, encodeur, LED, connecteur d'extension"}   # cartouche
