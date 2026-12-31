"""Trace les courbes de docs/figures à partir de simulation/donnees (Python système : matplotlib, numpy). Usage : figures.py [nom …]"""
import csv, locale, os, sys
locale.setlocale(locale.LC_NUMERIC, "fr_FR.UTF-8")   # virgule décimale sur les axes
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, numpy as np
sys.stdout.reconfigure(encoding="utf-8"); ICI = os.path.dirname(os.path.abspath(__file__)); D, F = ICI+"/donnees/", ICI+"/../docs/figures/"; os.makedirs(F, exist_ok=True)
C = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]; ENCRE, GRIS, GRILLE = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"axes.formatter.use_locale": True, "font.family": "Segoe UI", "font.size": 10, "axes.edgecolor": "#bbbbbb", "axes.labelcolor": GRIS, "xtick.color": GRIS, "ytick.color": GRIS, "text.color": ENCRE, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRILLE, "grid.linewidth": .8, "axes.axisbelow": True, "axes.titlelocation": "left", "axes.titlesize": 12, "axes.titleweight": "bold", "axes.titlepad": 26, "legend.frameon": False, "savefig.dpi": 160, "savefig.bbox": "tight", "lines.linewidth": 2, "figure.facecolor": "white"})
lire = lambda f: list(csv.DictReader(open(D+f, encoding="utf-8")))
def titre(ax, t, st): ax.set_title(t); ax.text(0, 1.02, st, transform=ax.transAxes, color=GRIS, va="bottom", fontsize=9.5)
def garde(fig, nom): fig.savefig(F+nom+".png"); plt.close(fig); print("figure", nom)
fr = lambda x: ("%g" % x).replace(".", ",")
def rendement():
    R, P = lire("rendement.csv"), [(5, 3.3), (12, 5), (20, 5), (12, 12), (12, 18), (5, 20)]; courbes = {}
    for r in R: courbes.setdefault((float(r["entree_v"]), float(r["sortie_v"])), []).append((float(r["courant_obtenu_a"]), float(r["rendement_pct"])))   # courant réellement simulé, pas celui demandé
    limite = {(float(r["entree_v"]), float(r["sortie_v"])): float(r["courant_a"]) for r in lire("limites.csv") if float(r["courant_a"]) < .95}
    haut, usb = ([e for (v, _), c in courbes.items() if test(v) for i, e in c if i > seuil] for test, seuil in ((lambda v: v >= 9, .73), (lambda v: v == 5, .09)))
    fig, axs = plt.subplots(2, 3, figsize=(10, 6), sharex=True, sharey=True); fig.subplots_adjust(hspace=.45, top=.84)
    for ax, (v, o) in zip(axs.flat, P):
        for c in courbes.values(): ax.plot(*zip(*c), color="#d9d9d9", lw=1.2, zorder=1)
        p = courbes[v, o]; ax.plot(*zip(*p), color=C[0], marker="o", ms=4, zorder=3); m = max(p, key=lambda x: x[1]); ax.annotate(f"{m[1]:.0f} %", m, (0, 7), textcoords="offset points", ha="center", fontweight="bold")
        if (v, o) in limite: x = limite[v, o]; ax.axvspan(x, 1.05, color="#f3f3f3", zorder=0); ax.axvline(x, color=GRIS, lw=1.2, ls=(0, (4, 3))); ax.text(x+.03, 43, f"au-delà de {x:.2f} A,\nl'entrée dépasse 1,8 A :\nle fusible peut couper".replace(".", ","), color=GRIS, fontsize=9, va="bottom", bbox=dict(facecolor="#f3f3f3", edgecolor="none", pad=1), zorder=4)
        ax.set_ylim(40, 100); ax.set_xlim(0, 1.05); ax.text(0, 1.03, f"{fr(v)} V vers {fr(o)} V", transform=ax.transAxes, fontweight="bold", fontsize=10.5)
    for ax in axs[1]: ax.set_xlabel("courant de sortie (A)")
    for ax in axs[:, 0]: ax.set_ylabel("rendement (%)")
    fig.text(.125, .955, f"De {min(haut):.0f} à {max(haut):.0f} % à partir de 9 V et de 0,75 A, de {min(usb):.0f} à {max(usb):.0f} % avec 5 V en entrée", fontsize=13, fontweight="bold"); fig.text(.125, .918, "Rendement simulé d'une borne à l'autre, fusible électronique compris ; en gris, les autres conversions. Pertes fer de la bobine non comptées.", color=GRIS, fontsize=9.5)
    garde(fig, "rendement")
def pertes():
    R = lire("rendement.csv"); L = [(20, 5, 1.), (12, 5, 1.), (12, 12, .75), (12, 18, .75), (18, 20, .75), (5, 20, .2)]; fig, ax = plt.subplots(figsize=(9, 4)); y = np.arange(len(L)); g = np.zeros(len(L))
    pris = [next((r for r in R if (float(r["entree_v"]), float(r["sortie_v"]), float(r["courant_a"])) == l), None) for l in L]
    for k, n, c in (("haut_a_w", "haut A (Q301)", C[0]), ("bas_a_w", "bas A (Q302)", C[1]), ("haut_b_w", "haut B (Q303, D313)", C[2]), ("bas_b_w", "bas B (Q304)", C[3]), ("entree_w", "entrée (Q306, Q307, 2 shunts)", "#b5b5b5")):
        w = np.array([max(0, float(r[k]))*1e3 if r else 0 for r in pris]); ax.barh(y, w, left=g, color=c, label=n, height=.55, edgecolor="white", linewidth=2); g += w
    for i, t in enumerate(g): ax.text(t+8, i, f"{t:.0f} mW", va="center")
    ax.set_yticks(y, [f"{fr(v)} V vers {fr(o)} V, {fr(i)} A" for v, o, i in L]); ax.tick_params(axis="y", colors=ENCRE, length=0); ax.invert_yaxis(); ax.grid(axis="y", visible=False); ax.set_xlabel("puissance perdue (mW)"); ax.set_xlim(0, g.max()*1.15)
    titre(ax, "En élévateur, le circuit d'entrée perd plus de la moitié de ce que perdent les transistors", "Pertes simulées ; celles de l'entrée se partagent entre quatre composants. Un SOT-23 posé sur du cuivre évacue environ 1 W à 25 °C"); ax.legend(ncols=3, loc="upper center", bbox_to_anchor=(.45, -.16)); garde(fig, "pertes")
def ondes():
    fig, axs = plt.subplots(3, 3, figsize=(11, 6.4), sharex=True, sharey="row"); fig.subplots_adjust(hspace=.18, wspace=.1, top=.83)
    for j, (f, t) in enumerate((("12_5", "Abaisseur, 12 V vers 5 V, 1 A"), ("12_12", "Mixte, 12 V vers 12 V, 0,8 A"), ("12_18", "Élévateur, 12 V vers 18 V, 0,7 A"))):
        d = np.genfromtxt(D+f"ondes_{f}.csv", delimiter=",", names=True); axs[0, j].text(0, 1.06, t, transform=axs[0, j].transAxes, fontweight="bold")
        for i, (k, c) in enumerate((("swa_v", C[0]), ("swb_v", C[1]), ("bobine_a", C[2]))): axs[i, j].plot(d["t_us"], d[k], color=c, lw=1.6)
        axs[2, j].set_xlabel("temps (µs)")
    for i, t in enumerate(("nœud A (V)", "nœud B (V)", "bobine (A)")): axs[i, 0].set_ylabel(t)
    axs[2, 0].set_ylim(0); fig.text(.125, .95, "Un seul montage, trois modes de découpage", fontsize=13, fontweight="bold"); fig.text(.125, .91, "Deux périodes de 5 µs simulées au transistor près, inductances de piste comprises", color=GRIS, fontsize=9.5); garde(fig, "formes_ondes")
def couches():
    fig, axs = plt.subplots(1, 4, figsize=(11, 3)); fig.subplots_adjust(wspace=.45, top=.7)
    for ax, (t, a, b, u) in zip(axs, (("Pistes sensibles avec un plan en face", 96, 84, " %"), ("Diaphonie à 0,6 mm d'écart (estimée)", 11, 86, " %"), ("Vias", 413, 555, ""), ("Prix de 5 cartes nues", 7.48, 3.74, " €"))):
        q = ax.bar((0, 1), (a, b), color=(C[0], "#b5b5b5"), width=.55); ax.set_xticks((0, 1), ("4 couches", "2 couches")); ax.tick_params(axis="x", colors=ENCRE, length=0); ax.set_yticks([]); ax.grid(False); ax.spines["left"].set_visible(False); ax.set_ylim(0, max(a, b)*1.15)
        for x, v in zip((0, 1), (a, b)): ax.text(x, v, fr(v)+u, ha="center", va="bottom", fontweight="bold")
        ax.text(0, 1.06, "\n".join(__import__("textwrap").wrap(t, 24)), transform=ax.transAxes, color=GRIS, fontsize=9.5, va="bottom")
    fig.text(.125, .97, "Le 2 couches marche, mais le 4 couches protège les mesures pour 3,74 € de plus", fontsize=13, fontweight="bold"); fig.text(.125, -.03, "Étude faite sur la version 0.4, routée en entier des deux façons ; prix relevés le 29/12/2026", color=GRIS, fontsize=9.5); garde(fig, "couches")
def thermique():
    fig, axs = plt.subplots(2, 2, figsize=(10, 8.2)); fig.subplots_adjust(hspace=.16, wspace=.04, top=.87, right=.9); d = [np.load(D+f"_therm_{i}.npz") for i in range(4)]; h = max(np.nanmax(q["T"][0]) for q in d)
    for ax, q in zip(axs.flat, d):
        T = q["T"][0]; im = ax.pcolormesh(q["x"], q["y"], T, cmap=matplotlib.colors.LinearSegmentedColormap.from_list("t", ("#fff7f0", "#f9c39f", "#f47230", "#9c3a08", "#4a1500")), vmin=25, vmax=h, shading="nearest", rasterized=True)
        ax.add_collection(matplotlib.collections.PatchCollection([plt.Rectangle((a, b), c-a, e-b) for a, b, c, e in q["pads"]], facecolor="none", edgecolor="#19191966", linewidth=.35)); ax.set_aspect("equal"); ax.set_xlim(0, 100); ax.set_ylim(74, 0); ax.axis("off")
        k = np.nanargmax(T); X, Y = q["x"][k % len(q["x"])], q["y"][k//len(q["x"])]; ax.annotate(f"{np.nanmax(T):.0f} °C", (X, Y), (X+9, Y+17), fontweight="bold", arrowprops=dict(arrowstyle="-", color=ENCRE, lw=.8)); ax.text(0, -1.2, str(q["cas"]).replace(".", ","), fontweight="bold"); ax.text(100, -1.2, f"puce la plus chaude : {q['pire']}, {float(q['jonction']):.0f} °C", ha="right", color=GRIS, fontsize=9)
    cb = fig.colorbar(im, cax=fig.add_axes((.92, .25, .013, .45))); cb.outline.set_visible(False); cb.set_label("cuivre du dessus (°C)")
    fig.text(.125, .955, f"Le cuivre reste sous {np.ceil(h/5)*5:.0f} °C, même de 5 V vers 20 V", fontsize=13, fontweight="bold"); fig.text(.125, .922, "Air immobile à 25 °C, carte seule, régime établi", color=GRIS, fontsize=9.5); garde(fig, "thermique")
def rebonds():
    R = lire("anti_rebond.csv"); fig, ax = plt.subplots(figsize=(8, 2.6)); v = [float(r["fronts_max"]) for r in R]; y = np.arange(len(R)); ax.barh(y, v, color=[C[0] if x == 2 else "#b5b5b5" for x in v], height=.5); [ax.text(x+.6, i, "%g" % x, va="center", fontweight="bold") for i, x in enumerate(v)]
    ax.set_yticks(y, [r["montage"] for r in R]); ax.tick_params(axis="y", colors=ENCRE, length=0); ax.invert_yaxis(); ax.grid(axis="y", visible=False); ax.set_xlabel("fronts vus par le G474 pour un appui (pire de 20 essais)"); titre(ax, "Avec 100 nF, un appui donne exactement deux fronts", "Rebonds de contact simulés pendant 5 ms ; deux fronts attendus : appui et relâchement"); garde(fig, "anti_rebond")
def fusible():
    d = [np.genfromtxt(D+f"ondes_fusible_{k}.csv", delimiter=",", names=True) for k in ("branchement", "court", "rampe")]; fig, axs = plt.subplots(2, 3, figsize=(11, 5.2)); fig.subplots_adjust(hspace=.18, wspace=.28, top=.8)
    for j, (x, t, k, u) in enumerate(((d[0], "Branchement sur 20 V", 1, "ms"), (d[1], "Court-circuit franc", 1e3, "µs"), (d[2], "Courant qui monte de 50 A/s", 1, "ms"))):
        i = (x["entree_v"]-x["shunt_v"])/.2   # deux shunts R100
        axs[0, j].plot(x["t_ms"]*k, x["entree_v"], color="#bbbbbb", lw=1.6); axs[0, j].plot(x["t_ms"]*k, x["sortie_v"], color=C[0], lw=1.8); axs[1, j].plot(x["t_ms"]*k, i, color=C[1], lw=1.8); axs[1, j].set_xlabel(f"temps ({u})"); axs[0, j].text(0, 1.05, t, transform=axs[0, j].transAxes, fontweight="bold"); axs[0, j].set_xticklabels([]); axs[0, j].set_ylim(0, 23)
        m = np.argmax(i); axs[1, j].annotate(f"{i[m]:.1f} A".replace(".", ","), (x["t_ms"][m]*k, i[m]), (6, -2), textcoords="offset points", fontweight="bold")
    [a.set_xlim(-10, 400) for a in axs[:, 0]]; axs[0, 0].set_ylabel("tension (V)"); axs[1, 0].set_ylabel("courant (A)"); axs[0, 0].text(8, 20.6, "entrée", color=GRIS, ha="left", va="bottom", fontsize=9); axs[0, 0].text(165, 16.5, "après le fusible", fontsize=9)
    fig.text(.125, .94, "Le fusible électronique coupe seul et reste coupé", fontsize=13, fontweight="bold"); fig.text(.125, .895, "Simulé à 25 °C, transistors typiques", color=GRIS, fontsize=9.5); garde(fig, "fusible")
def usb():
    fig, axs = plt.subplots(1, 2, figsize=(11, 3.9), sharey=True); fig.subplots_adjust(wspace=.08, top=.76)
    for ax, f, t in ((axs[0], "branche", "On branche la prise B"), (axs[1], "debranche", "On débranche la prise A")):
        d = np.genfromtxt(D+f"ondes_usb_{f}.csv", delimiter=",", names=True)
        for k, n, c, w in (("prise_a_v", "prise A", C[1], 1.4), ("prise_b_v", "prise B", C[3], 1.4), ("cinq_v", "5 V de la carte", C[0], 1.8), ("trois_v", "3,3 V", C[2], 1.8)): ax.plot(d["t_ms"], d[k], color=c, lw=w, label=n)
        ax.text(0, 1.04, t, transform=ax.transAxes, fontweight="bold"); ax.set_xlabel("temps (ms)"); ax.set_ylim(-.2, 6.6); m = d["trois_v"].min(); ax.annotate(f"minimum {m:.2f} V".replace(".", ","), (44, m), (0, -13), textcoords="offset points", ha="right", fontsize=9)
    axs[0].set_ylabel("tension (V)"); axs[1].legend(ncols=1, loc="upper right", fontsize=9, bbox_to_anchor=(1, .4))
    fig.text(.125, .93, "Brancher ou débrancher une prise ne touche pas au 3,3 V", fontsize=13, fontweight="bold"); fig.text(.125, .875, "Deux prises à 5 V, câble de 1 m, trois rebonds de contact, 0,35 A consommés", color=GRIS, fontsize=9.5); garde(fig, "usb")
def regulation():
    R = lire("regulation.csv"); fig, axs = plt.subplots(2, 2, figsize=(10, 5.4), sharex=True, sharey=True); fig.subplots_adjust(hspace=.32, wspace=.08, top=.8)
    for ax, (n, c) in zip(axs.flat, (("3.3 à 12 V, sortie 5 V 0.3 A", 5), ("5 à 12 V, sortie 5 V 1 A", 5), ("12 à 5 V, sortie 5 V 0.8 A", 5), ("12 à 20 V, sortie 12 V 0.8 A", 12))):
        d = [(float(r["t_ms"]), (float(r["sortie_v"])/c-1)*100) for r in R if r["cas"] == n]; assert d, n; ax.axhspan(-5, 5, color="#f3f3f3", zorder=0); ax.plot(*zip(*d), color=C[0], lw=1.4); ax.set_ylim(-6, 6); ax.set_xlim(-1, 8)
        ax.text(0, 1.04, "Entrée de "+n.replace(".", ",").replace(" 0,", ", 0,").replace(" 1 A", ", 1 A"), transform=ax.transAxes, fontweight="bold"); m = max(d, key=lambda x: abs(x[1])); ax.annotate(f"{m[1]:+.1f} %".replace(".", ","), m, (4, 9 if m[1] > 0 else -11), textcoords="offset points", va="center", fontweight="bold")
    for ax in axs[1]: ax.set_xlabel("temps après le saut (ms)")
    for ax in axs[:, 0]: ax.set_ylabel("écart de la sortie (%)")
    fig.text(.125, .95, "La sortie reste à moins de 4 % de la consigne quand l'entrée saute", fontsize=13, fontweight="bold"); fig.text(.125, .905, "Entrée changée en 10 µs ; calcul du G474 simulé période par période, avec son retard et une mesure de courant intermittente. Bande grise : ±5 %", color=GRIS, fontsize=9.5); garde(fig, "regulation")
def court():
    d = [r for r in lire("court_circuit.csv")]; fig, ax = plt.subplots(figsize=(8.4, 4)); fig.subplots_adjust(top=.82)
    for n, c, t in (("aucune", C[1], "aucune alarme : {:.0f} A"), ("courant seul", C[0], "alarme de courant : {:.0f} A"), ("courant et tension", C[2], "courant et tension : {:.0f} A")):
        p = [(float(r["t_us"]), float(r["bobine_a"])) for r in d if n in r["cas"]]; ax.plot(*zip(*p), color=c, lw=2, label=t.format(max(i for _, i in p)))
    ax.legend(loc="lower right", bbox_to_anchor=(1, .1), frameon=False)
    ax.set_xlim(-10, 100); ax.set_ylim(0, 52); ax.set_xlabel("temps après le court-circuit (µs)"); ax.set_ylabel("courant dans la bobine (A)")
    titre(ax, "Les alarmes coupent un court-circuit avant que la bobine s'emballe", "18 V vers 20 V, 0,7 A : le cas le plus dur pour l'alarme de courant seule. Q301 est donné pour 27 A en impulsion"); garde(fig, "court_circuit")
def condensateurs():
    L = lire("condensateurs_trace.csv"); fig, ax = plt.subplots(figsize=(9, 4)); fig.subplots_adjust(top=.84); ax.axhspan(4.5, 5.5, color="#f2f2f2", zorder=0); ax.text(4.05, 5.5, "± 10 %", color=GRIS, fontsize=9, va="center")
    for n, t, c, w in (("Sortie oubliée", "oublié", C[1], 1.2), ("Sortie 220 µF, 2 Ω (sec)", "sec, 2 Ω", C[2], 1.6), ("Prévu : 220 µF, 0,15 Ω", "prévu, 0,15 Ω", C[0], 2)):
        d = np.array([(float(r["t_ms"]), float(r["sortie_v"])) for r in L if r["condensateurs"] == n and float(r["t_ms"]) <= 4]); ax.plot(*d.T, color=c, lw=w, label=t); print(n, d[:, 1].min(), d[:, 1].max())
    ax.set_xlim(-1, 4); ax.set_xlabel("temps après le saut (ms)"); ax.set_ylabel("tension de sortie (V)"); ax.legend(title="C364", ncols=3, frameon=False, loc="lower center", bbox_to_anchor=(.5, -.36))
    titre(ax, "Un condensateur de sortie sec ou oublié fait osciller la sortie", "L'entrée saute de 12 à 5 V, sortie réglée à 5 V et chargée à 0,8 A"); garde(fig, "condensateurs")
def a_vide():
    fig, ax = plt.subplots(figsize=(9, 4)); fig.subplots_adjust(top=.84, right=.8)
    for f, t, c in (("regulation_sans_pause.csv", "sans la règle", C[1]), ("regulation.csv", "avec la règle", C[0])):
        d = np.array([(float(r["t_ms"]), float(r["sortie_v"])) for r in lire(f) if r["cas"] == "12 à 12 V, sortie 5 V 1 A puis à vide"]); ax.plot(*d.T, color=c, lw=2); ax.text(d[-1, 0]+.15, d[-1, 1], f"{t}\n{d[-1, 1]:.1f} V".replace(".", ","), va="center", fontweight="bold"); print(f, d[:, 1].max())
    ax.set_xlim(-1, 8); ax.set_ylim(0, 13); ax.set_xlabel("temps après le débranchement (ms)"); ax.set_ylabel("tension de sortie (V)")
    titre(ax, "Sans règle de pause, débrancher la charge laisse la sortie s'échapper", "Entrée 12 V, sortie réglée à 5 V ; la charge de 1 A est retirée à l'instant 0"); garde(fig, "a_vide")
def domaine():
    from matplotlib.colors import LinearSegmentedColormap
    v, o = np.meshgrid(np.linspace(3.3, 20, 300), np.linspace(1.8, 20, 300)); i = np.minimum(1, np.interp(v, [3.3, 5, 9, 12, 20], [.68, .77, .86, .88, .88])*v*1.8/o); R = lire("limites.csv"); fig, ax = plt.subplots(figsize=(7.6, 5.6)); fig.subplots_adjust(top=.84)
    m = ax.pcolormesh(v, o, i, cmap=LinearSegmentedColormap.from_list("b", ["#e8f1fc", "#9cc4f0", "#257de0"]), vmin=.2, vmax=1, shading="auto", rasterized=True); c = ax.contour(v, o, i, levels=[.3, .4, .5, .6, .8, .999], colors="white", linewidths=1.2); ax.clabel(c, fmt=lambda x: "1 A" if x > .99 else f"{x:.1f} A".replace(".", ","), fontsize=9, colors=ENCRE)
    ax.scatter([float(r["entree_v"]) for r in R], [float(r["sortie_v"]) for r in R], s=46, color="white", edgecolor=ENCRE, zorder=4, clip_on=False, label="points simulés au transistor près"); ax.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="none")
    ax.set_xlabel("tension d'entrée (V)"); ax.set_ylabel("tension de sortie (V)"); ax.set_xlim(3.3, 20); ax.set_ylim(1.8, 20); ax.grid(False); ax.set_xticks([3.3, 5, 9, 12, 15, 20], ["3,3", "5", "9", "12", "15", "20"]); ax.set_yticks([1.8, 5, 9, 12, 15, 20], ["1,8", "5", "9", "12", "15", "20"]); [s_.set_visible(False) for s_ in ax.spines.values()]
    fig.text(.125, .94, "1 A partout en abaisseur, moins quand on élève la tension", fontsize=13, fontweight="bold"); fig.text(.125, .895, "Courant de sortie permis : 1,8 A à l'entrée, soit 0,3 A sous le seuil le plus bas du fusible", color=GRIS, fontsize=9.5); garde(fig, "domaine")
def audio():
    L = [("sans filtre", (304, 81, 7), "#b5b5b5"), ("10 nF seul", (970, 6, 5), C[1]), ("10 nF et 10 Ω (retenu)", (283, 31, 4), C[0])]; fig, axs = plt.subplots(1, 3, figsize=(10, 3.1)); fig.subplots_adjust(top=.66, wspace=.25)
    for j, (ax, t) in enumerate(zip(axs, ("1 à 5 MHz", "5 à 20 MHz", "30 à 60 MHz"))):
        v = [l[1][j] for l in L]; ax.barh(range(3), v, color=[l[2] for l in L], height=.55); ax.invert_yaxis(); ax.set_xlim(0, max(v)*1.22); ax.grid(False); ax.set_xticks([]); ax.spines["bottom"].set_visible(False); ax.text(0, 1.04, t, transform=ax.transAxes, fontweight="bold")
        ax.set_yticks(range(3), [l[0] for l in L] if j == 0 else [""]*3); ax.tick_params(axis="y", length=0, colors=ENCRE); [ax.text(w+max(v)*.02, k, f"{w} mV", va="center") for k, w in enumerate(v)]
    fig.text(.02, .93, "Un condensateur seul aurait triplé les parasites vers 1 à 5 MHz", fontsize=13, fontweight="bold"); fig.text(.02, .85, "Tension parasite envoyée dans les fils du haut-parleur, par bande de fréquence (simulation/filtre_hp.py)", color=GRIS, fontsize=9.5); garde(fig, "filtre_audio")
def emballement():
    R = lire("emballement.csv"); fig, axs = plt.subplots(1, 3, figsize=(10, 3.9), sharey=True); fig.subplots_adjust(top=.72, wspace=.1, bottom=.15); t = np.array([25, 150])
    for ax, (v, o, i) in zip(axs, (("20", "5", "1"), ("20", "12", "1"), ("18", "20", "0.7"))):
        ax.plot(t, (t-25)/125, color="#8a8a8a", lw=1.5, ls=(0, (4, 3)))
        for m, c in (("100 nF et BAT54WS", C[1]), ("0 ohm", C[0])): ax.plot(*zip(*[(float(r["puce_c"]), float(r["pire_transistor_w"])) for r in R if r["seuils"] == "bas" and (r["montage"], r["entree_v"], r["sortie_v"], r["courant_a"]) == (m, v, o, i)]), color=c, marker="o", ms=5)
        ax.text(0, 1.03, f"{fr(float(v))} V vers {fr(float(o))} V, {fr(float(i))} A", transform=ax.transAxes, fontweight="bold", fontsize=10.5); ax.set_ylim(0, 2); ax.set_xlabel("température de la puce (°C)")
    axs[0].set_ylabel("pertes du transistor (W)"); fig.legend(handles=[plt.Line2D([], [], color=C[1], marker="o", ms=5, label="chaleur produite, version 1.0"), plt.Line2D([], [], color=C[0], marker="o", ms=5, label="chaleur produite, depuis la version 1.1"), plt.Line2D([], [], color="#8a8a8a", ls=(0, (4, 3)), label="chaleur évacuée, air à 25 °C")], loc="upper left", bbox_to_anchor=(.118, .87), ncol=3, frameon=False, fontsize=9.5)
    fig.text(.125, .945, "La version 1.1 trouve un équilibre, la 1.0 s'emballait", fontsize=13, fontweight="bold"); fig.text(.125, .885, "Transistors au seuil le plus bas de la fiche. La température se stabilise là où les courbes croisent la ligne grise", color=GRIS, fontsize=9.5); garde(fig, "emballement")
def stabilite():
    R = [r for r in lire("stabilite.csv") if r["variante"] == "prévu"]; fig, axs = plt.subplots(2, 2, figsize=(10, 6), sharex="col"); fig.subplots_adjust(hspace=.18, wspace=.2, top=.8)
    for j, (b, t) in enumerate((("tension", "Boucle de tension"), ("courant", "Boucle de courant"))):
        for (v, o, i), c in zip((("12.0", "5.0", "1.0"), ("12.0", "18.0", "0.8"), ("3.3", "12.0", "0.2")), C):
            p = [(float(r["frequence_hz"])/1e3, float(r["gain_db"]), float(r["phase_deg"])) for r in R if (r["entree_v"], r["sortie_v"], r["courant_a"], r["boucle"]) == (v, o, i, b)]; x, g, a = zip(*p)
            axs[0, j].plot(x, g, color=c, marker="o", ms=4, label=f"{fr(float(v))} vers {fr(float(o))} V, {fr(float(i))} A"); a = np.degrees(np.unwrap(np.radians(a))); a -= 360*np.ceil(a[-1]/360); axs[1, j].plot(x, a, color=c, marker="o", ms=4)
        axs[0, j].axhline(0, color="#8a8a8a", lw=1.2); axs[1, j].axhline(-180, color="#8a8a8a", lw=1.2); axs[0, j].text(0, 1.03, t, transform=axs[0, j].transAxes, fontweight="bold", fontsize=10.5); axs[1, j].set_xscale("log"); axs[1, j].set_xlabel("fréquence (kHz)"); axs[1, j].xaxis.set_major_formatter(lambda x, _: fr(x)); axs[1, j].yaxis.set_major_locator(plt.MultipleLocator(90)); axs[1, j].set_xticks((.3, 1, 3, 10, 20) if j == 0 else (3, 5, 10, 20, 50)); axs[1, j].xaxis.set_minor_formatter(plt.NullFormatter())
    axs[0, 0].set_ylabel("gain (dB)"); axs[1, 0].set_ylabel("phase (°)"); fig.legend(*axs[0, 0].get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(.118, .9), ncol=3, frameon=False, fontsize=9.5)
    fig.text(.125, .95, "La régulation garde au moins 55° et 11 dB de marge", fontsize=13, fontweight="bold"); fig.text(.125, .905, "Gain de boucle simulé. Stable si la phase reste au-dessus de -180° quand le gain passe par 0 dB", color=GRIS, fontsize=9.5); garde(fig, "stabilite")
def tableaux():   # réécrit dans docs/simulations.md les tableaux tirés des données
    import re
    p = ICI+"/../docs/simulations.md"; s = open(p, encoding="utf-8").read(); f = lambda x: fr(float(x)); R = {}; I = (.1, .2, .35, .5, .75, 1); nom = {"buck": "abaisseur", "boost": "élévateur", "mixte": "mixte"}
    for r in lire("rendement.csv"): R.setdefault((r["entree_v"], r["sortie_v"], r["mode"].split()[0]), []).append((float(r["courant_obtenu_a"]), float(r["rendement_pct"])))
    R = {k: {i: round(float(np.interp(i, *zip(*sorted(d))))) for i in I if i <= max(d)[0]*1.03} for k, d in R.items()}   # ramené au courant exact de la colonne
    t1 = [f"| {f(a)} vers {f(b)} V | {nom[m]} | "+" | ".join(f"{d[i]} %" if i in d else "" for i in I)+" |\n" for (a, b, m), d in R.items()]
    t2 = [f"| {f(r['entree_v'])} vers {f(r['sortie_v'])} V | {f(r['courant_a'])} A | {float(r['rendement_pct']):.0f} % | {float(r['pire_transistor_w']):.2f} W | {float(r['crete_bobine_a']):.1f} A |\n".replace(".", ",") for r in lire("limites.csv")]
    q = [[x.split("%/") for x in re.findall(r"[\d]+%/\d+(?=mW)", b)] for b in open(D+"dispersion.txt", encoding="utf-8").readline().split("|")]; q[:2] = q[1::-1]   # ligne 1 : montage actuel, ordre du fichier : chaud, bas, typique, haut
    t3 = [f"| {n} | "+" | ".join(f"{b[k][0]} %, {int(b[k][1])/1e3:.2f} W".replace(".", ",") for b in q)+" |\n" for k, n in enumerate(("12 vers 5 V, 1 A", "20 vers 5 V, 1 A", "20 vers 12 V, 1 A", "12 vers 18 V, 0,7 A", "12 vers 12 V, 0,8 A", "20 vers 1,8 V, 1 A", "20 vers 18 V, 0,8 A", "18 vers 20 V, 0,7 A", "5 vers 20 V, 0,2 A"))]; assert all(len(b) == 9 for b in q)
    for entete, t in (("| Conversion | Mode | 0,1 A |", t1), ("| Conversion au bord du domaine |", t2), ("| Conversion | Seuils au plus bas |", t3)):
        s, n = re.subn(re.escape(entete)+r"([^\n]*\n\|[-|]+\n)(?:\|[^\n]*\n)+", lambda m: entete+m[1]+"".join(t), s); assert n == 1, entete
    open(p, "w", encoding="utf-8", newline="\n").write(s); print("tableaux de simulations.md")
T = dict(tableaux=tableaux, stabilite=stabilite, emballement=emballement, rendement=rendement, pertes=pertes, ondes=ondes, couches=couches, rebonds=rebonds, fusible=fusible, usb=usb, regulation=regulation, court=court, condensateurs=condensateurs, a_vide=a_vide, domaine=domaine, audio=audio, thermique=thermique)
if __name__ == "__main__":
    for n in sys.argv[1:] or T: T[n]()
