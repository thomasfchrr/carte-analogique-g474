"""Génère le projet KiCad (une feuille par bloc) : python schema.py
Le circuit est décrit dans blocs(). Attention : relancer écrase les feuilles .kicad_sch."""
import re, os, sys, uuid, glob, shutil, collections, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import feuilles
ICI = os.path.dirname(os.path.abspath(__file__)); K = os.path.join(ICI, "..", "kicad"); NOM = "carte_analogique"
SYM = "C:/Program Files/KiCad/10.0/share/kicad/symbols/"
EE = ICI+"/lcsc/"   # empreintes et modèles 3D importés de LCSC (easyeda2kicad)
uid = lambda *a: str(uuid.uuid5(uuid.NAMESPACE_URL, "/".join(map(str, a))))
ROOT = uid("racine")

# --- s-expressions
def cartouche(n): return f'(company "Carte analogique STM32G474") (comment 1 "{feuilles.DESCRIPTIFS[n]}") (comment 2 "Prototype d\'étude, jamais fabriqué") (comment 3 "Auteur : thomasfchrr")'
def lire(s):
    pile = [[]]
    for t in re.findall(r'"(?:\\.|[^"\\])*"|[()]|[^\s()]+', s):
        if t == "(": pile.append([])
        elif t == ")": e = pile.pop(); pile[-1].append(e)
        else: pile[-1].append(t)
    return pile[0][0]
def ecrit(e, n=0):
    if isinstance(e, str): return e
    if all(isinstance(x, str) for x in e): return "\t"*n + "(" + " ".join(e) + ")"
    out = "\t"*n + "("; k = 0
    while k < len(e) and isinstance(e[k], str): k += 1
    return out + " ".join(e[:k]) + "\n" + "\n".join(ecrit(x, n+1) if not isinstance(x, str) else "\t"*(n+1)+x for x in e[k:]) + "\n" + "\t"*n + ")"
_lib = {}
def lib(f):
    if f not in _lib: _lib[f] = {x[1].strip('"'): x for x in lire(open(SYM+f+".kicad_sym", encoding="utf-8").read()) if x[0] == "symbol"}
    return _lib[f]

# --- symboles maison : boîtes (gauche, droite)
def boite(nom, g, d):
    h = max(len(g), len(d))*2.54; w = 10.16; T = '(effects (font (size 1.27 1.27)))'
    pins = ""
    for cote, l in ((-1, g), (1, d)):
        for i, (num, n, typ) in enumerate(l):
            pins += f'(pin {typ} line (at {cote*(w+2.54):g} {h/2-1.27-i*2.54:g} {0 if cote < 0 else 180}) (length 2.54) (name "{n}" {T}) (number "{num}" {T}))'
    return lire(f'(symbol "{nom}" (exclude_from_sim no) (in_bom yes) (on_board yes) (property "Reference" "U" (at 0 {h/2+2.54:g} 0) {T}) (property "Value" "{nom}" (at 0 {-h/2-2.54:g} 0) {T}) (property "Footprint" "" (at 0 0 0) (hide yes) {T}) (property "Datasheet" "" (at 0 0 0) (hide yes) {T}) (property "Description" "" (at 0 0 0) (hide yes) {T}) (symbol "{nom}_0_1" (rectangle (start {-w} {h/2:g}) (end {w} {-h/2:g}) (stroke (width 0.254) (type default)) (fill (type background)))) (symbol "{nom}_1_1" {pins}))')
I, O, P, W, N = "input", "output", "passive", "power_in", "no_connect"
_lib["carte"] = {n: boite(n, g, d) for n, g, d in (
    ("TPS61040", [(5, "VIN", W), (4, "EN", I)], [(1, "SW", O), (3, "FB", I), (2, "GND", W)]),
    ("LD39050", [(6, "VIN", W), (1, "EN", I)], [(4, "VOUT", "power_out"), (3, "PG", N), (5, "NC", N), (2, "GND", W), (7, "EP", W)]),
    ("INA180", [(3, "IN+", I), (4, "IN-", I)], [(5, "VS", W), (1, "OUT", O), (2, "GND", W)]),
    ("INA240", [(2, "IN+", I), (3, "IN-", I), (7, "REF1", I), (6, "REF2", I)], [(5, "VS", W), (8, "OUT", O), (4, "GND", W), (1, "NC", N)]),
    ("INMP441", [(5, "WS", I), (6, "SCK", I), (4, "L/R", I)], [(2, "VDD", W), (3, "SD", O), (1, "GND", W)]))}

def symbole(lid):
    """symbole aplati (héritage résolu), renommé pour lib_symbols"""
    f, n = lid.split(":"); e = lib(f)[n]; ext = next((x[1].strip('"') for x in e if x[0] == "extends"), None)
    if ext:
        base = json.loads(json.dumps(lib(f)[ext])); props = {x[1]: x for x in e if x[0] == "property"}
        base = [props.pop(x[1]) if x[0] == "property" and x[1] in props else x for x in base] + list(props.values())
    else: base, ext = json.loads(json.dumps(e)), n
    for x in base:
        if x[0] == "symbol": x[1] = x[1].replace(f'"{ext}_', f'"{n}_', 1)
    base[1] = f'"{lid}"'; return base
def broches(s):
    """{unité: [(numéro, nom, x, y, angle, type)]}"""
    r = collections.defaultdict(list)
    for u in s:
        if u[0] != "symbol": continue
        nu, style = map(int, u[1].strip('"').rsplit("_", 2)[1:])
        if style > 1: continue
        for p in u:
            if p[0] == "pin":
                d = {x[0]: x for x in p if isinstance(x, list)}
                r[nu].append((d["number"][1].strip('"'), d["name"][1].strip('"'), *map(float, d["at"][1:4]), p[1]))
    if 0 in r and len(r) > 1:
        c = r.pop(0)
        for u in r: r[u] += c
    return r or {1: []}

# --- description du circuit
R_ = dict(zip("0 15 4.7 10 22 47 100 330 470 1k 1.5k 2.2k 4.7k 5.1k 10k 15k 20k 33k 39k 47k 68k 100k 150k 1M".split(), "C21189 C22810 C23164 C22859 C23345 C23182 C22775 C23138 C23179 C21190 C22843 C4190 C23162 C23186 C25804 C22809 C4184 C4216 C23153 C25819 C23231 C25803 C22807 C22935".split()))
R4 = dict(zip("0 10 22 47 100 470 1k 1.5k 2.2k 4.7k 5.1k 10k 15k 20k 39k 47k 68k 100k 1M".split(), "C17168 C25077 C25092 C25118 C25076 C25117 C11702 C25867 C25879 C25900 C25905 C25744 C25756 C25765 C25783 C25792 C36871 C25741 C26083".split()))
def petite(ref):   # 0402 pour les résistances de signal ; 0603 dans la puissance, le fusible et l'ampli (chaleur, impulsions, retouches au fer)
    n = int(ref[1:]); return n in (301, 306, 317, 318, 340, 351, 352, 353, 354, 355) and ref != "R301" and ref != "R306" or not (300 <= n < 400 or n in (502, 504, 506))
C4 = {"100n": "C307331", "10n": "C15195", "220p": "C1530", "100p": "C1546", "33p": "C1562", "10p": "C32949"}   # 50 V ; 1 et 4,7 uF restent en 0603, un 0402 perd trop de capacité sous tension
C_ = {"100n": ("C14663", "0603"), "18p": ("C1647", "0603"), "33p": ("C1663", "0603"), "10p": ("C1634", "0603"), "1u": ("C15849", "0603"), "4.7u": ("C19666", "0603"), "10n": ("C57112", "0603"), "1n": ("C1588", "0603"), "2.2n": ("C1604", "0603"), "4.7n": ("C53987", "0603"), "220p": ("C1603", "0603"), "100p": ("C14858", "0603"), "20p": ("C1648", "0603"), "10u": ("C15850", "0805"), "4.7u/25V": ("C1779", "0805"), "10u/50V": ("C13585", "1206"), "22u/25V": ("C12891", "1206")}
MET = {"0603": "1608", "0805": "2012", "1206": "3216"}
pieces = []; cpt = collections.Counter(); bloc = None; TITRES = {}
def piece(ref, lid, val, fp, lcsc, nets, dnp=False):
    if ref[-1] == "?": cpt[ref] += 1; ref = f"{ref[:-1]}{base+cpt[ref]}"
    if fp == "Resistor_SMD:R_0603_1608Metric" and petite(ref): fp, lcsc = "Resistor_SMD:R_0402_1005Metric", R4[val]
    if fp == "Capacitor_SMD:C_0603_1608Metric" and val in C4 and petite(ref): fp, lcsc = "Capacitor_SMD:C_0402_1005Metric", C4[val]
    pieces.append(dict(ref=ref, lid=lid, val=val, fp=fp, lcsc=lcsc, nets={str(k): v for k, v in nets.items()}, bloc=bloc, dnp=dnp)); return ref
def R(v, a, b, dnp=False): return piece("R?", "Device:R", v, "Resistor_SMD:R_0603_1608Metric", R_[v], {1: a, 2: b}, dnp)
def C(v, a, b="GND", n=1, dnp=False):
    for _ in range(n): c, t = C_[v]; r = piece("C?", "Device:C", v, f"Capacitor_SMD:C_{t}_{MET[t]}Metric", c, {1: a, 2: b}, dnp)
    return r
def CP(a): return piece("C?", "Device:C_Polarized", "220u/35V", "carte:C2836441", "", {1: a, 2: "GND"})
def TP(net, nom=None): return piece("TP?", "Connector:TestPoint", nom or re.sub("^BB[12]_", "", net), "carte:C5277086", "", {1: net})
def LED(net_k, net_a, v="1k"): m = f"LED_{net_k if net_k != 'GND' else net_a}_A"; R(v, net_a, m); return piece("D?", "Device:LED", "rouge", "LED_SMD:LED_0603_1608Metric", "C2286", {1: net_k, 2: m})
def HDR(ref, n, val, nets, cols=1, genre="Header"):
    f = f"{cols}x{n:02d}"
    return piece(ref, f"Connector_Generic:Conn_01x{n:02d}" if cols == 1 else f"Connector_Generic:Conn_02x{n:02d}_Odd_Even", val, f"Connector_Pin{genre}_2.54mm:Pin{genre}_{f}_P2.54mm_Vertical", "", dict(enumerate(nets, 1)))
def BTN(ref, val, a, b): return piece(ref, "Switch:SW_Push", val, "carte:C318884", "C318884", {1: a, 2: b})
def USB(ref, val, vbus, dp, dm, sh="GND"):
    cc = [f"{ref}_CC1", f"{ref}_CC2"]
    piece(ref, "Connector:USB_C_Receptacle_USB2.0_16P", val, "Connector_USB:USB_C_Receptacle_HCTL_HC-TYPE-C-16P-01A", "", {"GND": "GND", "VBUS": vbus, "CC1": cc[0], "CC2": cc[1], "D+": dp, "D-": dm, "SHIELD": sh, "SBU1": None, "SBU2": None})
    for c in cc: R("5.1k", c, "GND")
def VERS5V(vbus):   # remplace une diode : perte de 0,05 V, se coupe si le 5 V vient de l'autre prise (simulation/deux_usb.py)
    groupe("Prise USB vers 5 V, sans diode"); g, r = vbus+"_G", vbus+"_R"; pnp = lambda b_, e, c: piece("Q?", "Transistor_BJT:Q_PNP_BEC", "SS8550", "Package_TO_SOT_SMD:SOT-23", "C8542", {1: b_, 2: e, 3: c})
    piece("Q?", "Transistor_FET:AO3401A", "AO3401A", "Package_TO_SOT_SMD:SOT-23", "C15127", {1: g, 2: "+5V", 3: vbus}); pnp(r, vbus, r); pnp(r, "+5V", g); R("10k", r, "GND"); R("47k", g, "GND")
GR = {}
def groupe(t): GR[len(pieces)] = t   # sous-bloc : tout ce qui suit est encadré ensemble
def debut(nom, titre, b):
    global bloc, base; bloc, base = nom, b; TITRES[nom] = titre; cpt.clear()

# erreur connue ES0430 2.8.1 : PB10, PB11, PB13, PB14 et PD14 qui commutent perturbent la référence interne VREF+ ; ces broches restent libres
G474 = {"PA8": "BB1_HIA", "PA9": "BB1_LIA", "PC8": "BB1_HIB", "PC9": "BB1_LIB", "PA1": "BB1_IP", "PC5": "BB1_IM", "PA2": "BB1_IL", "PC0": "BB1_VIN_S", "PC1": "BB1_VOUT_S", "PE10": "QSPI_CLK", "PE11": "QSPI_CS", "PE12": "QSPI_IO0", "PE13": "QSPI_IO1", "PE14": "QSPI_IO2", "PE15": "QSPI_IO3",
        "PC6": "HP_H", "PC7": "HP_L", "PA4": "DAC1", "PA5": "DAC2", "PE8": "AIN1", "PB0": "AIN2", "PA15": "I2C_SCL", "PB7": "I2C_SDA", "PE2": "ENC_A", "PE3": "ENC_B", "PC2": "ENC_SW",
        "PE0": "UART_G4_TX", "PE1": "UART_G4_RX", "PA13": "SWDIO", "PA14": "SWCLK", "PA11": "USB_G4_D-", "PA12": "USB_G4_D+", "PF0": "G4_OSC_IN", "PF1": "G4_OSC_OUT", "PG10": "NRST", "PB8": "BOOT0", "PC13": "BTN_USER", "PD15": "VBUS_USR_S",
        "PF9": "LED1", "PF10": "LED2", "PA10": "SYNC1", "PB9": "SYNC2", "PE4": "MIC_WS", "PE5": "MIC_SCK", "PE6": "MIC_SD", "PB12": "EXT_PWM1", "PB15": "EXT_PWM2", "PC10": "EXT_SCK", "PC11": "EXT_MISO", "PC12": "EXT_MOSI", "PD0": "EXT_CAN_RX", "PD1": "EXT_CAN_TX", "PD5": "EXT_TX", "PD6": "EXT_RX",
        "PD2": "EXT_PD2", "PD3": "EXT_PD3", "PD4": "EXT_PD4", "PD7": "EXT_PD7", "PB4": "EXT_PB4", "PB5": "EXT_PB5", "PB6": "EXT_PB6"}

def blocs():
    debut("alimentation", "Alimentation : USB vers 5 V, 3,3 V et 3,3 V analogique", 0)
    groupe("Entrees USB vers 5 V")
    C("10u", "+5V"); C("100n", "+5V")   # 11 uF en tout derrière les prises : la norme USB demande 10 uF au plus au branchement (simulation/usb_branchement.py)
    groupe("Regulateur 3,3 V"); piece("U?", "carte:LD39050", "LD39050PU33", "carte:C132827", "", {6: "+5V", 1: "+5V", 4: "+3V3", 3: None, 5: None, 2: "GND", 7: "GND"})   # stock utilisateur, soudé à la main
    C("1u", "+5V"); C("1u", "+3V3"); C("100n", "+3V3"); LED("GND", "+3V3")   # LD39050 : 1 à 22 uF en sortie, toute la carte comprise
    groupe("Points de test")
    for n in ("+5V", "+3V3", "VREF", "GND"): TP(n)

    debut("microcontroleur", "Microcontroleur : STM32G474VET6, decouplage, horloge, reset, USB utilisateur, extension", 100)
    groupe("STM32G474"); m = dict(G474); m.update({"VDD": "+3V3", "VSS": "GND", "VSSA": "GND", "VDDA": "+3V3A", "VREF+": "VREF", "VBAT": "+3V3"})
    piece("U?", "MCU_ST_STM32G4:STM32G474VETx", "STM32G474VET6", "Package_QFP:LQFP-100_14x14mm_P0.5mm", "", m)
    groupe("Decouplage"); C("100n", "+3V3", n=6); C("4.7u", "+3V3")   # DS12288, figure 16
    groupe("3,3 V analogique ; VREF 2,9 V vient du G474"); piece("FB?", "Device:FerriteBead", "600R", "Inductor_SMD:L_0603_1608Metric", "C1002", {1: "+3V3", 2: "+3V3A"}); C("4.7u/25V", "+3V3A")
    C("100n", "+3V3A"); C("1u", "+3V3A"); C("100n", "VREF"); C("1u", "VREF")   # condensateurs du guide ST AN5093 ; VREFBUF : 1,5 uF au plus (DS12288, table 78)
    groupe("Flash QSPI 8 Mo"); piece("U?", "Memory_Flash:W25Q32JVSS", "W25Q64JVSSIQ", "Package_SO:SOIC-8_5.3x5.3mm_P1.27mm", "", {1: "QSPI_CS", 2: "QSPI_IO1", 3: "QSPI_IO2", 4: "GND", 5: "QSPI_IO0", 6: "QSPI_CLK", 7: "QSPI_IO3", 8: "+3V3"}); C("100n", "+3V3"); R("10k", "QSPI_CS", "+3V3")   # stock utilisateur
    groupe("Horloge"); piece("Y?", "Device:Crystal_GND24", "16MHz", "Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm", "C13738", {1: "G4_OSC_IN", 3: "G4_OSC_OUT", 2: "GND", 4: "GND"}); C("10p", "G4_OSC_IN"); C("10p", "G4_OSC_OUT")   # CL 9 pF
    groupe("Reset, boot, bouton, LED"); C("100n", "NRST"); BTN("SW101", "RST", "NRST", "GND"); R("10k", "BOOT0", "GND"); BTN("SW102", "BOOT", "BOOT0", "+3V3"); R("10k", "BTN_USER", "+3V3"); BTN("SW103", "USER", "BTN_USER", "GND"); C("100n", "BTN_USER")   # rebonds : 10 k x 100 nF = 1 ms
    LED("GND", "LED1"); LED("GND", "LED2")
    groupe("USB du G474"); USB("J101", "USB-C utilisateur", "VBUS_USR", "USB_G4_D+", "USB_G4_D-")
    piece("U?", "Power_Protection:USBLC6-2SC6", "SRV05-4", "carte:C2827654", "C7420376", {1: "USB_G4_D+", 6: "USB_G4_D+", 3: "USB_G4_D-", 4: "USB_G4_D-", 5: "VBUS_USR", 2: "GND"})
    VERS5V("VBUS_USR")
    R("10k", "VBUS_USR", "VBUS_USR_S"); R("15k", "VBUS_USR_S", "GND")   # le G474 sait si son câble est branché (ST AN4879, carte alimentée par ailleurs)
    groupe("Extension et synchronisation"); HDR("J102", 10, "Extension", ["+3V3", "+5V", "EXT_PWM1", "EXT_PWM2", "EXT_SCK", "EXT_MISO", "EXT_MOSI", "EXT_CAN_RX", "EXT_CAN_TX", "EXT_PD2", "EXT_PD3", "EXT_PD4", "EXT_TX", "EXT_RX", "EXT_PD7", "EXT_PB4", "EXT_PB5", "EXT_PB6", "GND", "GND"], 2)
    TP("SYNC1"); TP("SYNC2"); TP("GND")

    debut("debogueur", "Debogueur : STM32F103 en sonde CMSIS-DAP (OpenOCD) et port serie", 200)
    groupe("STM32F103 (sonde CMSIS-DAP)"); piece("U?", "MCU_ST_STM32F1:STM32F103CBTx", "STM32F103CBT6", "Package_QFP:LQFP-48_7x7mm_P0.5mm", "", {"VDD": "+3V3", "VDDA": "+3V3", "VBAT": "+3V3", "VSS": "GND", "VSSA": "GND", "PD0": "F1_OSC_IN", "PD1": "F1_OSC_OUT", "NRST": "F1_NRST", "BOOT0": "F1_BOOT0", "PB2": "F1_BOOT1", "PA13": "F1_SWDIO", "PA14": "F1_SWCLK", "PA11": "F1_DM", "PA12": "F1_DP", "PA15": "F1_USB_PU", "PB13": "SWCLK_OUT", "PB14": "SWDIO_OUT", "PB12": "SWDIO", "PB0": "NRST", "PA2": "UART_G4_RX", "PA3": "UART_G4_TX", "PB6": "F1_LED1", "PA9": "F1_LED2"})
    C("100n", "+3V3", n=4); C("4.7u", "+3V3"); R("100", "SWDIO_OUT", "SWDIO")
    groupe("Horloge, reset, boot"); piece("Y?", "Device:Crystal", "8MHz", "Crystal:Crystal_SMD_5032-2Pin_5.0x3.2mm", "C115962", {1: "F1_OSC_IN", 2: "F1_OSC_OUT"}); C("33p", "F1_OSC_IN"); C("33p", "F1_OSC_OUT")
    R("10k", "F1_NRST", "+3V3"); C("100n", "F1_NRST"); R("10k", "F1_BOOT0", "GND"); R("10k", "F1_BOOT1", "GND"); C("1u", "+3V3")   # C209 : VDDA
    groupe("USB du debogueur"); USB("J201", "USB-C debogueur", "VBUS_DBG", "USB_F1_D+", "USB_F1_D-")
    piece("U?", "Power_Protection:USBLC6-2SC6", "SRV05-4", "carte:C2827654", "C7420376", {1: "USB_F1_D+", 6: "USB_F1_D+", 3: "USB_F1_D-", 4: "USB_F1_D-", 5: "VBUS_DBG", 2: "GND"})
    VERS5V("VBUS_DBG")
    R("22", "USB_F1_D+", "F1_DP"); R("22", "USB_F1_D-", "F1_DM"); R("1.5k", "F1_USB_PU", "F1_DP")
    groupe("LED et connecteurs SWD de secours"); LED("F1_LED1", "+3V3"); LED("F1_LED2", "+3V3")
    HDR("J202", 4, "SWD F103", ["+3V3", "F1_SWCLK", "GND", "F1_SWDIO"]); piece("J203", "Connector_Generic:Conn_01x04", "SWD G474", "carte:PADS_SWD_1x04", "", dict(enumerate(["+3V3", "SWCLK", "GND", "SWDIO"], 1))); R("100", "SWCLK_OUT", "SWCLK")   # pastilles nues ; la résistance limite le courant si une sonde externe parle en même temps

    for n in (1,):
        b = f"BB{n}_"; debut(f"buckboost{n}", "Buck-boost : 3,3 a 20 V vers 1,8 a 20 V, 1 A max, sans driver", 200+100*n); r = 200+100*n
        cap = lambda k, v, n: piece(f"C{r+k}", "Device:C", v, f"Capacitor_SMD:C_{C_[v][1]}_{MET[C_[v][1]]}Metric", C_[v][0], {1: n, 2: "GND"})
        chimique = lambda k, n: piece(f"C{r+k}", "Device:C_Polarized", "220u/35V", "carte:C2836441", "", {1: n, 2: "GND"})
        res = lambda k, v, a_, b_: piece(f"R{r+k}", "Device:R", v, "Resistor_SMD:R_0603_1608Metric", R_[v], {1: a_, 2: b_})
        tvs = lambda k, n: piece(f"D{r+k}", "Device:D_TVS_Uni" if "D_TVS_Uni" in lib("Device") else "Device:D_Zener", "SMAJ20A", "Diode_SMD:D_SMA", "C41376408", {1: n, 2: "GND"})
        def pont(v, s): R("68k", v, s); R("10k", s, "GND"); C("220p", s)
        groupe("Borne d entree : inversion de polarite, surtension"); piece(f"J{r+1}", "Connector:Screw_Terminal_01x02", "ENTREE", "carte:C8465", "", {1: "GND", 2: b+"EXT"})
        piece(f"Q{r+6}", "Transistor_FET:AO3401A", "AO3401A", "Package_TO_SOT_SMD:SOT-23", "C15127", {1: b+"PG", 2: b+"EXT_P", 3: b+"EXT"})
        res(40, "100k", b+"PG", "GND"); piece(f"D{r+5}", "Device:D_Zener", "BZT52C12", "Diode_SMD:D_SOD-123", "C19077410", {1: b+"EXT_P", 2: b+"PG"}); tvs(11, b+"EXT_P")
        # au-delà de 2 à 3 A, le PNP et le NPN se verrouillent et coupent le MOSFET ; réarmement en débranchant l'entrée (simulation/fusible.py)
        groupe("Fusible electronique : coupe entre 2 et 3 A, demarrage progressif"); [piece(f"R{r+k}", "Device:R", "100m 1W", "Resistor_SMD:R_2512_6332Metric", "", {1: x_, 2: y_}) for k, x_, y_ in ((41, b+"EXT_P", b+"FM"), (42, b+"EXT_S", b+"FM"))]
        piece(f"Q{r+7}", "Transistor_FET:AO3401A", "AO3401A", "Package_TO_SOT_SMD:SOT-23", "C15127", {1: b+"FG", 2: b+"EXT_S", 3: b+"VIN"}); piece(f"D{r+6}", "Device:D_Zener", "BZT52C5V6", "Diode_SMD:D_SOD-123", "C19077402", {1: b+"EXT_S", 2: b+"FG"})
        piece(f"Q{r+8}", "Transistor_BJT:Q_PNP_BEC", "SS8550", "Package_TO_SOT_SMD:SOT-23", "C8542", {1: b+"FB", 2: b+"EXT_P", 3: b+"FC"}); piece(f"Q{r+9}", "Transistor_BJT:Q_NPN_BEC", "MMBT3904", "Package_TO_SOT_SMD:SOT-23", "C20526", {1: b+"FL", 2: "GND", 3: b+"FK"})
        piece(f"D{r+7}", "Device:D", "1N4148WS", "Diode_SMD:D_SOD-323", "C2128", {1: b+"FG", 2: b+"FC"})
        res(43, "1k", b+"EXT_S", b+"FB"); res(44, "4.7k", b+"FK", b+"FB"); res(45, "2.2k", b+"FC", b+"FL"); res(46, "10k", b+"FL", "GND"); res(47, "100k", b+"FG", b+"FE"); res(48, "10k", b+"FD", b+"VIN"); res(49, "68k", b+"FB", b+"VIN")
        # précharge : Q307 ne s'ouvre que si VIN monte déjà par R356 ; sur un court-circuit il reste fermé. 1N4148 : une BAT54 fuit assez pour l'ouvrir
        piece(f"Q{r+10}", "Transistor_BJT:Q_NPN_BEC", "MMBT3904", "Package_TO_SOT_SMD:SOT-23", "C20526", {1: b+"FA", 2: "GND", 3: b+"FE"}); res(56, "4.7k", b+"EXT_S", b+"VIN"); res(57, "47k", b+"VIN", b+"FA"); res(58, "20k", b+"FA", "GND"); res(59, "1M", b+"EXT_S", b+"FG")
        for k, v, x_, y_ in ((41, "4.7u", b+"EXT_P", b+"FG"), (42, "100n", b+"FG", b+"FD"), (43, "10n", b+"EXT_P", b+"FB"), (44, "10n", b+"FL", "GND")): piece(f"C{r+k}", "Device:C", v, "Capacitor_SMD:C_0603_1608Metric", C_[v][0], {1: x_, 2: y_})
        groupe("Condensateurs et mesure de tension d entree"); cap(50, "100n", b+"VIN"); cap(51, "10u/50V", b+"VIN"); cap(52, "10u/50V", b+"VIN"); chimique(53, b+"VIN"); pont(b+"VIN", b+"VIN_S")
        fet = lambda t, g, src, d: piece("Q?", f"Transistor_FET:{t}", t, "Package_TO_SOT_SMD:SOT-23", {"AO3401A": "C15127", "AO3400A": "C20917"}[t], {1: g, 2: src, 3: d})
        bjt = lambda ref, t, nets: piece(ref, f"Transistor_BJT:Q_{'PNP' if t == 'SS8550' else 'NPN'}_BEC", t, "Package_TO_SOT_SMD:SOT-23", {"MMBT3904": "C20526", "SS8050": "C2150", "SS8550": "C8542"}[t], dict(enumerate(nets, 1)))
        for k, (x, haut) in enumerate((("A", b+"VIN"), ("B", b+"VOUT"))):
            sw, gh, gl, hi, li, m = b+"SW"+x, b+"GH"+x, b+"GL"+x, b+"HI"+x, b+"LI"+x, r+11+3*k
            groupe(f"Bras {x} : le G474 commande les transistors, grille du haut alimentee par {'l entree' if x == 'A' else 'la sortie'} (6 V max)")
            fet("AO3401A", gh, haut, sw); fet("AO3400A", gl, b+"SH", sw); R("10", li, gl); R("10k" if x == "A" else "4.7k", gl, "GND")   # 4,7 k : en mode BOOT, le G474 tire PC9 vers le haut (AN2606, I2C3)
            bjt(f"Q{m}", "MMBT3904", (b+"B"+x, b+"E"+x, b+"X"+x)); R("2.2k", hi, b+"B"+x); R("1.5k", b+"B"+x, "GND"); R("47", b+"E"+x, "GND"); R("470", haut, b+"X"+x)
            bjt(f"Q{m+1}", "SS8050", (b+"X"+x, b+"O"+x, haut)); bjt(f"Q{m+2}", "SS8550", (b+"X"+x, b+"O"+x, "GND")); R("10k", b+"X"+x, gh)
            piece(f"R{r+61+k}", "Device:R", "0", "Resistor_SMD:R_0603_1608Metric", R_["0"], {1: b+"O"+x, 2: gh}); cpt["C?"] += 1   # liaison directe : un condensateur ici laissait la grille dériver et chauffait un transistor P à seuil bas (simulation/buckboost.py). Le numéro sauté garde ceux des autres condensateurs
            piece("D?", "Device:D", "1N4148WS", "Diode_SMD:D_SOD-323", "C2128", {1: haut, 2: gh})   # filet de sécurité : la grille ne dépasse pas la source
            C(*(("2.2n", gl, b+"SH") if x == "A" else ("10n", haut, gh)))   # contre le rallumage par le front de tension
            if x == "A": piece(f"C{r+7}", "Device:C", "10n", "Capacitor_SMD:C_0603_1608Metric", C_["10n"][0], {1: haut, 2: gh})
            piece(f"C{r+(45 if x == 'A' else 46)}", "Device:C", "100n", "Capacitor_SMD:C_0603_1608Metric", C_["100n"][0], {1: haut, 2: b+"SH"})   # boucle rapide du bras, sans passer par le shunt
            if x == "B": piece(f"D{r+13}", "Device:D_Schottky", "SS34", "Diode_SMD:D_SMA", "C8678", {1: haut, 2: sw})
        groupe("Bobine ; courant mesure cote masse par l ampli interne du G474 (0,2 V/A, 1,49 V a 0 A)"); piece("L?", "Device:L", "22u", "carte:L_12x12mm_stock", "", {1: b+"SWA", 2: b+"SWB"}); piece(f"R{r+50}", "Device:R", "10m 1%", "Resistor_SMD:R_2512_6332Metric", "", {1: b+"SH", 2: "GND"})   # stock utilisateur (R010) ; neuf : C5375464
        [piece(f"NT{r+k}", "Device:NetTie_2", "Kelvin", "NetTie:NetTie-2_SMD_Pad0.5mm", "", {1: x_, 2: y_}) for k, x_, y_ in ((1, b+"SH", b+"SH_P"), (2, "GND", b+"SH_N"))]   # prises directement sur les pastilles du shunt : la chute dans le cuivre ne compte pas
        res(51, "1k", b+"SH_P", b+"IP"); res(52, "39k", "VREF", b+"IP"); res(53, "39k", b+"IP", "GND"); res(54, "1k", b+"SH_N", b+"IM"); res(55, "20k", b+"IM", b+"IL"); piece(f"C{r+40}", "Device:C", "100p", "Capacitor_SMD:C_0603_1608Metric", C_["100p"][0], {1: b+"IP", 2: b+"IM"})
        groupe("Borne de sortie : condensateurs, mesure de tension, surtension"); cap(60, "100n", b+"VOUT"); [cap(k, "10u/50V", b+"VOUT") for k in (61, 62, 63)]; chimique(64, b+"VOUT"); pont(b+"VOUT", b+"VOUT_S"); tvs(12, b+"VOUT"); res(60, "10k", b+"VOUT", "GND")   # vide la sortie en quelques secondes après l'arrêt
        piece(f"J{r+2}", "Connector:Screw_Terminal_01x02", "SORTIE", "carte:C8465", "", {1: b+"VOUT", 2: "GND"})
        groupe("Points de test")
        for t in ("SWA", "SWB", "IL"): TP(b+t)
        cpt["TP?"] += 1   # TP304 (masse en double) retiré, les numéros suivants ne bougent pas
        for t in ("VIN", "VOUT"): TP(b+t)   # oscilloscope : entrée et sortie, avec une masse près de VOUT et une près de SWB
        TP("GND"); TP("GND")

    debut("audio", "Audio : module micro I2S, haut-parleur", 500)
    groupe("Micro numerique : module INMP441 sur SAI1"); piece("MK?", "carte:INMP441", "Module INMP441", "carte:INMP441", "", {1: "GND", 2: "+3V3", 3: "MIC_SD", 4: "GND", 5: "MIC_WS", 6: "MIC_SCK"})
    C("100n", "+3V3"); C("1u", "+3V3"); R("100k", "MIC_SD", "GND")
    # demi-pont commandé par HRTIM1 CHF1/CHF2, découpage 100 kHz : environ 0,1 W (simulation/ampli_classe_d.py)
    groupe("Ampli classe D fait par le G474, haut-parleur 8 ohms"); R("47", "HP_H", "HP_GH"); R("10k", "HP_GH", "+3V3"); R("47", "HP_L", "HP_GL"); R("10k", "HP_GL", "GND")
    piece("Q?", "Transistor_FET:AO3401A", "AO3401A", "Package_TO_SOT_SMD:SOT-23", "C15127", {1: "HP_GH", 2: "+3V3", 3: "HP_SW"}); piece("Q?", "Transistor_FET:AO3400A", "AO3400A", "Package_TO_SOT_SMD:SOT-23", "C20917", {1: "HP_GL", 2: "GND", 3: "HP_SW"})
    C("4.7u/25V", "+3V3"); C("22u/25V", "HP_F", "SPK", n=3)   # 4,7 et pas 10 uF : le LD39050 veut 22 uF au plus sur tout le 3,3 V
    piece("FB?", "Device:FerriteBead", "600R 500mA", "Inductor_SMD:L_0805_2012Metric", "C1017", {1: "HP_SW", 2: "HP_F"}); C("10n", "HP_F", "HP_RC"); R("10", "HP_RC", "GND")   # filtre HF ; les 10 ohms évitent la résonance (simulation/filtre_hp.py)
    HDR("J501", 2, "Haut-parleur 8 ohms", ["SPK", "GND"])

    debut("signaux", "Generateur 2 voies et entrees de mesure protegees", 600)
    groupe("Generateur 2 voies"); piece("U?", "Amplifier_Operational:TLV9062xD", "MCP6002", "carte:C398355", "C7377", {3: "DAC1", 2: "GEN1_B", 1: "GEN1_B", 5: "DAC2", 6: "GEN2_B", 7: "GEN2_B", 8: "+3V3A", 4: "GND"}); C("100n", "+3V3A")
    for n in "12": R("1k", f"GEN{n}_B", f"GEN{n}_R"); R("1k", f"GEN{n}_R", f"GEN{n}")   # 20 V branchés par erreur : 10 mA au plus, le MCP6002 en supporte 30
    groupe("Entrees de mesure (0 a 2,9 V)")
    for n in "12":
        R("10k", f"AIN{n}_EXT", f"AIN{n}"); C("220p", f"AIN{n}")
        piece("D?", "Diode:BAT54S", "BAT54S", "Package_TO_SOT_SMD:SOT-23", "C7420333", {1: "GND", 2: "+3V3A", 3: f"AIN{n}"})
    groupe("Connecteur"); HDR("J601", 6, "Generateur / mesure", ["GEN1", "GND", "GEN2", "AIN1_EXT", "GND", "AIN2_EXT"])

    debut("interface", "Interface : module OLED, encodeur", 700)
    groupe("Module I2C : ecran OLED"); HDR("J701", 4, "OLED SSD1306", ["GND", "+3V3", "I2C_SCL", "I2C_SDA"], genre="Socket"); C("100n", "+3V3"); R("4.7k", "I2C_SCL", "+3V3"); R("4.7k", "I2C_SDA", "+3V3")
    groupe("Encodeur"); piece("SW?", "Device:RotaryEncoder_Switch", "EC11", "Rotary_Encoder:RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm", "", {"A": "ENC_A", "B": "ENC_B", "C": "GND", "S1": "ENC_SW", "S2": "GND"})
    for s, v in (("A", "10n"), ("B", "10n"), ("SW", "100n")): R("10k", "ENC_"+s, "+3V3"); C(v, "ENC_"+s)   # 10 nF laissaient 30 à 44 fronts au poussoir, 100 nF en donnent 2
    groupe("Fixation")
    for i in range(1, 5): piece(f"H{i}", "Mechanical:MountingHole_Pad", "M3", "MountingHole:MountingHole_3.2mm_M3_Pad", "", {1: "GND"})

T = "(effects (font (size 1.27 1.27)){})"
ALIM = {"GND": "power:GND", "+5V": "power:+5V", "+3V3": "power:+3V3"}
U = 1.27; g_ = lambda v: f"{round(v*U, 4):g}"
class Feuille:
    """une feuille A4 : positions données par feuilles.py ; chaque fil est contrôlé contre le circuit de blocs()"""
    def __init__(s, nom):
        s.nom, s.libs, s.corps, s.fils, s.br, s.et, s.poses = nom, {}, [], [], [], [], set(); s.n = 0; s.chemin = f"/{ROOT}/{uid('feuille', nom)}"; s.boites = []
    def uid(s, *a): s.n += 1; return uid(s.nom, s.n, *a)
    def pc(s, ref): return PIECES[ref]
    def net(s, p, b):
        for k in (b[0], b[1]):
            if k in p["nets"]: return p["nets"][k]
        assert b[5] == "no_connect" or p["lid"].startswith("MCU"), (p["ref"], b)
    @staticmethod
    def tourne(px, py, rot, m):
        for _ in range(rot//90): px, py = -py, px
        if m == "x": py = -py
        if m == "y": px = -px
        return px, -py
    def _inst(s, lid, x, y, rot, m, unite, ref, val, pr, pv, cle, fp="", lcsc="", dnp=False, nums=(), cache=False, jr="left", jv="left"):
        s.libs.setdefault(lid, symbole(lid)); ang = 90 if rot in (90, 270) else 0
        inv = {"left": "right", "right": "left"}
        def q(n, v, p, h, j):
            if (rot == 180 or m == "y" and rot == 0 or rot == 90 and m is None) and j in inv: j = inv[j]
            return f'(property "{n}" "{v}" (at {g_(p[0])} {g_(p[1])} {ang}) {"(hide yes) " if h else ""}(effects (font (size 1.27 1.27)){"" if j == "c" else f" (justify {j})"}))'
        s.corps.append(f'(symbol (lib_id "{lid}") (at {g_(x)} {g_(y)} {rot}) {f"(mirror {m})" if m else ""} (unit {unite}) (exclude_from_sim no) (in_bom {"no" if ref[0] == "H" or ref[:2] == "NT" else "yes"}) (on_board yes) (dnp {"yes" if dnp else "no"}) (uuid "{uid(s.nom, cle, unite)}") {q("Reference", ref, pr, cache, jr)} {q("Value", val, pv, False, jv)} {q("Footprint", fp, (x, y), True, "c")} {q("Datasheet", "", (x, y), True, "c")} {q("LCSC", lcsc, (x, y), True, "c") if lcsc else ""} {" ".join(f"""(pin "{n}" (uuid "{uid(s.nom, cle, unite, n)}"))""" for n in nums)} (instances (project "{NOM}" (path "{s.chemin}" (reference "{ref}") (unit {unite})))))')
    def S(s, ref, x, y, rot=0, m=None, unite=1, tr=None, tv=None, jr="left", jv="left"):
        p = s.pc(ref); br = broches(symbole(p["lid"])); u = unite if unite in br else next(iter(br)); assert (ref, u) not in s.poses, ref; s.poses.add((ref, u))
        if tr is None:
            if ref[0] == "Q": c = -1 if rot == 180 or m == "y" else 1; tr, tv, jr = (4*c, -1), (4*c, 1), "left" if c > 0 else "right"; jv = jr
            elif ref[:2] == "TP" and rot == 180: tr, tv = (1.5, 2), (1.5, 4)
            elif ref[:2] == "TP": tr, tv = (1.5, -4), (1.5, -2)
            else: tr, tv = (2.5, -1), (2.5, 1)
        tv = tv or (tr[0], tr[1]+2)
        s._inst(p["lid"], x, y, rot, m, u if 0 not in br else 1, ref, p["val"], (x+tr[0], y+tr[1]), (x+tv[0], y+tv[1]), ref, p["fp"], p["lcsc"], p["dnp"], [b[0] for b in br[u]], jr=jr, jv=jv)
        for b in br[u]:
            a, c = s.tourne(b[2]/U, b[3]/U, rot, m); d = {0: (-1, 0), 180: (1, 0), 90: (0, -1), 270: (0, 1)}[int(b[4])]; d = s.tourne(*d, rot, m)
            s.br.append((round(x+a, 2), round(y+c, 2), d, s.net(p, b), ref, b[0]))
    def _deux(s, ref, net, vert):
        p = s.pc(ref); b = broches(symbole(p["lid"])); b = b.get(1) or next(iter(b.values())); n = [s.net(p, q) for q in b]; assert len(b) == 2, ref
        if net is None: k = 0 if n[1] == "GND" or not vert or n[0] != "GND" else 1
        else: assert net in n, (ref, net, n); k = n.index(net)
        for rot in (0, 90, 180, 270):
            a, c = [s.tourne(q[2]/U, q[3]/U, rot, None) for q in b]; o = (a, c)[k], (a, c)[1-k]
            if (o[0][1] < o[1][1] and abs(o[0][0]-o[1][0]) < .1) if vert else (o[0][0] < o[1][0] and abs(o[0][1]-o[1][1]) < .1): return rot, o[0]
    def V(s, ref, x, y, net=None, t="d"):
        rot, o = s._deux(ref, net, True); cx, cy = x-o[0], y-o[1]; c = 1 if t == "d" else -1; e = 3 if s.pc(ref)["lid"].endswith("C_Polarized") else 2; j = "left" if c > 0 else "right"
        s.S(ref, cx, cy, rot, tr=(e*c, -1), tv=(e*c, 1), jr=j, jv=j)
    def H(s, ref, x, y, net=None, bas=False):
        rot, o = s._deux(ref, net, False); cx, cy = x-o[0], y-o[1]; v = s.pc(ref)["val"]; h = 2.2+(1 if s.pc(ref)["lid"].split(":")[1][:2] in ("Fe", "SW", "LE") else 0); h = h if bas else -h   # référence et valeur sur une ligne
        s.S(ref, cx, cy, rot, tr=(-(len(v)+1)*.5, h), tv=((len(ref)+1)*.5, h), jr="c", jv="c")
    def autre(s, ref, net): return next(n for n in s.pc(ref)["nets"].values() if n != net)
    def W(s, *pts):
        for a, b in zip(pts, pts[1:]):
            assert a[0] == b[0] or a[1] == b[1], (s.nom, "fil en biais", a, b)
            if a != b: s.fils.append((a, b))
    def P(s, net, x, y, rot=0):
        s.et.append((x, y, net)); s._inst(ALIM[net], x, y, rot, None, 1, f"#PWR{s.nom[:4].upper()}{s.nom[-1].upper()}{len(s.et):03d}", net, (x, y), (x, y+(3.6 if net == "GND" else -3.6)) if not rot else (x-5 if (rot == 270) == (net == "GND") else x+5, y), f"pwr{len(s.et)}", nums=["1"], cache=True, jv="c")
    def drapeau(s, net, x, y, fil=True):
        s._inst("power:PWR_FLAG", x, y, 0, None, 1, f"#FLG{s.nom[:4].upper()}{x}{y}", "PWR_FLAG", (x, y), (x, y-4), f"flag{net}", nums=["1"], cache=True, jv="c"); s.br.append((x, y, (0, 1), net, "#FLG", "1"))
    def L(s, net, x, y, cote=None):
        s.et.append((x, y, net)); glob_ = net in GLOBAUX or net in ALIM
        if glob_:
            rot, j = {"g": (180, "right"), "d": (0, "left"), "h": (90, "left"), "b": (270, "right"), None: (0, "left")}[cote]
            s.corps.append(f'(global_label "{net}" (shape bidirectional) (at {g_(x)} {g_(y)} {rot}) (effects (font (size 1.27 1.27)) (justify {j})) (uuid "{s.uid("et")}"))')
        else: s.corps.append(f'(label "{net}" (at {g_(x)} {g_(y)} {180 if cote == "g" else 0}) (effects (font (size 1.0 1.0)) (justify {"right bottom" if cote == "g" else "left bottom"})) (uuid "{s.uid("et")}"))')
    def cadre(s, x0, y0, x1, y1, t):
        s.corps.append(f'(rectangle (start {g_(x0)} {g_(y0)}) (end {g_(x1)} {g_(y1)}) (stroke (width 0.15) (type dash)) (fill (type none)) (uuid "{s.uid("cadre")}"))'); s._texte(t, x0, y0-1.4, 1.8, True)
    def _texte(s, t, x, y, h, gras=False, coul=""): s.corps.append(f'(text "{t}" (exclude_from_sim no) (at {g_(x)} {g_(y)} 0) (effects (font (size {h} {h}){" (thickness 0.3) (bold yes)" if gras else ""}{coul}) (justify left)) (uuid "{s.uid("t")}"))')
    def note(s, x, y, lignes):
        titre = True
        for i, l in enumerate(lignes):
            if l: s._texte(l, x, y+i*1.9, 1.27, coul=" (color 90 90 90 1)" if not titre else " (bold yes) (color 0 90 140 1)" )
            titre = not l
    def finit(s):
        sur = lambda p, f: min(f[0][0], f[1][0]) <= p[0] <= max(f[0][0], f[1][0]) and min(f[0][1], f[1][1]) <= p[1] <= max(f[0][1], f[1][1]); bouts = lambda f: f
        pere = {}
        def rac(a):
            pere.setdefault(a, a)
            while pere[a] != a: a = pere[a]
            return a
        noeuds = [(b[0], b[1]) for b in s.br]+[(e[0], e[1]) for e in s.et]
        for i, f in enumerate(s.fils):
            for p in noeuds:
                if sur(p, f): pere[rac(p)] = rac(("f", i))
            for j, h in enumerate(s.fils[:i]):
                if any(sur(p, h) for p in f) or any(sur(p, f) for p in h): pere[rac(("f", i))] = rac(("f", j))
        grp = collections.defaultdict(list)
        for b in s.br: grp[rac((b[0], b[1]))].append(b)
        for e in s.et: grp[rac((e[0], e[1]))].append((e[0], e[1], None, e[2], "étiquette", ""))
        nommes = {rac((e[0], e[1])) for e in s.et}; err = []
        for r, l in grp.items():
            if len({b[3] for b in l}) > 1: err.append(("court-circuit", [(b[4], b[5], b[3], b[0], b[1]) for b in l]))
        vus = set()
        for b in s.br:
            r = rac((b[0], b[1])); n = b[3]
            if r in nommes: continue
            if n is None:
                if (b[0], b[1]) not in vus: vus.add((b[0], b[1])); s.corps.append(f'(no_connect (at {g_(b[0])} {g_(b[1])}) (uuid "{s.uid("nc")}"))')
                continue
            nommes.add(r); relie = any(sur((b[0], b[1]), f) for f in s.fils); x, y = b[0], b[1]; d = b[2]
            if relie: err.append(("fil sans nom", n, b[4], b[5])) if n in GLOBAUX or n in ALIM else s.L(n, x, y); continue
            if n in ALIM and d == ((0, 1) if n == "GND" else (0, -1)): s.P(n, x, y); continue
            if n in ALIM and d[0]: s.P(n, x, y, 270 if (d[0] < 0) == (n == "GND") else 90); continue
            k = 2 if n in GLOBAUX or n in ALIM or not d[0] else len(n)*.85+1; k = round(k+.49); e = (x+k*d[0], y+k*d[1]); s.fils.append(((x, y), e))
            s.L(n, *e, {(-1, 0): "g", (1, 0): "d", (0, 1): "b", (0, -1): "h"}[d]) if n in GLOBAUX or n in ALIM else s.L(n, *e, "g" if d[0] > 0 else None)
        assert not err, "\n".join([s.nom]+[str(e) for e in err])
        for i, (a, b) in enumerate(s.fils): s.corps.append(f'(wire (pts (xy {g_(a[0])} {g_(a[1])}) (xy {g_(b[0])} {g_(b[1])})) (stroke (width 0) (type default)) (uuid "{uid(s.nom, "fil", i)}"))')
        for p in {p for f in s.fils for p in f} | {(b[0], b[1]) for b in s.br}:
            k = sum((2 if p not in f else 1) for f in s.fils if sur(p, f))+len({b[4] for b in s.br if (b[0], b[1]) == p})
            if k >= 3: s.corps.append(f'(junction (at {g_(p[0])} {g_(p[1])}) (diameter 0) (color 0 0 0 0) (uuid "{s.uid("j")}"))')
        s._texte(feuilles.TITRES[s.nom], 12, 12.6, 2.5, True)
        t = f'(kicad_sch (version 20250610) (generator "eeschema") (generator_version "10.0") (uuid "{uid("fichier", s.nom)}") (paper "A4") (title_block (title "{feuilles.TITRES[s.nom]}") (date "2026-12-30") (rev "1.2") {cartouche(s.nom)}) {ecrit(["lib_symbols"]+list(s.libs.values()))} {" ".join(s.corps)} (embedded_fonts no))'
        open(f"{K}/{s.nom}.kicad_sch", "w", encoding="utf-8", newline="\n").write(ecrit(lire(t))+"\n")

# module rond de 14 mm vu de dessus, inscriptions (et trou du micro) vers le haut : 2 barrettes femelles 1x3
INMP441 = '(footprint "INMP441" (version 20241229) (generator "schema") (layer "F.Cu") (attr through_hole) (property "Reference" "REF**" (at 0 -8 0) (layer "F.SilkS")) (property "Value" "INMP441" (at 0 8 0) (layer "F.Fab"))' + "".join(
    f'(pad "{n}" thru_hole {"rect" if n == 1 else "circle"} (at {x} {y}) (size 1.7 1.7) (drill 1) (layers "*.Cu" "*.Mask"))(fp_text user "{t}" (at {x} {y*.55:g} 0) (layer "F.SilkS") (effects (font (size 0.7 0.7) (thickness 0.1))))'
    for n, x, y, t in ((1, -2.54, -3.81, "GND"), (2, 0, -3.81, "VDD"), (3, 2.54, -3.81, "SD"), (4, -2.54, 3.81, "L/R"), (5, 0, 3.81, "WS"), (6, 2.54, 3.81, "SCK"))) + "".join(
    f'(fp_circle (center 0 0) (end {r} 0) (stroke (width {w}) (type solid)) (fill no) (layer "{c}"))' for r, w, c in ((7, .15, "F.SilkS"), (7, .1, "F.Fab"))) + "".join(f'(fp_rect (start -4.1 {y-1.5:g}) (end 4.1 {y+1.5:g}) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd"))' for y in (-3.81, 3.81)) + ")\n"

if __name__ == "__main__":
    os.makedirs(f"{K}/carte.pretty", exist_ok=True); blocs()
    refs = collections.Counter(p["ref"] for p in pieces); assert max(refs.values()) == 1, [r for r in refs if refs[r] > 1]
    for c in {p["fp"].split(":")[1] for p in pieces if p["fp"].startswith("carte:")}:
        if c == "INMP441": open(f"{K}/carte.pretty/{c}.kicad_mod", "w", encoding="utf-8").write(INMP441); continue
        s = open(f"{EE}{c}.kicad_mod", encoding="utf-8").read()
        s = re.sub(r'^\((module|footprint)\s+("[^"]*"|\S+)', f'(footprint "{c}"', s.strip()); s = re.sub(r'\(model .*\n?(?:.*\n)*?\s*\)\s*(?=\)\s*$)', '', s) if "(model" in s else s
        m3 = f"{EE}{c}.step"
        if os.path.exists(m3):   # modèle 3D copié dans le projet
            os.makedirs(f"{K}/carte.3dshapes", exist_ok=True); shutil.copy(m3, f"{K}/carte.3dshapes/{c}.step"); z = 270 if c == "C2827654" else 0
            s = s.rstrip()[:-1]+f'(model "${{KIPRJMOD}}/carte.3dshapes/{c}.step" (offset (xyz {2.54 if c == "C8465" else 0} 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 {z}))))'
        if c in ("C5340050", "C5443650"): s = re.sub(r'\(pad "?[6-9]"? ', '(pad "5" ', s)   # drain : une seule broche au schéma
        if c == "C5277086":   # contour d'occupation JLC invalide, remplacé par un cercle
            s = "\n".join(l for l in s.splitlines() if "CrtYd" not in l).rstrip()[:-1]+'(fp_circle (center 0 0) (end 1.45 0) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd")))'
        if c == "C318884":   # bouton : 1-2 et 3-4 sont reliés en interne, on prend deux pastilles en diagonale
            s = re.sub(r'\(pad "?[23]"? ', '(pad "" ', s); s = re.sub(r'\(pad "?4"? ', '(pad "2" ', s)
        open(f"{K}/carte.pretty/{c}.kicad_mod", "w", encoding="utf-8").write(s)
    open(f"{K}/carte.kicad_sym", "w", encoding="utf-8").write(ecrit(["kicad_symbol_lib", ["version", "20241209"], ["generator", '"schema"']]+list(_lib["carte"].values())))
    open(f"{K}/sym-lib-table", "w").write('(sym_lib_table (version 7) (lib (name "carte")(type "KiCad")(uri "${KIPRJMOD}/carte.kicad_sym")(options "")(descr "")))')
    open(f"{K}/fp-lib-table", "w").write('(fp_lib_table (version 7) (lib (name "carte")(type "KiCad")(uri "${KIPRJMOD}/carte.pretty")(options "")(descr "")))')
    PIECES = {p["ref"]: p for p in pieces}; F = T.format(" (justify left)"); dessins = {}
    for n in feuilles.TITRES: GLOBAUX = set(); dessins[n] = None
    # un net présent sur plusieurs feuilles a une étiquette globale, les autres restent locaux
    where = collections.defaultdict(set)
    class Sonde(Feuille):
        def finit(s): [where[b[3]].add(s.nom) for b in s.br if b[3] and b[4][0] != "#"]
    GLOBAUX = collections.defaultdict(int); [(lambda q: (getattr(feuilles, n)(q), q.finit()))(Sonde(n)) for n in feuilles.TITRES]
    GLOBAUX = {n for n, l in where.items() if len(l) > 1} | {"+3V3A"}
    s = f'(kicad_sch (version 20250610) (generator "eeschema") (generator_version "10.0") (uuid "{ROOT}") (paper "A4") (title_block (title "Carte analogique et puissance") (date "2026-12-30") (rev "1.2") {cartouche("carte_analogique")}) (lib_symbols)'
    poses = set()
    for i, n in enumerate(feuilles.TITRES):
        q = Feuille(n); getattr(feuilles, n)(q); q.finit(); poses |= q.poses; x, y = 20.32+(i % 3)*88.9, 45.72+(i//3)*40.64
        s += f'(sheet (at {x} {y}) (size 76.2 22.86) (stroke (width 0.2) (type solid)) (fill (color 0 0 0 0)) (uuid "{uid("feuille", n)}") (property "Sheetname" "{n}" (at {x} {y-1} 0) {F}) (property "Sheetfile" "{n}.kicad_sch" (at {x} {y+25} 0) {F}) (instances (project "{NOM}" (path "/{ROOT}" (page "{i+2}")))))(text "{feuilles.TITRES[n]}" (exclude_from_sim no) (at {x+3} {y+11.4} 0) {T.format(" (justify left)")} (uuid "{uid("resume", n)}"))'
    s += f'(text "Carte analogique : STM32G474, buck-boost, audio, mesures" (exclude_from_sim no) (at 20.32 25.4 0) (effects (font (size 3 3) (thickness 0.5) (bold yes)) (justify left)) (uuid "{uid("titre")}"))(text "Une feuille par bloc. Double-cliquer sur un bloc pour ouvrir sa feuille." (exclude_from_sim no) (at 20.32 33 0) {F} (uuid "{uid("aide")}"))'
    manque = {(p["ref"], u) for p in pieces for u in broches(symbole(p["lid"]))}-poses; assert not manque, ("pièces absentes des feuilles", sorted(manque))
    s += '(sheet_instances (path "/" (page "1"))) (embedded_fonts no))'
    open(f"{K}/{NOM}.kicad_sch", "w", encoding="utf-8", newline="\n").write(ecrit(lire(s))+"\n")
    if not os.path.exists(f"{K}/{NOM}.kicad_pro"): open(f"{K}/{NOM}.kicad_pro", "w").write(json.dumps({"meta": {"filename": NOM+".kicad_pro", "version": 3}}))
    json.dump(pieces, open(f"{ICI}/pieces.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0); print(len(pieces), "composants")
