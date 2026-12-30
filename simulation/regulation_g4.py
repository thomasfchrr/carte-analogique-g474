"""Sauts de tension d'entrée avec la régulation telle que le G474 la fera : une mesure et un calcul par période de 5 us, appliqués à la période suivante.
Pont simulé par pas de 50 ns avec temps morts, mesures sur 12 bits, changement de mode avec hystérésis, anticipation de l'entrée.
Retard : mesure ~1 us (3 conversions), calcul ~1 à 2 us à 170 MHz, puis attente de la période suivante. Variable : RETARD (nombre de périodes, 1 par défaut).
Courant : le shunt ne voit la bobine que quand un transistor du bas conduit. Si aucun créneau n'atteint FEN (1,3 us : établissement de l'ampli interne), le firmware garde un courant
calculé à partir des tensions et du rapport cyclique, recalé dès qu'une mesure est possible. MESURE=ideale donne l'ancien calcul, avec un courant toujours connu.
Bruit : 20 mA sur le courant (BRUIT, en A) ; aucun sur les tensions par défaut, BRUITV=4 en ajoute 22 mV. shortcut: source idéale derrière 0,45 ohm, bruit réel à mesurer sur la carte."""
import concurrent.futures as cf, csv, math, os, random, sys
DB = float(os.environ.get("DB", .15))   # élévateur : part minimale vers la sortie ; sous 0,2 Q303 reste ouvert, D313 conduit seule et Q304 tient jusqu'à 85 % de la période
T, NP = 5e-6, 100; DT = T/NP; L, CV, ESR, RS, TD = 22e-6, 220e-6, float(os.environ.get("ESR", .15)), .45, .1; TDB = .16   # TD : temps mort de 500 ns en part de période ; TDB : 800 ns après Q302
RET, IMAX, FI, FV = int(os.environ.get("RETARD", 1)), 2.0, 8000, float(os.environ.get("FV", 2200))
ESRE, CE, CS = float(os.environ.get("ESRE", .15)), float(os.environ.get("CE", CV)), float(os.environ.get("CS", CV))   # condensateurs réellement soudés : résistance interne et valeur côté entrée (E), valeur côté sortie (S) ; le firmware, lui, compte sur CV
PAUSE = os.environ.get("PAUSE", "1") == "1"   # 0 : ancien calcul, qui laisse la sortie s'échapper à vide
FEN, IDEAL, BRUIT, DECAL = float(os.environ.get("FEN", 1.3e-6))/T, os.environ.get("MESURE") == "ideale", float(os.environ.get("BRUIT", .02)), float(os.environ.get("DECAL", 0))   # BRUIT : écart type de la mesure de courant, en ampères ; DECAL : son décalage
LR = float(os.environ.get("LB", 22))*1e-6   # bobine réellement soudée ; le firmware, lui, compte sur L
KPI = 2*math.pi*FI*L; KII = KPI*2*math.pi*FI/8*T; KPV = 2*math.pi*FV*(CV+15e-6); KIV = KPV*2*math.pi*FV/6*T
adc = lambda v, k: round(v/k)*k; PAS = float(os.environ.get("PASV", 2.9*7.8/4096)); BRUITV = float(os.environ.get("BRUITV", 0))   # un pas de l'ADC, en volts à l'entrée ou à la sortie : 5,5 mV ; BRUITV : écart type du bruit des tensions, en pas
def cas(a, o={}):   # o (demarrage.py) : rampe de consigne en V/ms depuis v0, limite de l'alimentation en A, résistive, vmin d'arrêt sur l'entrée puis relance après ce délai en s, retrait de la surcharge en s, duree en s
    v1, v2, cons, io, front, io2 = (*a, a[3])[:6]; vin = v1; c1 = v1; but = cons; vo = c3 = cons = o.get("v0", but); il = io*max(1, cons/v1); iv = io*max(1, cons/v1); ii = 0.; f = [vin, vo]; mode = "mixte"; ordre = [(None, None)]*(RET); modes = []; hist = []; entree = []; im = None; pause = False; ie = il; vues = 0; alea = random.Random(1); d_ = None; ts = .012; N = int(o.get("duree", .03)/T); arret = False; reprise = sous = 0; base, debut = cons, int(.001/T)
    for n in range(N):
        # mesures (diviseurs 68k/10k : filtre de 2 us) puis calcul du firmware
        mv, mo, mi = *(adc(x+(alea.gauss(0, BRUITV*PAS) if BRUITV else 0), PAS) for x in f), adc(il, 2.9/4096/.2)
        if "injecte" in o and o["injecte"][0] == "tension":   # stabilite.py : petite sinusoïde ajoutée à la mesure
            y = f[1]; mo = adc(y+o["injecte"][2]*math.sin(2*math.pi*o["injecte"][1]*n*T), PAS); o["journal"].append((n*T, y, mo))
        if not IDEAL:
            if d_:   # courant attendu à la fin de la période écoulée, d'après les tensions mesurées
                a_, b_ = d_; ua = mv-.06*ie if a_ >= 1 else a_*(mv-.06*ie)-((TD+TDB)*.8+(1-a_-TD-TDB)*.04*ie); ub = mo+.06*ie if b_ >= 1 else b_*(mo+.06*ie)+2*TD*(mo+.4)+(1-b_-2*TD)*.04*ie
                ie += (ua-ub-.076*ie)*T/L
            if im is not None: ie += .5*(im-ie); vues += 1
            mi = ie
        if "injecte" in o and o["injecte"][0] == "courant":
            y = mi; mi += o["injecte"][2]*math.sin(2*math.pi*o["injecte"][1]*n*T); o["journal"].append((n*T, y, mi))
        sous = sous+1 if mv < o.get("vmin", 0) else 0
        if sous >= 10: reprise = n+int(o["relance"]/T)   # entrée trop basse 10 fois de suite, pour ignorer le bruit : tout ouvrir, attendre, puis remonter la consigne depuis la tension présente
        arret = n < reprise
        if arret: base, debut, iv = min(mo, but), n, 0.
        if o: cons = min(but, base+max(0, n-debut)*T*1e3*o.get("rampe", .5))
        pause = arret or PAUSE and mo > max(cons*(1.01 if pause else 1.03), .1)   # sortie trop haute : quatre transistors ouverts, quoi que dise la boucle de courant ; sans cela elle s'échappe à vide
        if pause:
            ie = max(0, ie-(mo+1.2)*T/L); ii = 0.
        ev = cons-mo; ref = min(IMAX, max(-.2, KPV*ev*max(1, cons/max(1, mv))+iv))
        if not ((ref >= IMAX and ev > 0) or (ref <= -.2 and ev < 0)): iv += KIV*ev
        ei = ref-mi; u = KPI*ei+ii
        if abs(u) < 6: ii += KII*ei
        m = max(.02, (mo+u)/max(1, mv))
        if "gele" in o and n*T > o["gele"]: pass   # stabilite.py : mode figé pendant la mesure
        elif mode == "abaisseur" and m > .76 or mode == "élévateur" and m < 1.03: mode = "mixte"
        elif mode == "mixte" and m < .72: mode = "abaisseur"
        elif mode == "mixte" and m > 1.07: mode = "élévateur"
        if mode == "abaisseur": d = (min(m, .77), 1)
        elif mode == "élévateur": d = (1, min(.97, max(DB, 1/m))-2*TD)
        else: e = min(.75, .74/m); d = (min(.77, e*m), e-2*TD)   # les temps morts prolongent la conduite du bras B
        ordre.append(None if pause else d); d = ordre.pop(0); off = d is None; modes.append(mode)
        if d == (None, None): d = (min(m, .77), 1) if m < 1 else (1, min(.97, max(DB, 1/m))-2*TD)
        da, db = d or (0, 0); d_ = d; wa, wb = (0 if da >= 1 else 1-da-TD-TDB), (0 if db >= 1 else 1-db-2*TD); xm = None if max(wa, wb) < FEN else 1-TDB-.02 if wa >= FEN else 1-TD-.02; im = None
        for k in range(NP):
            if xm and k == int(xm*NP): im = adc(il+DECAL+alea.gauss(0, BRUIT), 2.9/4096/.2)
            t = n*T+k*DT; x = (k+.5)/NP; vs = v1 if t < ts else v1+(v2-v1)*min(1, (t-ts)/front); charge = (io if t < ts or t > o.get("retrait", 9) else io2)*(vo/but if o.get('resistive') else min(1, max(0, vo)))
            ha = da >= 1 or x < da; ba = not off and da < 1 and da+TD < x < 1-TDB; hb = db >= 1 or x < db; bb = not off and db < 1 and db+TD < x < 1-TD
            sa = vin-.06*il if ha else -.04*il if ba else (-.8 if il > 0 else vin+.8); sb = vo+.06*il if hb else .04*il if bb else (vo+.4 if il > 0 else -.8)
            fa, fb = not (ha or ba), not (hb or bb)   # bras sans transistor passant : à courant nul ses diodes ne conduisent plus, il suit l'autre côté
            if il == 0 and fa and fb: sa = sb
            elif il == 0 and fa: sa = min(max(sb, -.8), vin+.8)
            elif il == 0 and fb: sb = min(max(sa, -.8), vo+.4)
            iin = il if ha or (not ba and il < 0) else 0; iout = il if hb or (not bb and il > 0) else 0
            avant = il; il += (sa-sb-.076*il)*DT/LR
            if (fa or fb) and avant*il < 0: il = 0.
            isrc = min(o.get("limite", 99), max(0, (vs-vin)/RS)); ic = (vin-c1)/ESRE; c1 += ic*DT/CE; vin += (isrc-iin-ic)*DT/12e-6
            ic = (vo-c3)/ESR; c3 += ic*DT/CS; vo += (iout-charge-ic)*DT/15e-6
            f[0] += (vin-f[0])*DT/2e-6; f[1] += (vo-f[1])*DT/2e-6
        hist.append((n*T, f[1], il)); entree.append(vin)
    if o: return a, hist, entree, modes
    av = [v for t, v, _ in hist if .009 < t < ts]; ap = [(t, v) for t, v, _ in hist if t >= ts]; fin = [v for t, v in ap if t > .027]; moy = sum(fin)/len(fin); vm = sum(av)/len(av)
    bande = max(.01*cons, (max(fin)-min(fin))/2+.002*cons); ret = max([t-ts for t, v in ap if abs(v-moy) > bande] or [0])
    return a, dict(avant=vm, haut=max(v for _, v in ap)-cons, bas=min(v for _, v in ap)-cons, retour=ret, fin=moy, osc=max(fin)-min(fin), il=max(i for t, _, i in hist if t > ts), vues=vues/N, trace=[(t, v, i) for t, v, i in hist if ts-.001 < t < ts+.008], modes=" -> ".join(m for i, m in enumerate(modes[int(.009/T):]) if i == 0 or m != modes[int(.009/T)+i-1]) if sum(x != y for x, y in zip(modes[int(.009/T):], modes[int(.009/T)+1:])) < 6 else "va-et-vient")
VIDE = .0005
CAS = [(3.3, 5, 5, .3, 1e-5), (3.3, 5, 5, .3, 1e-3), (5, 3.3, 5, .3, 1e-5), (3.3, 5, 5, .03, 1e-5), (3.3, 12, 5, .3, 1e-5), (5, 12, 5, 1, 1e-5), (12, 5, 5, .8, 1e-5), (12, 20, 5, 1, 1e-5), (12, 20, 12, .8, 1e-5), (20, 12, 12, .8, 1e-5), (12, 5, 20, .2, 1e-5), (5, 12, 20, .2, 1e-5),
       (12, 20, 5, VIDE, 1e-5), (3.3, 5, 5, VIDE, 1e-5), (12, 20, 12, VIDE, 1e-5), (5, 12, 20, VIDE, 1e-5),   # sortie sans charge
       (12, 12, 5, 1, 1e-5, VIDE), (12, 12, 12, .8, 1e-5, VIDE), (5, 5, 20, .3, 1e-5, VIDE), (12, 12, 5, VIDE, 1e-5, 1), (12, 12, 12, VIDE, 1e-5, .8), (5, 5, 20, VIDE, 1e-5, .3)]   # charge débranchée, puis branchée
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); ok = True
    D = os.path.dirname(os.path.abspath(__file__))+"/donnees/"; os.makedirs(D, exist_ok=True); g = csv.writer(open(D+("regulation.csv" if PAUSE else "regulation_sans_pause.csv"), "w", newline="", encoding="utf-8")); g.writerow(["cas", "t_ms", "sortie_v", "bobine_a"])
    with cf.ProcessPoolExecutor(5) as e:
        for (v1, v2, c, io, fr, *x), r in e.map(cas, CAS):
            io2 = (x or [io])[0]; I = lambda i: "à vide" if i == VIDE else f"{i:g} A"; q = I(io)+(f" puis {I(io2)}" if x else ""); bon = abs(r["fin"]/c-1) < (.035 if io2 == VIDE else .01) and r["osc"] < .03*c and max(r["haut"], -r["bas"]) < .1*c; ok &= bon; [g.writerow([f"{v1:g} à {v2:g} V, sortie {c:g} V {q}", "%.3f" % ((t-.012)*1e3), "%.3f" % v, "%.2f" % i]) for t, v, i in r["trace"]]
            print(f"entrée {v1:>4} -> {v2:>4} V en {fr*1e3:g} ms, sortie {c} V {q} : écart {r['haut']*1e3:+4.0f} / {r['bas']*1e3:+4.0f} mV ({max(r['haut'], -r['bas'])/c*100:.1f} %), stable à 1 % en {r['retour']*1e3:.1f} ms, finit à {r['fin']:.2f} V, ondulation {r['osc']*1e3:.0f} mV, bobine {r['il']:.1f} A, courant mesuré {r['vues']*100:.0f} % du temps, {r['modes']} {'ok' if bon else 'À REVOIR'}", flush=True)
    print("tout est bon" if ok else "À REVOIR"); raise SystemExit(not ok)
