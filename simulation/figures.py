"""Trace les courbes de docs/figures à partir de simulation/donnees (Python système : matplotlib, numpy). Usage : figures.py [nom …]"""
import csv, os, sys
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, numpy as np
sys.stdout.reconfigure(encoding="utf-8"); ICI = os.path.dirname(os.path.abspath(__file__)); D, F = ICI+"/donnees/", ICI+"/../docs/figures/"; os.makedirs(F, exist_ok=True)
C = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]; ENCRE, GRIS, GRILLE = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "Segoe UI", "font.size": 10, "axes.edgecolor": "#bbbbbb", "axes.labelcolor": GRIS, "xtick.color": GRIS, "ytick.color": GRIS, "text.color": ENCRE, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRILLE, "grid.linewidth": .8, "axes.axisbelow": True, "axes.titlelocation": "left", "axes.titlesize": 12, "axes.titleweight": "bold", "axes.titlepad": 26, "legend.frameon": False, "savefig.dpi": 160, "savefig.bbox": "tight", "lines.linewidth": 2, "figure.facecolor": "white"})
lire = lambda f: list(csv.DictReader(open(D+f, encoding="utf-8")))
def titre(ax, t, st): ax.set_title(t); ax.text(0, 1.02, st, transform=ax.transAxes, color=GRIS, va="bottom", fontsize=9.5)
def garde(fig, nom): fig.savefig(F+nom+".png"); plt.close(fig); print("figure", nom)
fr = lambda x: ("%g" % x).replace(".", ",")
def rendement():
    R = lire("rendement.csv"); P = [(5, 3.3), (12, 5), (20, 5), (12, 12), (12, 18), (5, 20)]
    fig, axs = plt.subplots(2, 3, figsize=(10, 6), sharex=True, sharey=True); fig.subplots_adjust(hspace=.45, top=.84)
    for ax, (v, o) in zip(axs.flat, P):
        p = [(float(r["courant_a"]), float(r["rendement_pct"])) for r in R if (float(r["entree_v"]), float(r["sortie_v"])) == (v, o)]
        for v2, o2 in P: q = [(float(r["courant_a"]), float(r["rendement_pct"])) for r in R if (float(r["entree_v"]), float(r["sortie_v"])) == (v2, o2)]; ax.plot(*zip(*q), color="#d9d9d9", lw=1.2, zorder=1)
        ax.plot(*zip(*p), color=C[0], marker="o", ms=5, zorder=3); m = max(p, key=lambda x: x[1]); ax.annotate(f"{m[1]:.0f} %", m, (0, 7), textcoords="offset points", ha="center", fontweight="bold"); ax.set_ylim(40, 100)
        ax.text(0, 1.03, f"{fr(v)} V vers {fr(o)} V", transform=ax.transAxes, fontweight="bold", fontsize=10.5)
    for ax in axs[1]: ax.set_xlabel("courant de sortie (A)")
    for ax in axs[:, 0]: ax.set_ylabel("rendement (%)")
    fig.text(.125, .955, "Le convertisseur dépasse 85 % dès 0,3 A", fontsize=13, fontweight="bold"); fig.text(.125, .918, "Rendement simulé, transistors et inductances de la carte ; en gris, les autres conversions. Pertes fer de la bobine non comptées.", color=GRIS, fontsize=9.5)
    garde(fig, "rendement")
def pertes():
    R = lire("rendement.csv"); L = [(20, 5, 1.), (12, 5, 1.), (12, 12, .75), (12, 18, .75), (18, 20, .75), (5, 20, .2)]; fig, ax = plt.subplots(figsize=(9, 4)); y = np.arange(len(L)); g = np.zeros(len(L))
    pris = [next((r for r in R if (float(r["entree_v"]), float(r["sortie_v"]), float(r["courant_a"])) == l), None) for l in L]
    for k, n, c in (("haut_a_w", "haut A (Q301)", C[0]), ("bas_a_w", "bas A (Q302)", C[1]), ("haut_b_w", "haut B (Q303, D313)", C[2]), ("bas_b_w", "bas B (Q304)", C[3])):
        w = np.array([max(0, float(r[k]))*1e3 if r else 0 for r in pris]); ax.barh(y, w, left=g, color=c, label=n, height=.55, edgecolor="white", linewidth=2); g += w
    for i, t in enumerate(g): ax.text(t+8, i, f"{t:.0f} mW", va="center")
    ax.set_yticks(y, [f"{fr(v)} V vers {fr(o)} V, {fr(i)} A" for v, o, i in L]); ax.tick_params(axis="y", colors=ENCRE, length=0); ax.invert_yaxis(); ax.grid(axis="y", visible=False); ax.set_xlabel("puissance perdue dans les transistors (mW)"); ax.set_xlim(0, g.max()*1.15)
    titre(ax, "Aucun transistor ne dépasse un demi-watt", "Pertes simulées par transistor ; un SOT-23 posé sur du cuivre évacue environ 1 W à 25 °C"); ax.legend(ncols=4, loc="upper center", bbox_to_anchor=(.45, -.16)); garde(fig, "pertes")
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
    fig.text(.125, .97, "Le 2 couches marche, mais le 4 couches protège les mesures pour 3,74 € de plus", fontsize=13, fontweight="bold"); garde(fig, "couches")
def rebonds():
    R = lire("anti_rebond.csv"); fig, ax = plt.subplots(figsize=(8, 2.6)); v = [float(r["fronts_max"]) for r in R]; y = np.arange(len(R)); ax.barh(y, v, color=[C[0] if x == 2 else "#b5b5b5" for x in v], height=.5); [ax.text(x+.6, i, "%g" % x, va="center", fontweight="bold") for i, x in enumerate(v)]
    ax.set_yticks(y, [r["montage"] for r in R]); ax.tick_params(axis="y", colors=ENCRE, length=0); ax.invert_yaxis(); ax.grid(axis="y", visible=False); ax.set_xlabel("fronts vus par le G474 pour un appui (pire de 20 essais)"); titre(ax, "Avec 100 nF, un appui donne exactement deux fronts", "Rebonds de contact simulés pendant 5 ms ; deux fronts attendus : appui et relâchement"); garde(fig, "anti_rebond")
T = dict(rendement=rendement, pertes=pertes, ondes=ondes, couches=couches, rebonds=rebonds)
if __name__ == "__main__":
    for n in sys.argv[1:] or T: T[n]()
