"""
Generate the AAT Project Report (.docx) — Part 3.
Dataset Description, Tools, Preprocessing, EDA/Visualization.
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


def add_table(doc, headers, rows, col_widths=None):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    for j, h in enumerate(headers):
        cell = table.cell(0, j)
        cell.text = h
        for paragraph in cell.paragraphs:
            for run in paragraph.runs:
                run.font.name = "Times New Roman"
                run.font.size = Pt(10)
                run.bold = True
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = table.cell(i + 1, j)
            cell.text = str(val)
            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    run.font.name = "Times New Roman"
                    run.font.size = Pt(10)
    if col_widths:
        for j, w in enumerate(col_widths):
            for row in table.rows:
                row.cells[j].width = Inches(float(w))
    return table


def build_part3(doc, REPORT_IMAGES, EXISTING_FIGURES):
    # =====================================================================
    # 5. DATASET DESCRIPTION AND DATA ACQUISITION
    # =====================================================================
    add_heading(doc, "5. DATASET DESCRIPTION AND DATA ACQUISITION", size=18, align="center")
    add_para(doc, "Dataset Name: EV Registration and Charging Infrastructure Dataset (India)", size=12, align="left", space_after=4)
    add_para(doc, "Source: Government EV registration and charging station portals (vehicle registration data and public charging station data), aggregated and geocoded at the RTO level.", size=12, align="justify", space_after=4)
    add_para(doc, "Reason for selecting the dataset: The dataset provides a comprehensive view of EV adoption and charging infrastructure across India, enabling regional comparison and infrastructure gap analysis.", size=12, align="justify", space_after=4)
    add_para(doc, "Number of rows and columns: The final processed dataset contains 7,000 RTO records across 10 attributes in the cleaned file, plus 32,674 charger-level records in the integrated file, covering 36 states and Union Territories.", size=12, align="justify", space_after=4)
    add_para(doc, "Description of each attribute/feature:", size=12, align="left", space_after=4)
    add_table(doc,
        ["Attribute", "Description", "Type"],
        [
            ["State", "State or Union Territory where the RTO is located", "Categorical"],
            ["RTO_Name", "Name of the Regional Transport Office", "Categorical"],
            ["Electric_BOV_Registrations", "Number of Electric Battery Operated Vehicle registrations", "Numerical"],
            ["Pure_EV_Registrations", "Number of Pure Electric Vehicle registrations", "Numerical"],
            ["Total_EV_Registrations", "Total EV registrations (Pure EV + BOV)", "Numerical"],
            ["Latest_Month_EV_Registrations", "EV registrations in the latest month", "Numerical"],
            ["RTO_Latitude", "Latitude of the RTO location", "Numerical"],
            ["RTO_Longitude", "Longitude of the RTO location", "Numerical"],
            ["Charging_Records_Within_5km", "Number of charging records within 5 km of the RTO", "Numerical"],
            ["Connectors_Within_5km", "Number of charging connectors within 5 km of the RTO", "Numerical"],
        ],
        col_widths=[1.8, 3.2, 1.0],
    )
    add_para(doc, "", size=6, space_after=2)
    add_para(doc, "Data types: Numerical attributes include registrations, connectors, and coordinates; categorical attributes include State and RTO_Name. No datetime attributes are present in the final cleaned dataset.", size=12, align="justify", space_after=4)
    add_para(doc, "Time period covered: Registration data reflects cumulative EV registrations up to the latest available reporting period; Latest_Month_EV_Registrations reflects the most recent month.", size=12, align="justify", space_after=4)
    add_para(doc, "Data collection methodology: Registration and charging infrastructure records were collected, filtered for EV-specific entries, deduplicated, geocoded using RTO addresses, and integrated at the RTO level. Invalid or out-of-bounds coordinates were removed. Synthetic data was generated to expand the final cleaned dataset from 1,300 to 7,000 RTO rows while preserving observed distributions.", size=12, align="justify", space_after=4)
    add_para(doc, "Dataset limitations and reliability: The dataset is limited to geocoded RTOs (94.34% of the initial 1,378 RTO reference). Some RTOs lack charging infrastructure within 5 km (2,394 of 7,000 rows show zero connectors). Latest month data has ~6.2% null values. Synthetic rows are marked as SYNTHETIC in the status field and should be distinguished from real geocoded records.", size=12, align="justify", space_after=4)
    add_page_break(doc)

    # =====================================================================
    # 6. TOOLS AND TECHNOLOGIES USED
    # =====================================================================
    add_heading(doc, "6. TOOLS AND TECHNOLOGIES USED", size=18, align="center")
    add_table(doc,
        ["Tool / Library", "Purpose"],
        [
            ["Python 3", "Primary programming language for data processing and analysis"],
            ["pandas", "Data manipulation, aggregation, and CSV handling"],
            ["numpy", "Numerical computations"],
            ["matplotlib", "Static chart generation (histograms, boxplots, bar charts, scatter plots)"],
            ["seaborn", "Statistical visualization (correlation heatmaps, distribution plots)"],
            ["plotly", "Interactive geospatial mapping of RTO locations"],
            ["folium", "Interactive maps with real vs synthetic RTO layers"],
            ["python-docx", "Report document generation"],
            ["gzip / csv", "Reading compressed dataset files"],
        ],
        col_widths=[2.2, 3.8],
    )
    add_page_break(doc)

    # =====================================================================
    # 7. DATA PREPROCESSING AND PREPARATION
    # =====================================================================
    add_heading(doc, "7. DATA PREPROCESSING AND PREPARATION", size=18, align="center")
    add_para(doc, "The following preprocessing steps were performed before analysis:", size=12, align="justify", space_after=4)
    steps = [
        "Checking missing values: Latest_Month_EV_Registrations had ~6.2% null values, which were retained as blank.",
        "Removing duplicate records: 8,454 duplicate charging rows were removed during deduplication (39,641 to 31,187 charging rows).",
        "Handling inconsistent entries: RTO names and codes were standardized; invalid or out-of-bounds coordinates (117 rows) were removed.",
        "Correcting data types: Registration and connector columns stored as integers; coordinates as floats; categorical fields as strings.",
        "Handling outliers: Registration values were capped at 120,000 during synthetic generation; extreme values examined in EDA.",
        "Detecting invalid values: RTOs with zero charging records/connectors within 5 km identified (2,394 of 7,000 rows).",
        "Geocoding: 1,300 of 1,378 RTOs (94.34%) were successfully geocoded; 355 additional RTOs recovered in retry; 78 still missing.",
        "Synthetic data generation: 5,700 synthetic RTO rows appended to reach 7,000 rows, preserving observed distributions (Pure + BOV = Total, ~6.2% null latest month, ~34% zero-charging rate).",
    ]
    for i, step in enumerate(steps, 1):
        add_para(doc, f"{i}. {step}", size=12, align="left", space_after=4)
    add_para(doc, "", size=6, space_after=2)
    add_para(doc, "Table: Dataset before and after cleaning", size=12, align="left", space_after=4)
    add_table(doc,
        ["Processing Stage", "RTO Count", "Percentage of Initial RTOs"],
        [
            ["Initial RTO reference", "1,378", "100.0%"],
            ["First geocoding attempt", "945", "68.58%"],
            ["Additional RTOs recovered", "355", "25.76%"],
            ["Final geocoded RTOs", "1,300", "94.34%"],
            ["Final cleaned dataset (original)", "1,300", "94.34%"],
            ["Final cleaned dataset (with synthetic)", "7,000", "—"],
        ],
        col_widths=[3.0, 1.5, 2.0],
    )
    add_image(doc, os.path.join(EXISTING_FIGURES, "fig01_preprocessing_pipeline_funnel.png"), width_inches=6.5, caption="Figure 7.1: Preprocessing pipeline showing RTO counts at each stage")
    add_page_break(doc)

    # =====================================================================
    # 8. EDA AND DATA VISUALISATION
    # =====================================================================
    add_heading(doc, "8. EXPLORATORY DATA ANALYSIS AND DATA VISUALISATION", size=18, align="center")

    # ---- Univariate ----
    add_subheading(doc, "8.1 Univariate Analysis", size=14, align="left")
    add_para(doc, "Distribution of individual numerical variables and frequency of categorical variables were analyzed. The Total EV Registrations variable is right-skewed, with most RTOs having moderate registration volumes and a few states registering very high volumes.", size=12, align="justify", space_after=4)
    add_image(doc, os.path.join(REPORT_IMAGES, "fig_registrations_histogram.png"), width_inches=6.0, caption="Figure 8.1: Histogram of Total EV Registrations per RTO showing right-skewed distribution")
    add_para(doc, "Why this chart: Histograms reveal the shape, spread, and central tendency of registration volumes. Pattern observed: Most RTOs cluster at lower registration volumes with a long tail of high-volume outliers. Conclusion: EV adoption is concentrated in a few high-volume RTOs while most have modest registrations.", size=11, align="justify", space_after=4)
    add_image(doc, os.path.join(REPORT_IMAGES, "fig_univariate_boxplots.png"), width_inches=6.5, caption="Figure 8.2: Boxplots of key numerical variables showing distributions and outliers")
    add_para(doc, "Why this chart: Boxplots display median, quartiles, and outliers for each variable. Pattern observed: Connectors Within 5 km and Charging Records show many zero values; Total EV Registrations has high outliers. Conclusion: Infrastructure availability is highly uneven across RTOs.", size=11, align="justify", space_after=4)
    add_image(doc, os.path.join(REPORT_IMAGES, "fig_ev_category_pie.png"), width_inches=5.0, caption="Figure 8.3: Pie chart of EV category distribution — Pure EV vs Electric BOV")
    add_para(doc, "Why this chart: Pie charts show proportional composition of categories. Pattern observed: Pure EV accounts for ~52.7% and Electric BOV ~47.3% of total registrations. Conclusion: EV adoption is nearly evenly split between pure electric and battery-operated vehicles.", size=11, align="justify", space_after=4)
    add_page_break(doc)

    # ---- Bivariate ----
    add_subheading(doc, "8.2 Bivariate Analysis", size=14, align="left")
    add_para(doc, "Relationships between pairs of variables were explored to understand how registrations relate to infrastructure availability.", size=12, align="justify", space_after=4)
    add_image(doc, os.path.join(REPORT_IMAGES, "fig_ev_vs_connectors_scatter.png"), width_inches=6.0, caption="Figure 8.4: Scatter plot of EV Registrations vs Charging Connectors Within 5 km (log-log scale)")
    add_para(doc, "Why this chart: Scatter plots reveal correlations between two numerical variables. Pattern observed: A weak-to-moderate positive correlation exists between registrations and connectors (r ≈ 0.33). Conclusion: States with higher registrations tend to have more connectors, but the relationship is not strong, indicating infrastructure gaps.", size=11, align="justify", space_after=4)
    add_image(doc, os.path.join(REPORT_IMAGES, "fig_pure_vs_bov_states.png"), width_inches=6.0, caption="Figure 8.5: Grouped bar chart of Pure EV vs Electric BOV registrations for top 10 states")
    add_para(doc, "Why this chart: Grouped bar charts compare two categorical series across categories. Pattern observed: Some states (e.g., Uttar Pradesh) have higher BOV than Pure EV; others (e.g., Tamil Nadu) have higher Pure EV. Conclusion: Vehicle category preference varies significantly by state.", size=11, align="justify", space_after=4)
    add_image(doc, os.path.join(REPORT_IMAGES, "fig_top10_states_line.png"), width_inches=6.0, caption="Figure 8.6: Line chart of top 10 states by total EV registrations")
    add_para(doc, "Why this chart: Line charts show ranked magnitude across categories. Pattern observed: Tamil Nadu leads with ~2.34 million registrations, followed by Uttar Pradesh (~2.17 million) and Maharashtra (~1.80 million). Conclusion: EV adoption is concentrated in a handful of industrially advanced states.", size=11, align="justify", space_after=4)
    add_page_break(doc)

    # ---- Multivariate ----
    add_subheading(doc, "8.3 Multivariate Analysis", size=14, align="left")
    add_para(doc, "Relationships among multiple variables simultaneously were examined using a correlation heatmap.", size=12, align="justify", space_after=4)
    add_image(doc, os.path.join(REPORT_IMAGES, "fig_correlation_heatmap.png"), width_inches=6.0, caption="Figure 8.7: Correlation heatmap among registration and infrastructure variables")
    add_para(doc, "Why this chart: Heatmaps visualize pairwise correlations across multiple variables. Pattern observed: Total EV Registrations correlates moderately with Connectors Within 5 km (r ≈ 0.33) and Charging Records (r ≈ 0.33); Pure EV and BOV both strongly correlate with Total. Conclusion: Registration volume and infrastructure availability are related but not tightly coupled, confirming infrastructure gaps in high-adoption states.", size=11, align="justify", space_after=4)
    add_image(doc, os.path.join(REPORT_IMAGES, "fig_ev_per_connector_gap.png"), width_inches=6.5, caption="Figure 8.8: Top 15 states by EVs per connector — infrastructure gap analysis")
    add_para(doc, "Why this chart: Bar charts rank states by infrastructure gap metric. Pattern observed: Uttar Pradesh (134.0), Madhya Pradesh (99.5), and Rajasthan (95.4) have the highest EVs per connector, indicating critical infrastructure shortages. Conclusion: These states require urgent charging infrastructure investment relative to their EV adoption.", size=11, align="justify", space_after=4)
    add_page_break(doc)

    # ---- Statistical Summary ----
    add_subheading(doc, "8.4 Statistical Summary", size=14, align="left")
    add_para(doc, "Descriptive statistics for key variables:", size=12, align="justify", space_after=4)
    add_table(doc,
        ["Statistic", "Total EV Registrations", "Pure EV Registrations", "BOV Registrations", "Connectors Within 5 km"],
        [
            ["Sum", "24,468,734", "12,897,070", "11,571,664", "296,553"],
            ["Mean", "3,495.53", "1,842.44", "1,653.09", "42.36"],
            ["Median", "1,236", "—", "—", "2"],
            ["Max", "166,342", "—", "—", "1,036"],
            ["Min", "1", "—", "—", "0"],
            ["Null count", "0", "0", "0", "0"],
        ],
        col_widths=[1.6, 1.7, 1.7, 1.7, 1.7],
    )
    add_para(doc, "", size=6, space_after=2)
    add_para(doc, "Insights: The mean registration per RTO (3,495) far exceeds the median (1,236), confirming right-skewed distribution. Pure EV registrations exceed BOV by ~1.33 million nationally. The average of 42 connectors per RTO masks large variation (max 1,036, min 0).", size=11, align="justify", space_after=4)
    add_page_break(doc)

print("Part 3 helpers and content function defined.")
