"""
Generate the AAT Project Report (.docx) — Part 2.
Table of Contents, Abstract, Introduction, Problem Statement, Objectives.
"""

import os
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # repo root

doc = Document(ROOT + "/dev/data/_report_base.docx") if os.path.exists(ROOT + "/dev/data/_report_base.docx") else None

# We will build a fresh document combining part1 + part2 in the final merge script.
# This module defines reusable helpers and the part-2 content as a function.

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn


def setup_styles(doc):
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    for section in doc.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)


def add_para(doc, text, size=12, bold=False, italic=False, align="justify", space_after=6, font="Times New Roman"):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = font
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    p.alignment = {"justify": WD_ALIGN_PARAGRAPH.JUSTIFY,
                   "center": WD_ALIGN_PARAGRAPH.CENTER,
                   "left": WD_ALIGN_PARAGRAPH.LEFT,
                   "right": WD_ALIGN_PARAGRAPH.RIGHT}[align]
    p.paragraph_format.space_after = Pt(space_after)
    return p


def add_heading(doc, text, size=18, align="center"):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    run.bold = True
    p.alignment = {"center": WD_ALIGN_PARAGRAPH.CENTER,
                   "left": WD_ALIGN_PARAGRAPH.LEFT}[align]
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(12)
    return p


def add_subheading(doc, text, size=14, align="left"):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    run.bold = True
    p.alignment = {"left": WD_ALIGN_PARAGRAPH.LEFT,
                   "center": WD_ALIGN_PARAGRAPH.CENTER}[align]
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(6)
    return p


def add_image(doc, path, width_inches=6.0, caption=None, caption_size=12):
    if not os.path.exists(path):
        print(f"WARNING: image not found: {path}")
        return
    from docx.shared import Inches as In
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(path, width=In(width_inches))
    if caption:
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = cap.add_run(caption)
        run.font.name = "Times New Roman"
        run.font.size = Pt(caption_size)
        run.italic = True
        cap.paragraph_format.space_after = Pt(10)


def add_page_break(doc):
    doc.add_page_break()


def build_part2(doc, REPORT_IMAGES, EXISTING_FIGURES):
    # ---- Table of Contents ----
    add_heading(doc, "TABLE OF CONTENTS", size=16, align="center")
    toc_items = [
        ("1. Abstract", ""),
        ("2. Introduction", ""),
        ("3. Problem Statement", ""),
        ("4. Objectives", ""),
        ("5. Dataset Description and Data Acquisition", ""),
        ("6. Tools and Technologies Used", ""),
        ("7. Data Preprocessing and Preparation", ""),
        ("8. Exploratory Data Analysis and Data Visualisation", ""),
        ("9. SDG (Sustainable Development Goal) Report", ""),
        ("10. Conclusion", ""),
        ("11. References", ""),
    ]
    for topic, _ in toc_items:
        add_para(doc, topic, size=12, align="left", space_after=4)
    add_page_break(doc)

    # =====================================================================
    # 1. ABSTRACT
    # =====================================================================
    add_heading(doc, "1. ABSTRACT", size=18, align="center")
    add_para(doc, "This project explores and visualizes Electric Vehicle (EV) charging infrastructure and EV registration data across India. The analysis is based on a dataset of EV registrations and charging station records, expanded through synthetic data generation to 7,000 RTO (Regional Transport Office) records spanning 36 states and Union Territories. The project investigates the distribution of EV registrations, charging infrastructure availability, and the infrastructure gap measured as EVs per connector across states.", size=12, align="justify", space_after=6)
    add_para(doc, "The topic is relevant given India's push toward electric mobility under the FAME-II scheme and national EV targets. Understanding regional disparities in charging infrastructure helps identify priority areas for investment.", size=12, align="justify", space_after=6)
    add_para(doc, "The dataset comprises vehicle registration records and charging infrastructure records sourced from government portals, augmented with geocoded RTO locations. Tools used include Python, pandas, matplotlib, seaborn, plotly, and folium for data processing, statistical analysis, and interactive visualization.", size=12, align="justify", space_after=6)
    add_para(doc, "Key insights include the concentration of EV registrations in Tamil Nadu, Uttar Pradesh, and Maharashtra; a national average of ~82.5 EVs per charging connector indicating significant infrastructure gaps in several states; and a near-even split between Pure EV (~52.7%) and Electric BOV (~47.3%) registrations. The analysis concludes that while EV adoption is growing rapidly, charging infrastructure distribution remains uneven and requires targeted intervention.", size=12, align="justify", space_after=6)
    add_page_break(doc)

    # =====================================================================
    # 2. INTRODUCTION
    # =====================================================================
    add_heading(doc, "2. INTRODUCTION", size=18, align="center")
    add_para(doc, "Electric vehicles represent a critical transition in India's transportation sector, offering reduced carbon emissions, lower operating costs, and decreased dependence on fossil fuels. With the Government of India's FAME-II (Faster Adoption and Manufacturing of Electric Vehicles) scheme and state-level EV policies, EV adoption has accelerated across the country. However, the success of this transition depends not only on vehicle adoption but also on the availability and distribution of charging infrastructure.", size=12, align="justify", space_after=6)
    add_para(doc, "The importance of this topic in today's society stems from rising urban air pollution, climate change commitments, and the need for sustainable mobility solutions. States with high EV adoption but inadequate charging infrastructure face range anxiety and slower adoption rates, while states with balanced infrastructure see healthier growth.", size=12, align="justify", space_after=6)
    add_para(doc, "The problem this project explores is the imbalance between EV registration growth and charging infrastructure deployment across Indian states and Union Territories. By analyzing registration and infrastructure data at the RTO level, this project identifies regions with critical infrastructure gaps.", size=12, align="justify", space_after=6)
    add_para(doc, "Data exploration and visualization are essential for this topic because they reveal spatial patterns, correlations between registrations and infrastructure, and outliers that raw data cannot communicate. Visualizations enable policymakers to prioritize charging station deployment where the EVs-per-connector ratio is highest.", size=12, align="justify", space_after=6)
    add_page_break(doc)

    # =====================================================================
    # 3. PROBLEM STATEMENT
    # =====================================================================
    add_heading(doc, "3. PROBLEM STATEMENT", size=18, align="center")
    add_para(doc, "Despite rapid growth in EV registrations across India, charging infrastructure is unevenly distributed across states and Union Territories. Several states with high EV registration counts have insufficient charging connectors per vehicle, creating barriers to further adoption. The problem this project investigates is: How is EV charging infrastructure distributed relative to EV registrations across Indian states, and which regions face the most critical infrastructure gaps? Addressing this question requires analyzing registration volumes, charger types, connector counts, and geospatial distribution of RTOs.", size=12, align="justify", space_after=6)
    add_page_break(doc)

    # =====================================================================
    # 4. OBJECTIVES
    # =====================================================================
    add_heading(doc, "4. OBJECTIVES", size=18, align="center")
    objectives = [
        "To derive meaningful conclusions from the EV registration and charging infrastructure dataset.",
        "To identify patterns in EV registrations across Indian states and Union Territories.",
        "To determine which factors influence EV adoption and charging infrastructure deployment.",
        "To identify significant trends and relationships between registrations and infrastructure.",
        "To obtain insights through visualization of charging infrastructure distribution.",
        "To analyze the distribution of individual numerical variables (univariate analysis).",
        "To explore the frequency of categorical variables such as state and charger type.",
        "To compute mean, median, mode, standard deviation, minimum, and maximum of key variables.",
        "To explore bivariate relationships between EV registrations and charging connectors.",
        "To perform multivariate analysis using correlation heatmaps among registration and infrastructure variables.",
    ]
    for i, obj in enumerate(objectives, 1):
        add_para(doc, f"{i}. {obj}", size=12, align="left", space_after=4)
    add_page_break(doc)

print("Part 2 helpers and content function defined.")
