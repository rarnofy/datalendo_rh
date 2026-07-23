"""
Construit la presentation PowerPoint "Presentation_RH_DataLendo.pptx"
destinee a la Direction, a partir des graphiques dans assets/charts/
et des resultats dans output/*.csv.

Usage : python scripts/build_pptx.py
"""
import csv
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

ROOT = Path(__file__).resolve().parent.parent
CHARTS = ROOT / "assets" / "charts"
OUTPUT = ROOT / "output"

# ---- palette ----
NAVY = RGBColor(0x0D, 0x2B, 0x4E)
BLUE = RGBColor(0x2A, 0x78, 0xD6)
BLUE_DARK = RGBColor(0x18, 0x4F, 0x95)
ORANGE = RGBColor(0xEB, 0x68, 0x34)
GOOD = RGBColor(0x0C, 0xA3, 0x0C)
SERIOUS = RGBColor(0xEC, 0x83, 0x5A)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x0B, 0x0B, 0x0B)
INK_SEC = RGBColor(0x52, 0x51, 0x4E)
MUTED = RGBColor(0x89, 0x87, 0x81)
SURFACE = RGBColor(0xFC, 0xFC, 0xFB)
TILE_BG = RGBColor(0xF5, 0xF8, 0xFD)
FONT = "Segoe UI"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)
MARGIN = Inches(0.55)
CONTENT_W = SLIDE_W - 2 * MARGIN


def read_csv(name):
    with open(OUTPUT / name, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def new_prs():
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    return prs


def blank_slide(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])


def set_background(slide, color):
    bg = slide.background
    bg.fill.solid()
    bg.fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, color, line=False):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    if line:
        shape.line.color.rgb = color
        shape.line.width = Pt(0.5)
    else:
        shape.line.fill.background()
    shape.shadow.inherit = False
    return shape


def add_text(slide, x, y, w, h, text, size=14, color=INK, bold=False, italic=False,
             align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, font=FONT, line_spacing=1.0):
    box = slide.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    run = p.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.color.rgb = color
    run.font.bold = bold
    run.font.italic = italic
    run.font.name = font
    return box


def add_rich_bullets(slide, x, y, w, h, items, size=14, color=INK, space_after=10,
                      bullet_color=BLUE, font=FONT):
    """items: list of (lead_bold, rest) or plain string."""
    box = slide.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.08
        # bullet marker
        rb = p.add_run()
        rb.text = "●  "
        rb.font.size = Pt(size - 3)
        rb.font.color.rgb = bullet_color
        rb.font.name = font
        if isinstance(item, tuple):
            lead, rest = item
            r1 = p.add_run()
            r1.text = lead
            r1.font.bold = True
            r1.font.size = Pt(size)
            r1.font.color.rgb = color
            r1.font.name = font
            r2 = p.add_run()
            r2.text = rest
            r2.font.size = Pt(size)
            r2.font.color.rgb = color
            r2.font.name = font
        else:
            r1 = p.add_run()
            r1.text = item
            r1.font.size = Pt(size)
            r1.font.color.rgb = color
            r1.font.name = font
    return box


def add_picture(slide, filename, x, y, width=None, height=None):
    return slide.shapes.add_picture(str(CHARTS / filename), x, y, width=width, height=height)


def header(slide, title_text, kicker=None):
    add_rect(slide, 0, 0, SLIDE_W, Inches(1.05), BLUE_DARK)
    add_rect(slide, 0, Inches(1.05), SLIDE_W, Pt(3), ORANGE)
    add_text(slide, MARGIN, Inches(0.18), CONTENT_W, Inches(0.65), title_text,
              size=24, color=WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    if kicker:
        add_text(slide, SLIDE_W - Inches(3.6) - MARGIN, Inches(0.18), Inches(3.6), Inches(0.65),
                  kicker, size=11, color=RGBColor(0xCF, 0xE0, 0xF5), align=PP_ALIGN.RIGHT,
                  anchor=MSO_ANCHOR.MIDDLE)


def footer(slide, page_no):
    add_text(slide, MARGIN, SLIDE_H - Inches(0.42), Inches(6), Inches(0.3),
              "Analyse RH DataLendo — Confidentiel, usage interne", size=9, color=MUTED)
    add_text(slide, SLIDE_W - Inches(1.5) - MARGIN, SLIDE_H - Inches(0.42), Inches(1.5), Inches(0.3),
              str(page_no), size=9, color=MUTED, align=PP_ALIGN.RIGHT)


def content_slide(prs, title, kicker=None, page_no=None):
    slide = blank_slide(prs)
    set_background(slide, SURFACE)
    header(slide, title, kicker)
    if page_no:
        footer(slide, page_no)
    return slide


def kpi_tile(slide, x, y, w, h, value, label, value_color=BLUE_DARK):
    add_rect(slide, x, y, w, h, TILE_BG)
    add_text(slide, x, y + Inches(0.12), w, h - Inches(0.55), value, size=30, color=value_color,
              bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    add_text(slide, x + Inches(0.1), y + h - Inches(0.5), w - Inches(0.2), Inches(0.42), label,
              size=11.5, color=INK_SEC, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.TOP)


def callout(slide, x, y, w, h, text, color=ORANGE, text_color=INK):
    add_rect(slide, x, y, Pt(4), h, color)
    add_text(slide, x + Inches(0.18), y, w - Inches(0.18), h, text, size=13, color=text_color,
              italic=False, anchor=MSO_ANCHOR.MIDDLE)


# ---------------------------------------------------------------- build

def build():
    prs = new_prs()
    page = 0

    # ============ 1. TITRE ============
    slide = blank_slide(prs)
    set_background(slide, NAVY)
    add_rect(slide, 0, Inches(2.55), Inches(1.4), Pt(5), ORANGE)
    add_text(slide, Inches(0.9), Inches(2.75), Inches(11.5), Inches(1.3),
              "Analyse RH DataLendo", size=44, color=WHITE, bold=True)
    add_text(slide, Inches(0.9), Inches(3.75), Inches(11.5), Inches(0.7),
              "Effectifs, performance et turnover", size=20, color=RGBColor(0x9C, 0xC3, 0xF0))
    add_text(slide, Inches(0.9), Inches(5.6), Inches(11.5), Inches(0.9),
              "Présenté à la Direction — 23 juillet 2026\nService Ressources Humaines",
              size=13, color=RGBColor(0xC9, 0xD6, 0xE8), line_spacing=1.3)
    add_text(slide, Inches(0.9), Inches(6.8), Inches(6), Inches(0.4),
              "CONFIDENTIEL — USAGE INTERNE", size=9.5, color=RGBColor(0x6E, 0x8B, 0xB0), bold=True)

    # ============ 2. SOMMAIRE ============
    page += 1
    slide = content_slide(prs, "Sommaire", page_no=page)
    agenda = [
        "01  Résumé exécutif — les chiffres clés",
        "02  Effectifs et turnover par département",
        "03  Rémunération",
        "04  Performance",
        "05  Rétention et cohortes d'embauche",
        "06  Recommandations RH",
        "07  Prochaines étapes",
        "08  Annexe — méthodologie et limites des données",
    ]
    add_rich_bullets(slide, MARGIN, Inches(1.5), CONTENT_W, Inches(5.5), agenda, size=18, space_after=16,
                      bullet_color=ORANGE)

    # ============ 3. RESUME EXECUTIF ============
    page += 1
    slide = content_slide(prs, "Résumé exécutif", kicker="1 500 employés · 10 départements", page_no=page)
    tiles = [
        ("1 336", "Employés actifs (89 %)"),
        ("10,9 %", "Turnover global"),
        ("24", "Départs — 12 derniers mois"),
        ("2 916", "Salaire moyen (actifs)"),
        ("74,5 / 100", "Score de performance moyen"),
        ("49,5 / 50,5", "Volontaires / involontaires (%)"),
    ]
    tw, th, gap = Inches(3.95), Inches(1.5), Inches(0.18)
    x0, y0 = MARGIN, Inches(1.4)
    for i, (val, lab) in enumerate(tiles):
        col, row = i % 3, i // 3
        x = x0 + col * (tw + gap)
        y = y0 + row * (th + gap)
        kpi_tile(slide, x, y, tw, th, val, lab)

    add_text(slide, MARGIN, Inches(4.85), CONTENT_W, Inches(0.4), "Points saillants", size=15, bold=True, color=BLUE_DARK)
    points = [
        ("Opérations et Direction Générale ", "concentrent le turnover le plus élevé (14,0 % et 13,8 %)."),
        ("49 % des employés actifs ", "(658 personnes) ont plus de 5 ans d'ancienneté."),
        ("257 employés (17 %) ", "sont en catégorie de performance faible — population prioritaire."),
        ("Écart de salaire de 14 % ", "entre départements malgré une performance quasi identique."),
    ]
    add_rich_bullets(slide, MARGIN, Inches(5.3), CONTENT_W, Inches(1.8), points, size=13, space_after=6)
    footer_needed = True

    # ============ 4. EFFECTIFS & TURNOVER ============
    page += 1
    slide = content_slide(prs, "Effectifs et turnover par département", kicker="Section 2", page_no=page)
    add_picture(slide, "turnover_dept.png", Inches(0.4), Inches(2.0), width=Inches(7.7))
    callout(slide, Inches(8.7), Inches(1.6), Inches(3.9), Inches(1.3),
            "Le taux de turnover rapporte les départs déjà survenus à l'effectif total historique du département.",
            color=BLUE, text_color=INK_SEC)
    callout(slide, Inches(8.7), Inches(3.2), Inches(3.9), Inches(1.6),
            "Opérations, Direction Générale et Juridique dépassent 12 % — les Ressources Humaines sont le "
            "département le plus stable (7,9 %).", color=ORANGE, text_color=INK)
    add_text(slide, Inches(8.7), Inches(5.2), Inches(3.9), Inches(1.4),
              "→ Action : entretiens de départ structurés dans les 3 départements les plus touchés.",
              size=12.5, color=BLUE_DARK, bold=True, italic=True)

    # ============ 5. VOLONTAIRE / INVOLONTAIRE ============
    page += 1
    slide = content_slide(prs, "Départs volontaires vs involontaires", kicker="Section 2", page_no=page)
    add_picture(slide, "volontaire_involontaire.png", Inches(1.0), Inches(2.0), width=Inches(11.3))
    add_text(slide, MARGIN, Inches(4.3), CONTENT_W, Inches(0.6),
              "Répartition quasi équilibrée sur les 200 départs enregistrés (2019-2029).",
              size=15, color=INK_SEC, align=PP_ALIGN.CENTER)
    callout(slide, Inches(2.5), Inches(5.3), Inches(8.3), Inches(1.1),
            "Un taux de départs involontaires proche de 50 % mérite d'être questionné : matching au "
            "recrutement, fins de période d'essai, ou pilotage de la performance en cours d'année.",
            color=ORANGE, text_color=INK)

    # ============ 6. REMUNERATION ============
    page += 1
    slide = content_slide(prs, "Rémunération par département", kicker="Section 3 · employés actifs", page_no=page)
    add_picture(slide, "salary_dept.png", Inches(0.4), Inches(2.0), width=Inches(7.7))
    callout(slide, Inches(8.7), Inches(1.6), Inches(3.9), Inches(1.5),
            "Direction Générale (3 099) et Marketing (2 725) marquent les deux extrêmes : un écart de 14 %.",
            color=BLUE, text_color=INK_SEC)
    callout(slide, Inches(8.7), Inches(3.35), Inches(3.9), Inches(1.6),
            "Cet écart n'est pas expliqué par la performance : les départements affichent des scores "
            "moyens quasi identiques (section suivante).", color=ORANGE, text_color=INK)
    add_text(slide, Inches(8.7), Inches(5.3), Inches(3.9), Inches(1.3),
              "→ Action : revoir l'équité salariale entre départements comparables.",
              size=12.5, color=BLUE_DARK, bold=True, italic=True)

    # ============ 7. PERFORMANCE PAR DEPARTEMENT ============
    page += 1
    slide = content_slide(prs, "Performance moyenne par département", kicker="Section 4 · 2022-2024", page_no=page)
    add_picture(slide, "perf_dept.png", Inches(0.4), Inches(2.0), width=Inches(7.7))
    callout(slide, Inches(8.7), Inches(1.8), Inches(3.9), Inches(2.0),
            "Écart de seulement 1,2 point entre le département le plus performant (Opérations, 75,0) et le "
            "moins performant (Marketing, 73,8).", color=BLUE, text_color=INK_SEC)
    add_text(slide, Inches(8.7), Inches(4.1), Inches(3.9), Inches(1.8),
              "La performance est globalement homogène à l'échelle de l'entreprise : ce n'est pas un levier "
              "de différenciation entre départements.", size=13, color=INK_SEC, italic=True)

    # ============ 8. TENDANCE + SEGMENTATION ============
    page += 1
    slide = content_slide(prs, "Performance : tendance et segmentation", kicker="Section 4", page_no=page)
    add_text(slide, MARGIN, Inches(1.25), Inches(6), Inches(0.35), "Tendance trimestrielle globale", size=14, bold=True, color=BLUE_DARK)
    add_picture(slide, "trend_performance.png", Inches(0.4), Inches(1.65), width=Inches(6.6))
    add_text(slide, MARGIN, Inches(5.75), Inches(6.6), Inches(0.6),
              "Stable entre 73,6 et 75,0 sur 12 trimestres — pas de dérive.", size=11.5, color=MUTED, italic=True,
              align=PP_ALIGN.CENTER)

    add_text(slide, Inches(7.3), Inches(1.25), Inches(5.4), Inches(0.35), "Segmentation des employés", size=14, bold=True, color=BLUE_DARK)
    add_picture(slide, "segmentation.png", Inches(7.2), Inches(2.3), width=Inches(5.6))
    callout(slide, Inches(7.3), Inches(4.5), Inches(5.4), Inches(1.9),
            "257 employés (17 %) sont en catégorie « faible » (score < 70) — la population prioritaire pour un "
            "plan d'accompagnement RH individuel.", color=SERIOUS, text_color=INK)

    # ============ 9. RETENTION & COHORTES ============
    page += 1
    slide = content_slide(prs, "Rétention par cohorte d'embauche", kicker="Section 5", page_no=page)
    add_picture(slide, "retention_cohorte.png", Inches(0.4), Inches(2.0), width=Inches(7.7))
    callout(slide, Inches(8.7), Inches(1.7), Inches(3.9), Inches(1.6),
            "Rétention bonne et stable : 85 à 94 % selon la cohorte d'embauche (2019-2023).",
            color=BLUE, text_color=INK_SEC)
    callout(slide, Inches(8.7), Inches(3.45), Inches(3.9), Inches(1.9),
            "La cohorte 2023 affiche le meilleur taux (94,4 %) mais reste jeune : à confirmer sur les "
            "prochains trimestres avant de la présenter comme un succès durable.", color=ORANGE, text_color=INK)
    add_text(slide, Inches(8.7), Inches(5.55), Inches(3.9), Inches(1.0),
              "49 % des actifs ont plus de 5 ans d'ancienneté — un socle à sécuriser.",
              size=12, color=INK_SEC, italic=True)

    # ============ 10. RECOMMANDATIONS ============
    page += 1
    slide = content_slide(prs, "Recommandations RH", kicker="Section 6", page_no=page)
    recs = [
        ("1. Opérations & Direction Générale — ", "entretiens de départ structurés pour objectiver les causes du turnover (14,0 % / 13,8 %)."),
        ("2. Équilibre volontaire/involontaire — ", "investiguer le taux de départs involontaires (50,5 %) avec les managers concernés."),
        ("3. Ancienneté — ", "sécuriser les 658 employés à plus de 5 ans d'ancienneté (plan de transmission de compétences)."),
        ("4. Performance faible — ", "programme de coaching individuel pour les 257 employés en catégorie faible."),
        ("5. Équité salariale — ", "revoir l'écart de 14 % entre départements à performance égale."),
        ("6. Cohorte 2023 — ", "suivre son taux de rétention (94 %) sur les prochains trimestres avant de le consolider."),
        ("7. Qualité de la donnée RH — ", "corriger les anomalies de dates identifiées (voir Annexe) pour fiabiliser les prochains reportings."),
    ]
    add_rich_bullets(slide, MARGIN, Inches(1.45), CONTENT_W, Inches(5.6), recs, size=15, space_after=14)

    # ============ 11. PROCHAINES ETAPES ============
    page += 1
    slide = content_slide(prs, "Prochaines étapes", kicker="Section 7", page_no=page)
    steps = [
        ("30 jours", "Entretiens de départ ciblés (Opérations, Direction Générale, Juridique) et audit du processus de recrutement."),
        ("60 jours", "Lancement du programme de coaching pour le segment performance faible + revue de l'équité salariale."),
        ("90 jours", "Plan de transmission de compétences pour les collaborateurs de plus de 5 ans d'ancienneté."),
        ("Continu", "Fiabilisation des données RH (dates de départ, période d'évaluation) et suivi trimestriel des KPI."),
    ]
    tw2 = (CONTENT_W - Inches(0.3) * 3) / 4
    for i, (when, what) in enumerate(steps):
        x = MARGIN + i * (tw2 + Inches(0.3))
        add_rect(slide, x, Inches(1.6), tw2, Inches(0.7), BLUE_DARK)
        add_text(slide, x, Inches(1.6), tw2, Inches(0.7), when, size=16, bold=True, color=WHITE,
                  align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_rect(slide, x, Inches(2.45), tw2, Inches(3.6), TILE_BG)
        add_text(slide, x + Inches(0.18), Inches(2.65), tw2 - Inches(0.36), Inches(3.2), what,
                  size=12.5, color=INK, line_spacing=1.15)

    # ============ 12. ANNEXE : METHODOLOGIE ============
    page += 1
    slide = content_slide(prs, "Annexe — Méthodologie et limites des données", kicker="Section 8", page_no=page)
    add_text(slide, MARGIN, Inches(1.3), CONTENT_W, Inches(0.5),
              "Hypothèses retenues", size=15, bold=True, color=BLUE_DARK)
    hyp = [
        ("Employé actif — ", "date de départ vide ou postérieure à aujourd'hui (23/07/2026)."),
        ("Évaluations valides — ", "seules les évaluations survenues pendant la période d'emploi réelle sont retenues."),
        ("« Cette année » (feedback) — ", "interprété comme 2024, dernière année disponible dans les données de performance."),
    ]
    add_rich_bullets(slide, MARGIN, Inches(1.75), CONTENT_W, Inches(1.8), hyp, size=13, space_after=8)

    add_text(slide, MARGIN, Inches(3.75), CONTENT_W, Inches(0.5),
              "Anomalies identifiées dans les données", size=15, bold=True, color=BLUE_DARK)
    anom = [
        ("18 % des départs ", "ont une date postérieure à aujourd'hui (jusqu'en 2029) — traités comme employés actifs."),
        ("19 % des évaluations ", "de performance tombent hors de la période d'emploi réelle — exclues des analyses."),
        ("Unité des salaires ", "(800-5000) non confirmée avec la source — probablement des milliers d'euros."),
    ]
    add_rich_bullets(slide, MARGIN, Inches(4.2), CONTENT_W, Inches(1.8), anom, size=13, space_after=8,
                      bullet_color=ORANGE)
    add_text(slide, MARGIN, Inches(6.3), CONTENT_W, Inches(0.5),
              "Détail complet : README.md, scripts SQL et 15 requêtes commentées dans le dépôt technique du projet.",
              size=11, color=MUTED, italic=True)

    # ============ 13. MERCI ============
    slide = blank_slide(prs)
    set_background(slide, NAVY)
    add_rect(slide, Inches(0.9), Inches(3.2), Inches(1.4), Pt(5), ORANGE)
    add_text(slide, Inches(0.9), Inches(3.4), Inches(11.5), Inches(1.0), "Merci", size=40, color=WHITE, bold=True)
    add_text(slide, Inches(0.9), Inches(4.35), Inches(11.5), Inches(0.6), "Questions & discussion",
              size=18, color=RGBColor(0x9C, 0xC3, 0xF0))

    out_path = ROOT / "Presentation_RH_DataLendo.pptx"
    prs.save(out_path)
    print(f"Presentation generee : {out_path} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    build()
