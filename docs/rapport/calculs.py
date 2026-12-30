"""Recalcul des applications numériques du rapport, à partir des valeurs des fichiers du dépôt.

Lancer : python calculs.py   (Python 3, numpy non requis)
Les chiffres « simulés » sont ceux de docs/simulations.md et docs/conception.md ; le script ne les recalcule pas,
il les relit comme valeurs de comparaison. Les hypothèses ajoutées au calcul sont écrites en commentaire.
"""
import math

F = 200e3          # fréquence de découpage (docs/conception.md)
L = 22e-6          # bobine FXL1040-220 (schema.py : L301 22 µH, 5 A)
T = 1 / F
R_SH = 10e-3       # shunt R350, 10 mΩ (schema.py)
G_AMP = 20e3 / 1e3 # gain de l'ampli : R355 / R354 (schema.py)
VREF = 2.9         # référence interne du G474, 2,9 V (docs/firmware.md)
ADC_N = 4096       # 12 bits : pas de tension = Vref / 4096
ADC_CODE_MAX = 4095  # code maximal lu par le G474 (convention des seuils de docs/firmware.md)
ESR = 0.15         # résistance série du condensateur de sortie retenue en simulation (simulation/condensateurs.py)

def sep(titre):
    print("\n== " + titre + " ==")

# 1. Rapports cycliques par mode (loi de simulation/regulation_g4.py, sans temps morts)
def duties(m):
    """Renvoie le mode et (dA, dB) : fraction du temps où le haut du bras A (resp. B) conduit."""
    if m < 0.74:
        return "abaisseur", min(m, 0.77), 1.0
    if m <= 1.05:
        e = min(0.75, 0.74 / m)
        return "mixte", min(0.77, e * m), e
    return "élévateur", 1.0, max(0.15, 1 / m)

def mode_ideal(m):
    if m < 0.74:
        return "abaisseur", m, 1.0
    if m <= 1.05:
        e = min(0.75, 0.74 / m)
        return "mixte", e * m, e
    return "élévateur", 1.0, 1 / m

def ripple_ideal(vin, vout, dA, dB, n=4000):
    """Ondulation crête à crête de courant de bobine, modèle idéal (pas de temps morts),
    temps de conduction des deux bras alignés au début de la période comme dans le firmware."""
    s = 0.0; imin = imax = 0.0; mean_err = 0.0
    for k in range(n):
        x = (k + 0.5) / n
        va = vin if x < dA else 0.0
        vb = vout if x < dB else 0.0
        mean_err += (va - vb) / n
        s += (va - vb) / (L * F) / n
        imin = min(imin, s); imax = max(imax, s)
    # s est la variation cumulée sur une période ; l'équilibre volt-seconde impose s(1) = 0
    return imax - imin, abs(mean_err)

sep("1. Rapport cyclique et ondulation (modèle idéal, sans temps morts)")
print("Relation volt-seconde : Vout/Vin = dA/dB, donc m = dA/dB")
for vin, vout, io in ((5, 3.3, 0.5), (12, 5, 0.8), (5, 20, 0.34), (20, 5, 1.0), (12, 18, 0.7), (20, 12, 1.0), (3.3, 5, 0.82), (9, 20, 0.68)):
    m = vout / vin
    mode, dA, dB = mode_ideal(m)
    dI, err = ripple_ideal(vin, vout, dA, dB)
    print(f"{vin:>5} V -> {vout:>5} V  m={m:5.3f}  {mode:10s} dA={dA:5.3f} dB={dB:5.3f}  "
          f"dI_pp={dI:5.3f} A  (vérif. volt-seconde {err:.1e})")

print("\nPire cas buck (m petit) : dI = Vin D (1-D) / (L f), maximum en D = 0,5")
for vin in (20,):
    dI_max = vin * 0.25 / (L * F)
    print(f"Vin = {vin} V, D = 0,5 : dI = {dI_max:.3f} A")
print("Ondulation pour d'autres bobines (20 V vers 5 V, D = 0,25) :")
for lx in (10e-6, 22e-6, 47e-6):
    print(f"  L = {lx*1e6:4.0f} µH : dI = {15*0.25/(lx*F):.3f} A")

# 2. Courant de bobine moyen, crête, comparaison avec docs/simulations.md (tableau du domaine d'emploi)
sep("2. Courant de crête dans la bobine (comparaison avec docs/simulations.md)")
DB_MIXTE = 0.66   # rapport d'utilisation du bras B à m = 1, valeur indiquée pour la simulation (à confirmer)
DOMAINE = [  # (Vin, Vout, Iout, rendement doc, crête doc)
    (3.3, 5, 0.82, 0.70, 1.9), (3.3, 9, 0.42, 0.69, 1.9), (3.3, 12, 0.32, 0.69, 1.9),
    (5, 9, 0.78, 0.79, 2.0), (5, 12, 0.59, 0.77, 2.1), (5, 20, 0.34, 0.77, 2.1),
    (9, 12, 1.0, 0.88, 1.8), (9, 20, 0.68, 0.85, 2.3), (12, 20, 0.94, 0.88, 2.3), (20, 20, 1.0, 0.88, 2.1)]
print(" Vin  Vout  Iout  m    mode        I_L moy  dI_pp  crête calc.  crête doc")
for vin, vout, io, eta, doc in DOMAINE:
    m = vout / vin
    mode, dA, dB = mode_ideal(m)
    dI, _ = ripple_ideal(vin, vout, dA, dB)
    # courant moyen de bobine : abaissage I_L = I_out ; élévation I_L = I_out m / rendement ; mixte I_L = I_out / dB
    if m < 0.74:
        il = io
    elif m > 1.05:
        il = io * m / eta
    else:
        il = io / DB_MIXTE
    pk = il + dI / 2
    print(f"{vin:4.1f} {vout:5.1f} {io:5.2f} {m:5.2f} {mode:10s} {il:7.2f} {dI:6.2f} {pk:9.2f} A {doc:9.1f} A")

# 3. Condensateurs : courant efficace et ondulation de tension
sep("3. Condensateurs : efficace et ondulation (trois cas)")
for vin, vout, io, eta in ((20, 5, 1.0, 0.86), (5, 20, 0.34, 0.77), (12, 18, 0.7, 0.9)):
    m = vout / vin
    mode, dA, dB = mode_ideal(m)
    dI, _ = ripple_ideal(vin, vout, dA, dB)
    if m < 1:
        # abaisseur : courant d'entrée pulsé, efficace I_out sqrt(D(1-D)) ; sortie : dI / (2 sqrt 3)
        D = dA
        irms_in = io * math.sqrt(D * (1 - D))
        irms_out = dI / (2 * math.sqrt(3))
        cout_v = dI / (8 * F * 220e-6) + ESR * dI
        print(f"{vin}->{vout} V, {io} A (abaisseur) : Icin_eff = {irms_in:.3f} A ; Icout_eff = {irms_out:.3f} A ; "
              f"ondulation sortie = {cout_v*1e3:.1f} mV crête à crête ({cout_v/vout*100:.2f} %)")
    else:
        # élévation : la bobine voit Vin pendant la conduction de Q304, soit D = 1 - dB = 1 - Vin/Vout
        D = 1 - dB
        irms_out = io * math.sqrt(D / (1 - D))
        il = io * m / eta
        ipk = il + dI / 2
        # le condensateur de sortie reçoit le courant de bobine complet pendant (1 - D) :
        # la chute dans l'ESR vaut ESR x courant de crête, et non ESR x ondulation
        cout_v = io * D / (F * 220e-6) + ESR * ipk
        print(f"{vin}->{vout} V, {io} A ({mode}) : Icout_eff = {irms_out:.3f} A ; crête bobine = {ipk:.2f} A ; ondulation sortie ≈ "
              f"{cout_v*1e3:.0f} mV crête à crête ({cout_v/vout*100:.2f} %)")

# 4. Pertes : conduction et temps morts (estimation)
sep("4. Pertes par conduction et par temps morts (20 V vers 5 V, 1 A, abaisseur)")
D = 5 / 20
R_P, R_N = 0.050, 0.035   # AO3401A < 50 mΩ sous 10 V ; AO3400A < 35 mΩ sous 4,5 V (valeurs de catalogue, notées dans composants.md)
p_top = D * 1.0 ** 2 * R_P
p_bot = (1 - D) * 1.0 ** 2 * R_N
print(f"Conduction haut (AO3401A) : {p_top:.4f} W ; bas (AO3400A) : {p_bot:.4f} W ; total {p_top+p_bot:.3f} W")
VF = 0.7   # hypothèse : chute d'une diode de corps, 0,7 V (ordre de grandeur, non sourcée)
for td in (0.5e-6, 1.3e-6):
    p_dt = VF * 1.0 * td * F
    print(f"Diode de corps pendant un temps mort total de {td*1e6:.1f} µs : {p_dt:.3f} W")
print("(La simulation donne 0,22 W pour Q301 à 1 A : simulation/donnees/rendement.csv.)")

# 5. Échauffement
sep("5. Échauffement des puces et du régulateur")
RTH_PUCE = 80.0    # K/W, valeur maximale de la fiche citée dans docs/simulations.md
for p in (0.19, 0.6):
    print(f"Puce, P = {p:.2f} W : hausse {p*RTH_PUCE:.1f} K au-dessus de la pastille ; à 25 °C de l'air + pastille, "
          f"minimum {25 + p*RTH_PUCE:.1f} °C avant le cuivre chaud")
RTH_REG = 55.0     # K/W, valeur utilisée dans docs/conception.md
for i in (0.255, 0.5):
    p = (5.25 - 3.3) * i
    print(f"LD39050, I = {i} A, Vin = 5,25 V : P = {p:.3f} W, hausse {p*RTH_REG:.1f} K")
print(f"LD39050, dissipation à 300 mA et 5 V : {(5-3.3)*0.3:.2f} W")

# 6. Fusible électronique
sep("6. Seuil du fusible électronique")
R_FUS = 0.2        # deux shunts de 100 mΩ en série (R341, R342)
for vbe, lab in ((0.6, "Vbe 0,6 V à 25 °C"), (0.6 - 0.002 * 35, "au courant réel du verrou, environ 60 µA")):
    print(f"Seuil ≈ Vbe / R = {vbe:.2f} V / {R_FUS} Ω = {vbe/R_FUS:.2f} A  ({lab})")
print(f"Dissipation d'un shunt à 1,85 A : {1.85**2 * 0.1:.3f} W ; deux : {2*1.85**2*0.1:.3f} W")
print(f"Chute à 1 A : 0,2 V (shunts) + 0,05 V (AO3401A) = {0.2 + 0.05:.2f} V")
print(f"Précharge : 20 k / (47 k + 20 k) = {20/67:.4f} ; tension VIN pour 0,6 V sur la base : {0.6/(20/67):.2f} V")

# 7. Diviseurs, ADC, shunt
sep("7. Diviseurs de mesure, résolution ADC, courant de bobine")
ratio = 10 / (68 + 10)
print(f"Diviseur 68 k / 10 k : gain {1/ratio:.2f} ; pleine échelle {VREF/ratio:.2f} V")
lsb_adc = VREF / ADC_N
print(f"Pas ADC : {lsb_adc*1e3:.3f} mV ; ramené à l'entrée : {lsb_adc/ratio*1e3:.2f} mV")
r_th = 68e3 * 10e3 / (68e3 + 10e3)
print(f"Constante de temps du filtre (220 pF) : {r_th*220e-12*1e6:.2f} µs")
print(f"Shunt : {R_SH*1e3:.0f} mΩ, gain {G_AMP:.0f} -> {R_SH*G_AMP:.2f} V/A")
for zero in (1.49, 2.9 * 39 / (39 + 39)):
    plus = (zero + 3 * R_SH * G_AMP) / VREF * ADC_CODE_MAX
    moins = (zero - 3 * R_SH * G_AMP) / VREF * ADC_CODE_MAX
    print(f"Zéro {zero:.3f} V : seuils ±3 A -> code {moins:.0f} et {plus:.0f}")
print(f"Plage : de {(VREF-1.49)/(R_SH*G_AMP):.2f} A à {-1.49/(R_SH*G_AMP):.2f} A (zéro à 1,49 V)")
print(f"Pas de courant : {lsb_adc/(R_SH*G_AMP)*1e3:.2f} mA par pas ADC")
print(f"Shunt à 2 A : {2**2*R_SH:.3f} W")
print(f"Zéro : pont chargé par 1 kΩ, gain 21 : {1.45/20.5*21:.3f} V (simulation : 1,49 V)")
print(f"Code du DAC pour 1 V de seuil : {ADC_CODE_MAX/(VREF*7.8):.2f}")
for v in (5.75, 22.0):
    print(f"COMP3 : seuil {v:.2f} V -> code {round(v*ADC_CODE_MAX/(VREF*7.8))}")

# 8. Filtres, anti-rebond, quartz
sep("8. Filtres et charges")
print(f"Anti-rebond 10 k x 100 nF : tau = {10e3*100e-9*1e3:.1f} ms ; front à 0,7 VDD en {-math.log(0.3)*1:.2f} tau = {-math.log(0.3)*1:.2f} ms")
print(f"Encodeur 10 k x 10 nF : tau = {10e3*10e-9*1e3:.2f} ms")
for c1, c2, stray in ((10e-12, 10e-12, 4e-12), (33e-12, 33e-12, 3.5e-12)):
    cl = c1 * c2 / (c1 + c2)
    print(f"Quartz : C1=C2={c1*1e12:.0f} pF -> série {cl*1e12:.1f} pF + pistes {stray*1e12:.1f} pF = {(cl+stray)*1e12:.1f} pF")
fc_bas = 1 / (2 * math.pi * 8 * 66e-6)
print(f"Coupure grave HP : 1/(2 pi 8 x 66 µF) = {fc_bas:.0f} Hz")
for lh in (0.8e-6, 2e-6):
    print(f"Ferrite {lh*1e6:.1f} µH + 10 nF : f0 = {1/(2*math.pi*math.sqrt(lh*10e-9))/1e3:.0f} kHz ; sqrt(L/C) = {math.sqrt(lh/10e-9):.1f} ohm")
print(f"Classe D : P max idéal (Vcc/2)^2/(2R) = {(3.3/2)**2/(2*8):.3f} W ; à m = 0,9 : {(0.9*3.3/2)**2/(2*8):.3f} W")
print(f"Sortie vide : constante tau = 10 k x 250 µF = {10e3*250e-6:.2f} s ; 20 V -> 2 V en {10e3*250e-6*math.log(10):.1f} s")

# 9. Bilan 3,3 V
sep("9. Bilan du 3,3 V (docs/conception.md)")
conso = {"G474 cœur": 42, "périphériques G474": 31, "analogique et broches": 20, "F103": 50,
         "haut-parleur": 41, "écran": 30, "flash": 25, "LED, rappels, micro, ampli": 16}
print("Total :", sum(conso.values()), "mA ; moitié du régulateur (500 mA) :", 500 / 2)

# 10. Commande de grille des transistors du bas
sep("10. Crête de courant de grille (broche comptée 40 Ω)")
for rg in (10, 35, 60, 125):
    print(f"R = {rg:4d} Ω : I = 3,3 / ({rg}+40) = {3.3/(rg+40)*1e3:5.1f} mA")

# 11. Seuil de surtension : relation seuil / sortie
sep("11. Surtension et marge de COMP3")
print(f"1,03 x consigne à 5 V : {1.03*5:.2f} V ; 1,15 x 5 V = {1.15*5:.2f} V, marge {1.15*5-5:.2f} V")
print(f"Décalage du comparateur 20 mV x 7,8 = {0.02*7.8*1e3:.0f} mV à la sortie")

# 12. Classe D : rapport au haut-parleur
sep("12. Haut-parleur")
print("Filtre passe-bas du haut-parleur : voir la section 7 ; ici, classe D seule.")
