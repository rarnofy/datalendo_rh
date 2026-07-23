"""
Genere les graphiques (PNG haute resolution) utilises dans le rapport Word
et la presentation PowerPoint, a partir des resultats deja calcules dans
output/*.csv et de la base datalendo_rh.db.

Palette et regles de design : skill "dataviz" (voir palette.md).

Usage : python scripts/make_charts.py
"""
import csv
import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "assets" / "charts"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# ---- Palette (references/palette.md) ----
BLUE = "#2a78d6"
BLUE_DARK = "#184f95"
ORANGE = "#eb6834"
GOOD = "#0ca30c"
WARNING = "#fab219"
SERIOUS = "#ec835a"
CRITICAL = "#d03b3b"
GRAY_BAR = "#c9c8c2"          # de-emphasis bar fill
SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK_SECONDARY = "#52514e"
MUTED = "#898781"
GRID = "#e1e0d9"
BASELINE = "#c3c2b7"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Segoe UI", "DejaVu Sans", "Arial"],
    "figure.facecolor": SURFACE,
    "axes.facecolor": SURFACE,
    "savefig.facecolor": SURFACE,
    "text.color": INK,
    "axes.edgecolor": BASELINE,
    "axes.labelcolor": INK_SECONDARY,
    "xtick.color": MUTED,
    "ytick.color": INK,
    "font.size": 12,
})


def _style_ax(ax, hide_x=False, hide_y_spine=True):
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    if hide_y_spine:
        ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_color(BASELINE)
    ax.tick_params(length=0)
    if hide_x:
        ax.get_xaxis().set_visible(False)


def read_csv(name):
    with open(OUT_DIR.parent.parent / "output" / name, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


# ------------------------------------------------------------
# 1. Turnover par departement (emphasis: 2 pires en tete)
# ------------------------------------------------------------
def chart_turnover():
    rows = read_csv("q3.csv")
    rows = sorted(rows, key=lambda r: float(r["taux_turnover_pct"]))
    labels = [r["nom_departement"] for r in rows]
    values = [float(r["taux_turnover_pct"]) for r in rows]
    colors = [CRITICAL if v >= 12.0 else GRAY_BAR for v in values]

    fig, ax = plt.subplots(figsize=(9, 5.2), dpi=200)
    bars = ax.barh(labels, values, color=colors, height=0.62)
    for b, v in zip(bars, values):
        ax.text(v + 0.25, b.get_y() + b.get_height() / 2, f"{v:.1f} %",
                va="center", ha="left", fontsize=11, color=INK)
    ax.set_xlim(0, max(values) + 2.5)
    ax.xaxis.set_visible(False)
    _style_ax(ax, hide_y_spine=True)
    ax.spines["bottom"].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT_DIR / "turnover_dept.png", bbox_inches="tight")
    plt.close(fig)


# ------------------------------------------------------------
# 2. Salaire moyen par departement (emphasis: max en bleu, min en orange)
# ------------------------------------------------------------
def chart_salary():
    rows = read_csv("q4.csv")
    rows = sorted(rows, key=lambda r: float(r["salaire_moyen"]))
    labels = [r["nom_departement"] for r in rows]
    values = [float(r["salaire_moyen"]) for r in rows]
    vmax, vmin = max(values), min(values)
    colors = [BLUE if v == vmax else (ORANGE if v == vmin else GRAY_BAR) for v in values]

    fig, ax = plt.subplots(figsize=(9, 5.2), dpi=200)
    bars = ax.barh(labels, values, color=colors, height=0.62)
    for b, v in zip(bars, values):
        ax.text(v + 40, b.get_y() + b.get_height() / 2, f"{v:,.0f}".replace(",", " "),
                va="center", ha="left", fontsize=11, color=INK)
    ax.set_xlim(0, vmax + 400)
    ax.xaxis.set_visible(False)
    _style_ax(ax, hide_y_spine=True)
    ax.spines["bottom"].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT_DIR / "salary_dept.png", bbox_inches="tight")
    plt.close(fig)


# ------------------------------------------------------------
# 3. Performance moyenne par departement (dot plot, echelle resserree)
# ------------------------------------------------------------
def chart_performance_dept():
    rows = read_csv("q6b.csv")
    rows = sorted(rows, key=lambda r: float(r["score_moyen_global"]))
    labels = [r["nom_departement"] for r in rows]
    values = [float(r["score_moyen_global"]) for r in rows]
    colors = [BLUE_DARK if v == max(values) else BLUE for v in values]

    fig, ax = plt.subplots(figsize=(9, 5.2), dpi=200)
    y = range(len(labels))
    ax.hlines(list(y), 73.0, values, color=GRID, linewidth=2, zorder=1)
    ax.scatter(values, list(y), s=140, color=colors, zorder=3,
               edgecolor=SURFACE, linewidth=2)
    for yi, v in zip(y, values):
        ax.text(v + 0.08, yi, f"{v:.1f}", va="center", ha="left", fontsize=11, color=INK)
    ax.set_yticks(list(y), labels)
    ax.set_xlim(73.0, 75.6)
    ax.set_xticks([73, 74, 75])
    ax.set_xlabel("Score moyen / 100 (échelle resserrée — écart max 1,2 pt)", fontsize=10, color=MUTED)
    ax.grid(axis="x", color=GRID, linewidth=1)
    ax.set_axisbelow(True)
    _style_ax(ax, hide_y_spine=True)
    fig.tight_layout()
    fig.savefig(OUT_DIR / "perf_dept.png", bbox_inches="tight")
    plt.close(fig)


# ------------------------------------------------------------
# 4. Segmentation des employes par niveau de performance
#    (barre unique empilee, ordre faible -> moyen -> eleve -> non evalue)
# ------------------------------------------------------------
def chart_segmentation():
    rows = {r["categorie_performance"]: r for r in read_csv("q14.csv")}
    order = ["faible", "moyen", "eleve", "non_evalue"]
    seg_colors = {"faible": SERIOUS, "moyen": BASELINE, "eleve": GOOD, "non_evalue": GRID}
    seg_labels = {"faible": "Faible (< 70)", "moyen": "Moyen (70-80)",
                  "eleve": "Élevé (> 80)", "non_evalue": "Non évalué"}

    fig, ax = plt.subplots(figsize=(9, 2.4), dpi=200)
    left = 0.0
    for key in order:
        pct = float(rows[key]["pct"])
        ax.barh([0], [pct], left=left, color=seg_colors[key], height=0.5,
                edgecolor=SURFACE, linewidth=2)
        label_color = "white" if key in ("faible", "eleve") else INK
        if pct >= 6:
            ax.text(left + pct / 2, 0, f"{pct:.1f} %", ha="center", va="center",
                     fontsize=12, color=label_color, fontweight="bold")
        else:
            ax.annotate(f"{pct:.1f} %", xy=(left + pct / 2, 0.28),
                        xytext=(left + pct / 2, 0.85), ha="center", fontsize=10, color=INK,
                        arrowprops=dict(arrowstyle="-", color=MUTED, lw=1))
        left += pct

    ax.set_xlim(0, 100)
    ax.set_ylim(-0.6, 1.2)
    ax.axis("off")

    handles = [plt.Rectangle((0, 0), 1, 1, color=seg_colors[k]) for k in order]
    ax.legend(handles, [seg_labels[k] for k in order], loc="upper center",
              bbox_to_anchor=(0.5, -0.15), ncol=4, frameon=False, fontsize=10)
    fig.tight_layout()
    fig.savefig(OUT_DIR / "segmentation.png", bbox_inches="tight")
    plt.close(fig)


# ------------------------------------------------------------
# 5. Retention par cohorte d'embauche
# ------------------------------------------------------------
def chart_retention():
    rows = read_csv("q9.csv")
    labels = [r["cohorte_embauche"] for r in rows]
    values = [float(r["taux_retention_pct"]) for r in rows]
    colors = [WARNING if lab == "2023" else BLUE for lab in labels]

    fig, ax = plt.subplots(figsize=(8.5, 5), dpi=200)
    bars = ax.bar(labels, values, color=colors, width=0.42)
    for b, v in zip(bars, values):
        ax.text(b.get_x() + b.get_width() / 2, v + 1.2, f"{v:.1f} %",
                ha="center", va="bottom", fontsize=11, color=INK)
    ax.set_ylim(0, 105)
    ax.yaxis.set_visible(False)
    _style_ax(ax, hide_y_spine=True)
    ax.spines["bottom"].set_color(BASELINE)
    fig.tight_layout()
    fig.savefig(OUT_DIR / "retention_cohorte.png", bbox_inches="tight")
    plt.close(fig)


# ------------------------------------------------------------
# 6. Departs volontaires vs involontaires (barre unique 2 segments)
# ------------------------------------------------------------
def chart_voluntary():
    rows = {r["type_depart"]: r for r in read_csv("q11.csv")}
    order = ["volontaire", "involontaire"]
    colors = {"volontaire": BLUE, "involontaire": ORANGE}
    labels = {"volontaire": "Volontaire", "involontaire": "Involontaire"}

    fig, ax = plt.subplots(figsize=(9, 2.0), dpi=200)
    left = 0.0
    for key in order:
        pct = float(rows[key]["pct"])
        ax.barh([0], [pct], left=left, color=colors[key], height=0.5,
                edgecolor=SURFACE, linewidth=2)
        ax.text(left + pct / 2, 0, f"{pct:.1f} %", ha="center", va="center",
                fontsize=13, color="white", fontweight="bold")
        left += pct

    ax.set_xlim(0, 100)
    ax.set_ylim(-0.6, 1.0)
    ax.axis("off")
    handles = [plt.Rectangle((0, 0), 1, 1, color=colors[k]) for k in order]
    ax.legend(handles, [labels[k] for k in order], loc="upper center",
              bbox_to_anchor=(0.5, -0.1), ncol=2, frameon=False, fontsize=11)
    fig.tight_layout()
    fig.savefig(OUT_DIR / "volontaire_involontaire.png", bbox_inches="tight")
    plt.close(fig)


# ------------------------------------------------------------
# 7. Tendance trimestrielle de la performance moyenne (2022-2024)
# ------------------------------------------------------------
def chart_trend():
    conn = sqlite3.connect(ROOT / "datalendo_rh.db")
    rows = conn.execute("""
        SELECT date_evaluation, ROUND(AVG(score),1)
        FROM performances_valides GROUP BY date_evaluation ORDER BY date_evaluation
    """).fetchall()
    conn.close()
    x = list(range(len(rows)))
    y = [r[1] for r in rows]
    xt = [r[0][:7] for r in rows]

    fig, ax = plt.subplots(figsize=(10, 4.2), dpi=200)
    ax.plot(x, y, color=BLUE, linewidth=2, marker="o", markersize=6,
            markerfacecolor=BLUE, markeredgecolor=SURFACE, markeredgewidth=1.5, zorder=3)
    ax.text(x[0], y[0] + 0.35, f"{y[0]:.1f}", ha="center", fontsize=10, color=INK)
    ax.text(x[-1], y[-1] + 0.35, f"{y[-1]:.1f}", ha="center", fontsize=10, color=INK)
    ax.set_xticks(x, xt, rotation=45, ha="right", fontsize=9)
    ax.set_ylim(72, 76.5)
    ax.grid(axis="y", color=GRID, linewidth=1)
    ax.set_axisbelow(True)
    ax.yaxis.set_visible(False)
    _style_ax(ax, hide_y_spine=True)
    fig.tight_layout()
    fig.savefig(OUT_DIR / "trend_performance.png", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    chart_turnover()
    chart_salary()
    chart_performance_dept()
    chart_segmentation()
    chart_retention()
    chart_voluntary()
    chart_trend()
    print(f"7 graphiques generes dans {OUT_DIR}")
