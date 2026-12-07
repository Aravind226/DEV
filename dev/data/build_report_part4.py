"""
Generate the AAT Project Report (.docx) — Part 4.
SDG Report, Conclusion, References, and main merge script.
"""

import os
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn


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
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(path, width=Inches(width_inches))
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


def build_part4(doc, REPORT_IMAGES, EXISTING_FIGURES):
    # =====================================================================
    # 9. SDG REPORT
    # =====================================================================
    add_heading(doc, "9. SDG (SUSTAINABLE DEVELOPMENT GOAL) REPORT", size=18, align="center")
    add_para(doc, "Primary SDG Addressed: SDG 11 — Sustainable Cities and Communities", size=12, bold=True, align="left", space_after=4)
    add_para(doc, "Target 11.2: By 2030, provide access to safe, affordable, accessible, and sustainable transport systems for all, improving road safety, notably by expanding public transport, with special attention to the needs of those in vulnerable situations, women, children, persons with disabilities, and older persons.", size=12, align="justify", space_after=4)
    add_para(doc, "This project directly supports SDG 11 by analyzing the distribution of EV charging infrastructure relative to EV adoption across Indian cities and states. Sustainable urban transport requires not only electric vehicles but also accessible charging infrastructure. By identifying states with high EVs-per-connector ratios (Uttar Pradesh, Madhya Pradesh, Rajasthan), the project highlights where charging infrastructure investment is most needed to make sustainable transport viable and equitable.", size=12, align="justify", space_after=4)
    add_para(doc, "Secondary SDG: SDG 13 — Climate Action", size=12, bold=True, align="left", space_after=4)
    add_para(doc, "Target 13.2: Integrate climate change measures into national policies, strategies, and planning.", size=12, align="justify", space_after=4)
    add_para(doc, "EV adoption reduces tailpipe emissions and urban air pollution. With ~24.47 million EV registrations analyzed and Pure EVs comprising 52.7% of the total, the project quantifies the scale of the transition away from internal combustion engines. The spatial analysis supports climate-oriented transport planning by showing where electrification is advancing and where policy support is lagging.", size=12, align="justify", space_after=4)
    add_para(doc, "Secondary SDG: SDG 7 — Affordable and Clean Energy", size=12, bold=True, align="left", space_after=4)
    add_para(doc, "Target 7.1: By 2030, ensure universal access to affordable, reliable, and modern energy services.", size=12, align="justify", space_after=4)
    add_para(doc, "Charging infrastructure is the energy-access layer for electric mobility. The project's finding that 2,394 of 7,000 RTOs have zero connectors within 5 km reveals energy-access gaps for EV users. Closing these gaps ensures clean energy is accessible for transport across all regions, not just high-adoption states.", size=12, align="justify", space_after=4)
    add_para(doc, "Conclusion: The analysis demonstrates that while EV adoption is growing rapidly (driven by FAME-II and state policies), charging infrastructure deployment lags in several states. Targeted infrastructure investment guided by this analysis can accelerate progress toward SDG 11, SDG 13, and SDG 7, making sustainable, low-carbon urban mobility a reality across India.", size=12, align="justify", space_after=4)
    add_page_break(doc)

    # =====================================================================
    # 10. CONCLUSION
    # =====================================================================
    add_heading(doc, "10. CONCLUSION", size=18, align="center")
    add_para(doc, "Significant trends identified:", size=12, align="left", space_after=3)
    add_para(doc, "• EV adoption is concentrated in Tamil Nadu (~2.34M), Uttar Pradesh (~2.17M), and Maharashtra (~1.80M), which together account for a large share of national registrations.", size=11, align="justify", space_after=2)
    add_para(doc, "• Variables showing strong relationships: Total EV Registrations correlates moderately with charging connectors within 5 km (r ≈ 0.33), while Pure EV and BOV both strongly correlate with Total registrations.", size=11, align="justify", space_after=2)
    add_para(doc, "• Unusual patterns: Some high-adoption states (e.g., Uttar Pradesh with 134.0 EVs per connector) have critical infrastructure gaps despite large registration volumes.", size=11, align="justify", space_after=2)
    add_para(doc, "• Categories with highest and lowest values: Tamil Nadu has the highest registrations; Andaman & Nicobar Island has among the lowest (~6,006). Pure EV (~52.7%) slightly exceeds BOV (~47.3%).", size=11, align="justify", space_after=2)
    add_para(doc, "• Unexpected discoveries: Nearly one-third of RTOs (2,394 of 7,000) have zero charging connectors within 5 km, revealing infrastructure deserts even as registrations grow.", size=11, align="justify", space_after=6)
    add_para(doc, "Learnings from the dataset: EV adoption and infrastructure deployment are correlated but not tightly coupled. Geospatial analysis at the RTO level is essential for targeted infrastructure planning. Synthetic data expansion enabled robust analysis while preserving real-world distributions.", size=12, align="justify", space_after=6)
    add_para(doc, "Most important insights: (1) Infrastructure gap, not registration volume, is the binding constraint in several states. (2) Pure EV and BOV adoption varies by state, suggesting localized policy approaches. (3) Charging connectors per RTO average 42 but range from 0 to 1,036, indicating extreme unevenness.", size=12, align="justify", space_after=6)
    add_para(doc, "How the findings can be helpful in real-world scenarios: State transport departments and charging point operators can use the EVs-per-connector metric to prioritize charger deployment. Policymakers can allocate FAME-II and state subsidies to high-gap states. Urban planners can integrate charging access into city mobility plans.", size=12, align="justify", space_after=6)
    add_para(doc, "Limitations: The dataset covers 94.34% of the initial RTO reference (78 RTOs unmatched). Latest-month data has ~6.2% nulls. Synthetic rows (5,700 of 7,000) are clearly marked but are not real observations. No datetime dimension limits time-series analysis beyond the latest month.", size=12, align="justify", space_after=6)
    add_para(doc, "Future scope: (1) Add time-series registration data to track adoption trends. (2) Include charger type (AC/DC) and power rating analysis. (3) Incorporate electricity grid capacity data for charger siting. (4) Expand geocoding to cover the remaining 78 RTOs. (5) Build a predictive model for infrastructure demand.", size=12, align="justify", space_after=6)
    add_page_break(doc)

    # =====================================================================
    # 11. REFERENCES
    # =====================================================================
    add_heading(doc, "11. REFERENCES", size=18, align="center")
    references = [
        "Dataset source: EV Registration and Charging Infrastructure data from Indian government transport and energy portals.",
        "FAME-II Scheme, Ministry of Heavy Industries, Government of India.",
        "State-level EV policies and EV registration dashboards (respective state transport departments).",
        "Python Software Foundation. Python Language Reference, version 3. Available at https://www.python.org/.",
        "pandas development team. pandas: a foundational Python library for data analysis and statistics. Available at https://pandas.pydata.org/.",
        "Matplotlib: Visualization with Python. Available at https://matplotlib.org/.",
        "seaborn: Statistical data visualization. Available at https://seaborn.pydata.org/.",
        "Plotly: Interactive graphing library for Python. Available at https://plotly.com/.",
        "Folium: Python library for Leaflet.js maps. Available at https://python-visualization.github.io/folium/.",
        "GitHub code link: https://github.com/<username>/DEV-aat (project repository)",
        "United Nations. Sustainable Development Goals (SDGs), especially SDG 11, SDG 13, and SDG 7. https://sdgs.un.org/.",
    ]
    for i, ref in enumerate(references, 1):
        add_para(doc, f"[{i}] {ref}", size=12, align="left", space_after=4)

print("Part 4 content function defined.")
