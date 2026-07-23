"""
Construit le rapport Word professionnel "Rapport_RH_DataLendo.docx"
a partir des resultats dans output/*.csv et des graphiques dans assets/charts/.

Usage : python scripts/build_word_report.py
"""
import csv
from pathlib import Path

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = Path(__file__).resolve().parent.parent
CHARTS = ROOT / "assets" / "charts"
OUTPUT = ROOT / "output"

BLUE = RGBColor(0x2A, 0x78, 0xD6)
BLUE_DARK = RGBColor(0x18, 0x4F, 0x95)
ORANGE = RGBColor(0xEB, 0x68, 0x34)
INK = RGBColor(0x0B, 0x0B, 0x0B)
INK_SEC = RGBColor(0x52, 0x51, 0x4E)
MUTED = RGBColor(0x89, 0x87, 0x81)
GOOD = RGBColor(0x0C, 0xA3, 0x0C)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GRID_HEX = "E1E0D9"
BLUE_HEX = "2A78D6"


def read_csv(name):
    with open(OUTPUT / name, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------------- helpers

def set_cell_bg(cell, hex_color):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), hex_color)
    cell._tc.get_or_add_tcPr().append(shd)


def set_cell_borders(cell, color=GRID_HEX, sz=4):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), str(sz))
        el.set(qn("w:color"), color)
        borders.append(el)
    tcPr.append(borders)


def no_table_style_borders(table):
    tbl = table._tbl
    tblPr = tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "nil")
        borders.append(el)
    tblPr.append(borders)


def add_page_number_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    run._r.append(fld)
    p.add_run("  |  Analyse RH DataLendo — Confidentiel, usage interne").font.size = Pt(8)
    for r in p.runs:
        r.font.color.rgb = MUTED
        r.font.size = Pt(8)


def heading(doc, text, level=1, color=BLUE, space_before=18, space_after=8):
    h = doc.add_heading(level=level)
    h.paragraph_format.space_before = Pt(space_before)
    h.paragraph_format.space_after = Pt(space_after)
    run = h.add_run(text)
    run.font.color.rgb = color if level == 1 else INK
    run.font.name = "Segoe UI"
    if level == 1:
        run.font.size = Pt(20)
        pPr = h._p.get_or_add_pPr()
        pbdr = OxmlElement("w:pBdr")
        bottom = OxmlElement("w:bottom")
        bottom.set(qn("w:val"), "single")
        bottom.set(qn("w:sz"), "8")
        bottom.set(qn("w:color"), BLUE_HEX)
        pbdr.append(bottom)
        pPr.append(pbdr)
    elif level == 2:
        run.font.size = Pt(14)
        run.font.bold = True
        run.font.color.rgb = BLUE_DARK
    return h


def body(doc, text, size=10.5, color=INK, bold=False, italic=False, space_after=8, align=None):
    p = doc.add_paragraph()
    if align:
        p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    run = p.add_run(text)
    run.font.size = Pt(size)
    run.font.color.rgb = color
    run.font.bold = bold
    run.font.italic = italic
    run.font.name = "Segoe UI"
    return p


def bullet(doc, text, bold_lead=None, size=10.5):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(4)
    if bold_lead:
        r = p.add_run(bold_lead)
        r.bold = True
        r.font.size = Pt(size)
        r.font.color.rgb = INK
        r.font.name = "Segoe UI"
        r2 = p.add_run(text)
        r2.font.size = Pt(size)
        r2.font.color.rgb = INK
        r2.font.name = "Segoe UI"
    else:
        r = p.add_run(text)
        r.font.size = Pt(size)
        r.font.name = "Segoe UI"
    return p


def picture(doc, filename, width_cm=15.5):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(str(CHARTS / filename), width=Cm(width_cm))
    p.paragraph_format.space_after = Pt(4)


def caption(doc, text):
    body(doc, text, size=9, color=MUTED, italic=True, space_after=14, align=WD_ALIGN_PARAGRAPH.CENTER)


def kpi_row(doc, items):
    """items: list of (value, label) tuples, 3 par ligne."""
    table = doc.add_table(rows=1, cols=len(items))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for cell, (value, label) in zip(table.rows[0].cells, items):
        set_cell_bg(cell, "F5F8FD")
        set_cell_borders(cell)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p1 = cell.paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p1.paragraph_format.space_before = Pt(10)
        r1 = p1.add_run(value)
        r1.font.size = Pt(20)
        r1.font.bold = True
        r1.font.color.rgb = BLUE_DARK
        r1.font.name = "Segoe UI"
        p2 = cell.add_paragraph()
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p2.paragraph_format.space_after = Pt(10)
        r2 = p2.add_run(label)
        r2.font.size = Pt(9)
        r2.font.color.rgb = INK_SEC
        r2.font.name = "Segoe UI"
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    return table


def data_table(doc, headers, rows, col_widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    no_table_style_borders(table)
    hdr = table.rows[0].cells
    for i, htext in enumerate(headers):
        set_cell_bg(hdr[i], BLUE_HEX)
        hdr[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = hdr[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT if i == 0 else WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(htext)
        r.font.bold = True
        r.font.size = Pt(9.5)
        r.font.color.rgb = WHITE
        r.font.name = "Segoe UI"
    for ridx, row in enumerate(rows):
        cells = table.add_row().cells
        bg = "F5F8FD" if ridx % 2 == 0 else "FFFFFF"
        for i, val in enumerate(row):
            set_cell_bg(cells[i], bg)
            p = cells[i].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if i == 0 else WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(str(val))
            r.font.size = Pt(9.5)
            r.font.name = "Segoe UI"
            r.font.color.rgb = INK
    if col_widths:
        for row in table.rows:
            for i, w in enumerate(col_widths):
                row.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(6)
    return table


# ---------------------------------------------------------------- build

def build():
    doc = Document()

    normal = doc.styles["Normal"]
    normal.font.name = "Segoe UI"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = INK

    sec = doc.sections[0]
    sec.page_width = Cm(21)
    sec.page_height = Cm(29.7)
    sec.left_margin = Cm(2.2)
    sec.right_margin = Cm(2.2)
    sec.top_margin = Cm(2)
    sec.bottom_margin = Cm(2)

    # ================= COUVERTURE =================
    for _ in range(4):
        doc.add_paragraph()
    band = doc.add_table(rows=1, cols=1)
    band.rows[0].cells[0].width = Cm(16.6)
    set_cell_bg(band.rows[0].cells[0], BLUE_HEX)
    band.rows[0].height = Cm(0.35)
    doc.add_paragraph()

    title_p = doc.add_paragraph()
    title_p.paragraph_format.space_before = Pt(20)
    r = title_p.add_run("Analyse RH DataLendo")
    r.font.size = Pt(34)
    r.font.bold = True
    r.font.color.rgb = INK
    r.font.name = "Segoe UI"

    sub_p = doc.add_paragraph()
    r = sub_p.add_run("Effectifs, performance et turnover — Rapport d'analyse")
    r.font.size = Pt(16)
    r.font.color.rgb = BLUE_DARK
    r.font.name = "Segoe UI"

    for _ in range(6):
        doc.add_paragraph()

    meta = doc.add_paragraph()
    r = meta.add_run(
        "Service Ressources Humaines\n"
        "Présenté à la Direction\n"
        "23 juillet 2026\n\n"
        "Données : 1 500 employés · 10 départements · 18 000 évaluations trimestrielles · 200 départs"
    )
    r.font.size = Pt(11)
    r.font.color.rgb = INK_SEC
    r.font.name = "Segoe UI"

    for _ in range(4):
        doc.add_paragraph()
    conf = doc.add_paragraph()
    r = conf.add_run("CONFIDENTIEL — USAGE INTERNE")
    r.font.size = Pt(9)
    r.font.bold = True
    r.font.color.rgb = MUTED

    doc.add_page_break()

    # ================= SOMMAIRE =================
    heading(doc, "Sommaire", level=1)
    toc_p = doc.add_paragraph()
    run = toc_p.add_run()
    fld_char1 = OxmlElement("w:fldChar")
    fld_char1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = 'TOC \\o "1-2" \\h \\z \\u'
    fld_char2 = OxmlElement("w:fldChar")
    fld_char2.set(qn("w:fldCharType"), "separate")
    fld_char3 = OxmlElement("w:t")
    fld_char3.text = "Clic droit puis « Mettre à jour les champs » pour générer le sommaire."
    fld_char4 = OxmlElement("w:fldChar")
    fld_char4.set(qn("w:fldCharType"), "end")
    run._r.append(fld_char1)
    run._r.append(instr)
    run._r.append(fld_char2)
    run._r.append(fld_char3)
    run._r.append(fld_char4)
    doc.add_page_break()

    # ================= RESUME EXECUTIF =================
    heading(doc, "Résumé exécutif", level=1)
    body(doc, "Photographie des effectifs DataLendo au 23 juillet 2026, à partir de 1 500 employés, "
               "10 départements, 18 000 évaluations trimestrielles (2022-2024) et 200 départs enregistrés.")
    kpi_row(doc, [
        ("1 336", "Employés actifs (89 %)"),
        ("10,9 %", "Turnover global (départs à date)"),
        ("24", "Départs — 12 derniers mois"),
    ])
    kpi_row(doc, [
        ("2 916", "Salaire moyen (actifs)"),
        ("74,5 / 100", "Score de performance moyen"),
        ("49,5 / 50,5", "Départs volontaires / involontaires (%)"),
    ])
    body(doc, "Points saillants :", bold=True, space_after=4)
    bullet(doc, " concentrent le turnover le plus élevé (14,0 % et 13,8 %), à comparer à 7,9 % pour les Ressources Humaines.",
           bold_lead="Opérations et Direction Générale ")
    bullet(doc, " des employés actifs (658 personnes) ont plus de 5 ans d'ancienneté : un socle de compétences à sécuriser.",
           bold_lead="49 % ")
    bullet(doc, " sont en catégorie de performance faible (score moyen < 70) — la population prioritaire pour un plan d'accompagnement RH.",
           bold_lead="257 employés (17 %) ")
    bullet(doc, " entre départements, alors que la performance moyenne est quasi identique partout (écart de 1,2 point seulement).",
           bold_lead="Écart de salaire moyen de 14 % ")
    doc.add_page_break()

    # ================= 1. EFFECTIFS & TURNOVER =================
    heading(doc, "1. Effectifs et turnover", level=1)

    heading(doc, "1.1 Effectifs actifs et départs récents", level=2)
    body(doc, "1 336 employés sont actuellement actifs sur les 1 500 jamais enregistrés dans le système "
               "(un employé est considéré actif si sa date de départ est vide ou postérieure à aujourd'hui — "
               "voir Section 7, Hypothèses). 24 départs ont été enregistrés sur les 12 derniers mois.")

    heading(doc, "1.2 Turnover par département", level=2)
    body(doc, "Le taux de turnover rapporte le nombre de départs déjà survenus à l'effectif total ayant "
               "jamais travaillé dans le département (actifs + partis).")
    picture(doc, "turnover_dept.png", width_cm=15.5)
    caption(doc, "Opérations, Direction Générale et Juridique dépassent 12 % de turnover ; Ressources Humaines est le plus stable (7,9 %).")

    heading(doc, "1.3 Départs volontaires vs involontaires", level=2)
    picture(doc, "volontaire_involontaire.png", width_cm=15.5)
    caption(doc, "Répartition quasi équilibrée sur les 200 départs enregistrés — à questionner avec les managers "
                 "(fins de période d'essai, réorganisations, performance).")

    heading(doc, "1.4 Départements qui recrutent le plus", level=2)
    rows10 = read_csv("q10.csv")
    data_table(doc, ["Département", "Recrutements (2019-2023)", "Moyenne / an"],
               [[r["nom_departement"], r["nb_recrutements_total"], r["recrutements_par_an_moyen"]] for r in rows10])
    doc.add_page_break()

    # ================= 2. REMUNERATION =================
    heading(doc, "2. Rémunération", level=1)
    heading(doc, "2.1 Salaire moyen par département (employés actifs)", level=2)
    picture(doc, "salary_dept.png", width_cm=15.5)
    caption(doc, "Direction Générale (3 099) et Marketing (2 725) marquent les deux extrêmes — un écart de 14 % "
                 "non expliqué par la performance (voir section 3).")

    heading(doc, "2.2 Ancienneté", level=2)
    body(doc, "658 employés actifs sur 1 336 (49 %) ont plus de 5 ans d'ancienneté. La liste complète est "
               "disponible dans output/q5.csv (658 lignes).")

    rows12 = read_csv("q12.csv")
    heading(doc, "2.3 Distribution des postes par ancienneté", level=2)
    data_table(doc, ["Poste", "< 1 an", "1-3 ans", "3-5 ans", "5 ans +", "Total"],
               [[r["poste"], r["moins_1_an"], r["entre_1_et_3_ans"], r["entre_3_et_5_ans"], r["plus_de_5_ans"], r["total"]] for r in rows12])
    caption(doc, "Tous les postes affichent une pyramide d'ancienneté similaire, majoritairement 3 ans et plus — "
                 "cohérent avec la bonne rétention observée (Section 4).")
    doc.add_page_break()

    # ================= 3. PERFORMANCE =================
    heading(doc, "3. Performance", level=1)
    heading(doc, "3.1 Classement des départements", level=2)
    body(doc, "Moyenne des scores de performance valides (voir vue performances_valides, Section 7) sur les 12 trimestres 2022-2024.")
    picture(doc, "perf_dept.png", width_cm=15.5)
    caption(doc, "Les écarts entre départements sont faibles (1,2 point entre le premier et le dernier) : la performance "
                 "est globalement homogène à l'échelle de l'entreprise.")

    heading(doc, "3.2 Tendance trimestrielle globale (2022-2024)", level=2)
    picture(doc, "trend_performance.png", width_cm=16)
    caption(doc, "Le score moyen global oscille entre 73,6 et 75,0 sur 12 trimestres : pas de dérive, tendance stable.")
    doc.add_page_break()

    heading(doc, "3.3 Top 10 des employés — 3 derniers trimestres disponibles", level=2)
    rows7 = read_csv("q7.csv")
    data_table(doc, ["Employé", "Département", "Score moyen"],
               [[r["nom"], r["nom_departement"], r["score_moyen_3_derniers_trimestres"]] for r in rows7])

    heading(doc, "3.4 Employés les moins performants (actifs)", level=2)
    rows8 = read_csv("q8.csv")
    data_table(doc, ["Employé", "Département", "Score moyen"],
               [[r["nom"], r["nom_departement"], r["score_moyen"]] for r in rows8])
    caption(doc, "Ces 10 employés sont répartis sur 7 départements différents : un accompagnement individuel est "
                 "plus adapté qu'un plan par département.")

    heading(doc, "3.5 Segmentation des employés par niveau de performance", level=2)
    picture(doc, "segmentation.png", width_cm=15.5)
    caption(doc, "257 employés (17 %) sont en catégorie « faible » — la population prioritaire pour un plan d'accompagnement RH.")

    heading(doc, "3.6 Feedback manquant sur l'année la plus récente", level=2)
    body(doc, "0 employé actif sans évaluation valide en 2024 (dernière année disponible dans les données de "
               "performance — voir hypothèse en Section 7).")
    doc.add_page_break()

    # ================= 4. RETENTION & COHORTES =================
    heading(doc, "4. Rétention et cohortes d'embauche", level=1)
    picture(doc, "retention_cohorte.png", width_cm=14.5)
    rows9 = read_csv("q9.csv")
    data_table(doc, ["Cohorte", "Effectif", "Actifs", "Taux de rétention"],
               [[r["cohorte_embauche"], r["effectif_cohorte"], r["actifs"], r["taux_retention_pct"] + " %"] for r in rows9])
    caption(doc, "La rétention est bonne et stable (85-94 %). La cohorte 2023 affiche le meilleur taux (94,4 %) mais "
                 "reste jeune : à confirmer sur les prochains trimestres avant de la présenter comme un succès durable.")
    doc.add_page_break()

    # ================= 5. TABLEAU DE SYNTHESE KPI =================
    heading(doc, "5. Tableau de synthèse des KPI par département et cohorte", level=1)
    body(doc, "Vue croisée complète (10 départements x 5 cohortes = 50 lignes) disponible dans output/q15.csv. "
               "Extrait ci-dessous : moyennes par département, toutes cohortes confondues.")
    rows15 = read_csv("q15.csv")
    agg = {}
    for r in rows15:
        d = r["nom_departement"]
        a = agg.setdefault(d, {"effectif": 0, "actifs": 0, "sal": [], "score": []})
        a["effectif"] += int(r["effectif"])
        a["actifs"] += int(r["actifs"])
        a["sal"].append(float(r["salaire_moyen"]))
        a["score"].append(float(r["score_moyen_perf"]))
    table_rows = []
    for d, a in sorted(agg.items(), key=lambda kv: -kv[1]["effectif"]):
        retention = round(100 * a["actifs"] / a["effectif"], 1)
        sal_avg = round(sum(a["sal"]) / len(a["sal"]))
        score_avg = round(sum(a["score"]) / len(a["score"]), 1)
        table_rows.append([d, a["effectif"], a["actifs"], f"{retention} %", f"{sal_avg:,}".replace(",", " "), score_avg])
    data_table(doc, ["Département", "Effectif total", "Actifs", "Rétention", "Salaire moyen", "Score moyen"], table_rows)
    doc.add_page_break()

    # ================= 6. RECOMMANDATIONS =================
    heading(doc, "6. Recommandations RH", level=1)
    recs = [
        ("Cibler la rétention sur Opérations et la Direction Générale — ",
         "(turnover 14,0 % et 13,8 %, les deux plus élevés) : mener des entretiens de départ structurés pour "
         "objectiver les causes avant d'étendre les actions aux autres départements."),
        ("Vérifier l'équilibre volontaire/involontaire (50/50) — ",
         "un taux de départs involontaires aussi élevé questionne le processus de recrutement (matching) ou le "
         "pilotage de la performance en cours d'année — à croiser avec le segment « performance faible »."),
        ("Sécuriser les 658 employés à plus de 5 ans d'ancienneté — ",
         "(49 % des actifs) : ce socle concentre la mémoire métier ; prévoir un plan de transmission de "
         "compétences et surveiller leur satisfaction."),
        ("Accompagner les 257 employés en catégorie « performance faible » — ",
         "avec une attention particulière aux 10 scores les plus bas, répartis sur 7 départements : un programme "
         "individuel de coaching est plus adapté qu'un plan par département."),
        ("Revoir l'équité salariale Marketing/Opérations vs Direction Générale/Finance — ",
         "l'écart de 14 % entre départements, combiné à une performance quasi identique, ne semble pas justifié."),
        ("Suivre la cohorte 2023 — ",
         "dont la rétention (94 %) est la meilleure mais encore jeune : confirmer sur les 2-3 prochains trimestres."),
        ("Fiabiliser la donnée RH — ",
         "corriger les anomalies identifiées en Section 7 (dates de départ futures, évaluations hors période "
         "d'emploi) pour fiabiliser les prochains reportings."),
    ]
    for lead, rest in recs:
        bullet(doc, rest, bold_lead=lead)
    doc.add_page_break()

    # ================= 7. LIMITES & HYPOTHESES =================
    heading(doc, "7. Limites des données et hypothèses", level=1)
    body(doc, "Points identifiés lors de l'exploration des données et documentés pour transparence "
               "(méthodologie complète dans le README.md du dépôt technique) :", space_after=8)
    bullet(doc, "36 des 200 départs enregistrés (18 %) ont une date de départ postérieure à aujourd'hui "
                "(jusqu'en 2029). Ils ont été traités comme toujours actifs (hypothèse la plus prudente).",
           bold_lead="Dates de départ futures — ")
    bullet(doc, "3 430 des 18 000 lignes de performances (19 %) correspondent à des évaluations antérieures à "
                "l'embauche ou postérieures au départ. Elles ont été exclues de toutes les analyses de performance.",
           bold_lead="Évaluations hors période d'emploi — ")
    bullet(doc, "les évaluations de performance s'arrêtent au T4 2024. La question « feedback cette année » a "
                "donc été calculée sur 2024, dernière année disponible.",
           bold_lead="Décalage temporel du dataset — ")
    bullet(doc, "les montants (800-5000) sont vraisemblablement une unité simplifiée (ex. milliers d'euros) ; "
                "à confirmer avec la source avant toute diffusion externe.",
           bold_lead="Salaires — ")

    add_page_number_footer(sec)

    out_path = ROOT / "Rapport_RH_DataLendo.docx"
    doc.save(out_path)
    print(f"Rapport genere : {out_path}")


if __name__ == "__main__":
    build()
