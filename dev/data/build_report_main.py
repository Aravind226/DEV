"""
Merge all report parts into a single .docx report following the DEV-AAT.docx template.
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # repo root
sys.path.insert(0, os.path.join(ROOT, "dev", "data"))

REPORT_IMAGES = os.path.join(ROOT, "outputs", "report_images")
EXISTING_FIGURES = os.path.join(ROOT, "outputs", "reports", "figures")

from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

# Import part modules
import build_report_part2 as p2
import build_report_part3 as p3
import build_report_part4 as p4


def main():
    doc = Document()

    # Base styles
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    for section in doc.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)

    # ---- Part 1 content (inlined) ----
    def add_para(text, size=12, bold=False, italic=False, align="justify", space_after=6, font="Times New Roman"):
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

    def add_heading(text, size=18, align="center"):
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

    def add_subheading(text, size=14, align="left"):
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

    def add_image(path, width_inches=6.0, caption=None, caption_size=12):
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

    def add_page_break():
        doc.add_page_break()

    # Title page
    add_para("VISVESVARAYA TECHNOLOGICAL UNIVERSITY", size=16, bold=True, align="center", space_after=2)
    add_para("“JnanaSangama”, Belgaum -590014, Karnataka.", size=12, align="center", space_after=18)
    add_para("AAT PROJECT REPORT", size=18, bold=True, align="center", space_after=10)
    add_para("on", size=14, align="center", space_after=10)
    add_para("DATA EXPLORATION AND VISUALIZATION OF ELECTRIC VEHICLE CHARGING INFRASTRUCTURE ACROSS INDIA", size=16, bold=True, align="center", space_after=18)
    add_para("Submitted by", size=14, align="center", space_after=8)
    add_para("NAME1 (USN)", size=12, align="center", space_after=2)
    add_para("NAME2 (USN)", size=12, align="center", space_after=2)
    add_para("NAME3 (USN)", size=12, align="center", space_after=2)
    add_para("NAME4 (USN)", size=12, align="center", space_after=18)
    add_para("Under the Guidance of", size=14, align="center", space_after=8)
    add_para("Prof. Arpitha", size=12, bold=True, align="center", space_after=2)
    add_para("Assistant Professor, BMSCE", size=12, align="center", space_after=18)
    add_para("in partial fulfillment for the award of the degree of", size=12, align="center", space_after=4)
    add_para("BACHELOR OF ENGINEERING", size=14, bold=True, align="center", space_after=2)
    add_para("in", size=12, align="center", space_after=2)
    add_para("COMPUTER SCIENCE AND ENGINEERING", size=14, bold=True, align="center", space_after=18)
    add_para("B. M. S. COLLEGE OF ENGINEERING", size=14, bold=True, align="center", space_after=2)
    add_para("(Autonomous Institution under VTU)", size=12, align="center", space_after=2)
    add_para("BENGALURU-560019", size=12, align="center", space_after=2)
    add_para("(Affiliated To Visvesvaraya Technological University, Belgaum)", size=12, align="center", space_after=18)
    add_para("Sep-2026 to Jan-2027", size=12, align="center", space_after=10)
    add_page_break()

    # Certificate
    add_heading("CERTIFICATE", size=16, align="center")
    add_para("This is to certify that the project work entitled \"DATA EXPLORATION AND VISUALIZATION OF ELECTRIC VEHICLE CHARGING INFRASTRUCTURE ACROSS INDIA\" carried out by NAME1 (USN), NAME2 (USN), NAME3 (USN) AND NAME4 (USN) who are bonafide students of B. M. S. College of Engineering. It is in partial fulfillment for the award of Bachelor of Engineering in Computer Science and Engineering of the Visvesvaraya Technological University, Belgaum during the year 2025-26. The AAT report has been approved as it satisfies the academic requirements in respect of Data Exploration and Visualization (23CS5PCDEV) work prescribed for the said degree.", size=12, align="justify", space_after=14)
    add_para("Signature of the Guide", size=12, align="left", space_after=2)
    add_para("Prof. Arpitha", size=12, bold=True, align="left", space_after=2)
    add_para("Assistant Professor", size=12, align="left", space_after=2)
    add_para("BMSCE, Bengaluru", size=12, align="left", space_after=14)
    add_page_break()

    # Parts 2-4
    p2.build_part2(doc, REPORT_IMAGES, EXISTING_FIGURES)
    p3.build_part3(doc, REPORT_IMAGES, EXISTING_FIGURES)
    p4.build_part4(doc, REPORT_IMAGES, EXISTING_FIGURES)

    out_path = os.path.join(ROOT, "DEV-AAT_Final_Report.docx")
    doc.save(out_path)
    print(f"Report saved to: {out_path}")


if __name__ == "__main__":
    main()
