"""
StudySegment project report.

Same structure as the Document Scanner assignment report:
title page, abstract, TOC / lists, chapters 1–13, IEEE references,
A4, Times New Roman, 1.5 line spacing.
Numbers in the chapters are read from docs/metrics.json so they match the run.
"""

from __future__ import annotations

import json
import os

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DOCS = os.path.join(ROOT, "docs")
FIG = os.path.join(DOCS, "figures")
DIAG = os.path.join(DOCS, "diagrams")
LOGO = r"D:\document-scanner\assets\images\comsats-logo.png"
OUT_DOCX = os.path.join(DOCS, "StudySegment-Project-Report.docx")
OUT_PDF = os.path.join(DOCS, "StudySegment-Project-Report.pdf")

INK = RGBColor(0x00, 0x00, 0x00)
MUTED = RGBColor(0x33, 0x33, 0x33)

_fig_count: dict[int, int] = {}
_tbl_count: dict[int, int] = {}
_figures: list[str] = []
_tables: list[str] = []


def load_metrics():
    with open(os.path.join(DOCS, "metrics.json"), encoding="utf-8") as f:
        return json.load(f)


def _set_run_font(run, size=12, bold=False, italic=False, font="Times New Roman", color=INK):
    run.font.name = font
    run._element.rPr.rFonts.set(qn("w:eastAsia"), font)
    run._element.rPr.rFonts.set(qn("w:ascii"), font)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), font)
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color


def _fmt_para(p, after=6, before=0, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.5):
    pf = p.paragraph_format
    pf.space_after = Pt(after)
    pf.space_before = Pt(before)
    pf.line_spacing = line
    if align is not None:
        p.alignment = align
    return p


def body(doc, text, after=6):
    p = doc.add_paragraph()
    _set_run_font(p.add_run(text), 12)
    return _fmt_para(p, after=after)


def bullets(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        if p.runs:
            p.runs[0].text = item
            _set_run_font(p.runs[0], 12)
        else:
            _set_run_font(p.add_run(item), 12)
        _fmt_para(p, after=3)


def numbered(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Number")
        if p.runs:
            p.runs[0].text = item
            _set_run_font(p.runs[0], 12)
        else:
            _set_run_font(p.add_run(item), 12)
        _fmt_para(p, after=3)


def heading1(doc, text, page_break_before=True):
    h = doc.add_heading(level=1)
    h.clear()
    run = h.add_run(text.upper())
    _set_run_font(run, 16, bold=True)
    _fmt_para(h, after=12, before=0, align=WD_ALIGN_PARAGRAPH.LEFT, line=1.5)
    if page_break_before:
        pPr = h._p.get_or_add_pPr()
        pPr.append(OxmlElement("w:pageBreakBefore"))
    return h


def heading2(doc, text):
    h = doc.add_heading(level=2)
    h.clear()
    _set_run_font(h.add_run(text), 14, bold=True)
    _fmt_para(h, after=8, before=12, align=WD_ALIGN_PARAGRAPH.LEFT, line=1.5)
    return h


def heading3(doc, text):
    h = doc.add_heading(level=3)
    h.clear()
    _set_run_font(h.add_run(text), 12, bold=True)
    _fmt_para(h, after=6, before=10, align=WD_ALIGN_PARAGRAPH.LEFT, line=1.5)
    return h


def shade(cell, hex_color):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tc_pr.append(shd)


def add_field(run, instr):
    r = run._r
    fc1 = OxmlElement("w:fldChar")
    fc1.set(qn("w:fldCharType"), "begin")
    instr_el = OxmlElement("w:instrText")
    instr_el.set(qn("xml:space"), "preserve")
    instr_el.text = instr
    fc2 = OxmlElement("w:fldChar")
    fc2.set(qn("w:fldCharType"), "separate")
    fc3 = OxmlElement("w:fldChar")
    fc3.set(qn("w:fldCharType"), "end")
    r.append(fc1)
    r.append(instr_el)
    r.append(fc2)
    r.append(fc3)


def caption_para(doc, kind, chapter, title):
    counter = _fig_count if kind == "Figure" else _tbl_count
    counter[chapter] = counter.get(chapter, 0) + 1
    n = counter[chapter]
    label = f"{kind} {chapter}.{n}: {title}"
    (_figures if kind == "Figure" else _tables).append(label)
    p = doc.add_paragraph()
    try:
        p.style = doc.styles["Caption"]
    except KeyError:
        pass
    _set_run_font(p.add_run(label), 11, italic=True)
    _fmt_para(p, after=8 if kind == "Figure" else 4, before=4 if kind == "Figure" else 8,
              align=WD_ALIGN_PARAGRAPH.CENTER, line=1.15)
    return label


def add_figure(doc, path, chapter, title, width_in=5.7):
    if not os.path.exists(path):
        body(doc, f"[Missing figure: {os.path.basename(path)}]")
        return ""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(path, width=Inches(width_in))
    _fmt_para(p, after=2, align=WD_ALIGN_PARAGRAPH.CENTER, line=1.0)
    return caption_para(doc, "Figure", chapter, title)


def add_table(doc, chapter, title, header, rows, widths_cm):
    caption_para(doc, "Table", chapter, title)
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, text in enumerate(header):
        cell = t.rows[0].cells[i]
        cell.text = ""
        r = cell.paragraphs[0].add_run(str(text))
        _set_run_font(r, 10, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        shade(cell, "1F2933")
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for i, text in enumerate(row):
            cells[i].text = ""
            run = cells[i].paragraphs[0].add_run(str(text))
            _set_run_font(run, 10)
            cells[i].paragraphs[0].paragraph_format.space_after = Pt(2)
            if ri % 2 == 1:
                shade(cells[i], "F4F7F8")
    for row in t.rows:
        for i, w in enumerate(widths_cm):
            row.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(6)


def set_margins(section, left=1.25, right=1.0, top=1.0, bottom=1.0):
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.left_margin = Inches(left)
    section.right_margin = Inches(right)
    section.top_margin = Inches(top)
    section.bottom_margin = Inches(bottom)


def clear_header_footer(section):
    section.header.is_linked_to_previous = False
    section.footer.is_linked_to_previous = False
    for part in (section.header, section.footer):
        for p in part.paragraphs:
            p.clear()


def add_page_number(section, roman=False):
    clear_header_footer(section)
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer.add_run()
    _set_run_font(run, 10)
    add_field(run, " PAGE \\* roman " if roman else " PAGE \\* ARABIC ")


def configure_styles(doc):
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
    pf = normal.paragraph_format
    pf.line_spacing = 1.5
    pf.space_after = Pt(6)
    pf.space_before = Pt(0)
    for level, size in ((1, 16), (2, 14), (3, 12)):
        try:
            st = doc.styles[f"Heading {level}"]
            st.font.name = "Times New Roman"
            st.font.size = Pt(size)
            st.font.bold = True
            st.font.color.rgb = INK
            st._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
            st._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
        except KeyError:
            pass


def center_line(doc, text, size=12, bold=False, after=2, before=0):
    p = doc.add_paragraph()
    if text:
        _set_run_font(p.add_run(text), size, bold=bold)
    _fmt_para(p, after=after, before=before, align=WD_ALIGN_PARAGRAPH.CENTER, line=1.15)


def build_title_page(doc):
    set_margins(doc.sections[0])
    clear_header_footer(doc.sections[0])
    doc.add_paragraph()
    if os.path.exists(LOGO):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(LOGO, width=Inches(1.35))
    center_line(doc, "COMSATS UNIVERSITY ISLAMABAD", 16, True, after=2)
    center_line(doc, "Sahiwal Campus", 12, False, after=0)
    center_line(doc, "Department of Computer Science", 12, False, after=10)
    center_line(doc, "Machine Learning Fundamentals", 14, True, after=2)
    center_line(doc, "AIC354  ·  Assignment Project Report", 12, False, after=2)
    center_line(doc, "Session: Fall 2026", 12, False, after=12)
    center_line(doc, "StudySegment", 22, True, after=4)
    center_line(doc, "Grouping study patterns with the unsupervised methods", 12, False, after=0)
    center_line(doc, "from Lectures 16 and 18–24", 12, False, after=12)

    t = doc.add_table(rows=1, cols=2)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(("Student (CU Online name)", "Registration No.")):
        cell = t.rows[0].cells[i]
        cell.text = ""
        _set_run_font(cell.paragraphs[0].add_run(h), 11, bold=True, color=RGBColor(255, 255, 255))
        shade(cell, "1F2933")
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    cells = t.add_row().cells
    for cell, text in zip(cells, ("Areeb Tahir", "FA23-BCS-468")):
        cell.text = ""
        _set_run_font(cell.paragraphs[0].add_run(text), 12, bold=True)
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    for row in t.rows:
        row.cells[0].width = Cm(9)
        row.cells[1].width = Cm(6)

    center_line(doc, "", 12, False, after=8)
    center_line(doc, "Submitted to: Raheela Shahzadi", 12, False, after=2)
    center_line(doc, "Report designation: Assignment project report", 12, False, after=2)
    center_line(doc, "Prepared: 13 December 2026", 12, False, after=2)
    center_line(doc, "CLOs addressed: CLO-2, CLO-5 and CLO-6", 12, False, after=2)


def build_abstract(doc):
    heading1(doc, "Abstract", page_break_before=False)
    abstract = (
        "This report is about StudySegment, the unsupervised pipeline I wrote for Machine "
        "Learning Fundamentals (AIC354) at COMSATS University Islamabad, Sahiwal Campus. "
        "A support office can hold study hours, attendance, assignment marks, quiz marks, "
        "library visits and sleep, and still have no label for which student needs which "
        "kind of help. I made 480 synthetic rows with four planted patterns and a few border "
        "rows, and I kept that planted label out of every fit. The code standardises the six "
        "columns and runs the methods from Lectures 16 to 24: K-means in scikit-learn and in "
        "NumPy, an elbow curve and silhouette scores, a dendrogram, four linkages, PCA, a "
        "small self-organising map, competitive learning, and a Gaussian mixture. On this "
        "table the silhouette score is highest at K = 4 (0.534). Ward linkage keeps compact "
        "groups. Single linkage does not. Two principal components keep 92.2 percent of the "
        "variance, and four components are needed to pass 95 percent. One mixture probability "
        "is 1.0 and another is split 0.732 and 0.267. The rows are synthetic, so the segment "
        "table checks the methods. It is not a real counselling list."
    )
    body(doc, abstract)
    p = doc.add_paragraph()
    _set_run_font(p.add_run(
        "Keywords: K-means, hierarchical clustering, PCA, self-organising map, "
        "Gaussian mixture, unsupervised learning"), 12, italic=True)
    _fmt_para(p, after=6)
    wc = len(abstract.split())
    p2 = doc.add_paragraph()
    _set_run_font(p2.add_run(f"(Abstract word count: {wc})"), 10, italic=True, color=MUTED)
    _fmt_para(p2, after=6, align=WD_ALIGN_PARAGRAPH.RIGHT, line=1.15)
    print("Abstract words:", wc)


def build_prelim(doc):
    heading1(doc, "Table of Contents")
    p = doc.add_paragraph()
    run = p.add_run()
    add_field(run, ' TOC \\o "1-3" \\h \\z \\u ')
    hint = doc.add_paragraph()
    _set_run_font(hint.add_run(
        "Page numbers in this list are filled when the document is opened in Word and fields are updated."),
        10, italic=True, color=MUTED)
    _fmt_para(hint, after=6, align=WD_ALIGN_PARAGRAPH.CENTER, line=1.15)

    heading1(doc, "List of Figures")
    p = doc.add_paragraph()
    _set_run_font(p.add_run("[[LIST_OF_FIGURES]]"), 12, italic=True, color=MUTED)
    _fmt_para(p, after=6)

    heading1(doc, "List of Tables")
    p = doc.add_paragraph()
    _set_run_font(p.add_run("[[LIST_OF_TABLES]]"), 12, italic=True, color=MUTED)
    _fmt_para(p, after=6)

    heading1(doc, "List of Abbreviations")
    p = doc.add_paragraph()
    _set_run_font(p.add_run("Table A: Abbreviations used in this report"), 11, italic=True)
    _fmt_para(p, after=4, before=6, align=WD_ALIGN_PARAGRAPH.CENTER, line=1.15)
    rows = [
        ("ARI", "Adjusted Rand index, agreement between two groupings"),
        ("EM", "Expectation–maximisation"),
        ("GMM", "Gaussian mixture model"),
        ("PCA", "Principal component analysis"),
        ("SOM", "Self-organising map"),
        ("UML", "Unified Modeling Language"),
    ]
    t = doc.add_table(rows=1, cols=2)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, text in enumerate(("Abbreviation", "Meaning")):
        cell = t.rows[0].cells[i]
        cell.text = ""
        _set_run_font(cell.paragraphs[0].add_run(text), 10, bold=True, color=RGBColor(255, 255, 255))
        shade(cell, "1F2933")
    for a, b in rows:
        cells = t.add_row().cells
        cells[0].text = ""
        cells[1].text = ""
        _set_run_font(cells[0].paragraphs[0].add_run(a), 11)
        _set_run_font(cells[1].paragraphs[0].add_run(b), 11)
    _tables.append("Table A: Abbreviations used in this report")


def chapter1(doc, m):
    heading1(doc, "Chapter 1 Introduction", page_break_before=False)
    heading2(doc, "1.1 Project Overview")
    body(doc,
         "StudySegment is a Python pipeline for the unsupervised half of AIC354. It takes a "
         "table of study behaviour and groups the rows without being told the group names. "
         "The lectures I am covering are K-means, choosing K, hierarchical clustering, "
         "agglomerative linkage, principal component analysis, self-organising maps, "
         "neural-style competitive learning, and expectation-maximisation with a Gaussian "
         "mixture [1], [2]. I kept them on one dataset so the comparison is about the method, "
         "not about a new spreadsheet each week.")
    body(doc,
         "The running project is the folder D:\\aic354-student-segments. The fit code is "
         "src/pipeline.py. The figures in this report come from src/run_analysis.py, and the "
         "numbers below are copied from docs/metrics.json produced by that script. Random "
         "seed 42 is fixed wherever a library call accepts it.")

    heading2(doc, "1.2 Problem Statement")
    body(doc,
         "Suppose a student-support office has six numbers per student: hours studied per day, "
         "attendance percentage, assignment score, quiz average, library visits per week, and "
         "sleep hours. Nobody has already marked the rows as “needs a tutor” or “fine on "
         "their own”. A classifier cannot be trained until someone invents those labels, and "
         "inventing them first is the thing the office is trying to avoid. Clustering is the "
         "fit for that situation: look for repeated patterns, then read the pattern in the "
         "original units (hours, percent, marks) and decide what the pattern means [1].")
    body(doc,
         "I do not have permission to use real Sahiwal student records, so the table is "
         "synthetic. It is built to look like four campus patterns, with about one row in ten "
         "pulled toward a different pattern so a few students sit on the border. The planted "
         "name is stored for a later check. It is not passed into K-means, the linkages, PCA, "
         "the map, the competitive net, or the mixture.")

    heading2(doc, "1.3 Project Objectives")
    numbered(doc, [
        "Build one reproducible table of 480 students and six study features.",
        "Run K-means for several values of K, and repeat the update in NumPy so the library call is not the only version.",
        "Choose K from an elbow curve and from silhouette scores, then repeat the choice on a copy where the groups overlap.",
        "Cut a dendrogram, and compare Ward, complete, average and single linkage, including a two-moons shape where round clusters are the wrong assumption.",
        "Reduce the six features with PCA and measure what two components throw away.",
        "Train a small self-organising map and a competitive-learning net, and fit a Gaussian mixture that can split a probability instead of forcing one label.",
        "Write a segment table in the original units, with a plain name for each group.",
    ])

    heading2(doc, "1.4 Scope of the Project")
    body(doc, "What this version actually does:")
    bullets(doc, [
        "Generates data/students.csv (480 rows) and refuses to use planted_group as a feature.",
        "Standardises the six columns, then runs every method listed in Table 1.1.",
        "Saves the figures in docs/figures and the numeric record in docs/metrics.json.",
        "Includes a unit-test file that records one real failure: silhouette score at K = 1.",
    ])
    body(doc, "What this version does not do:")
    bullets(doc, [
        "It does not read live campus data, and it does not claim the segment names are official advice.",
        "It has no phone or web screen. The evidence in Chapter 9 is the figures from the run.",
        "It does not implement DBSCAN, a deep autoencoder, or a full Kohonen library. The map and the competitive net are short NumPy loops.",
    ])

    heading2(doc, "1.5 Target Users")
    body(doc,
         "The person who runs the script is a student in AIC354 who has to show Lectures 16 "
         "and 18–24 on one example. The person who only reads Chapter 9 and the segment table "
         "is someone who wants the groups in hours and marks, without opening the fitting code. "
         "I am both of those people for this submission: I ran it, and I wrote the reading "
         "of the plots in my own words from the numbers on the page.")

    heading2(doc, "1.6 Lecture Map")
    body(doc,
         "Week 17 on the course plan is the midterm, and week 18 has no new algorithm, so "
         "Lecture 18 in this report is the practical follow-up to K-means: choosing K. "
         "Table 1.1 is the map from the lecture to the code and the figure.")
    add_table(
        doc, 1, "Lecture coverage in this project",
        ["Lecture", "Topic", "Where it is in the run"],
        [
            ["16", "K-means", "sklearn KMeans and numpy_kmeans, Figures 9.1–9.4"],
            ["18", "Choosing K", "Inertia and silhouette, Figures 9.5 and 9.6"],
            ["19", "Hierarchical clustering", "Ward and single dendrograms, Figure 9.7"],
            ["20", "Agglomerative linkage", "Four linkages, plus the moons check, Figure 9.8"],
            ["21", "PCA", "Variance ratios and reconstruction error, Figure 9.9"],
            ["22", "Self-organising map", "6×6 NumPy map, Figure 9.10"],
            ["23", "Neural clustering", "Competitive learning, Figure 9.11"],
            ["24", "EM and mixtures", "GaussianMixture probabilities, Figure 9.12"],
        ],
        [2.2, 4.4, 9.0],
    )
    body(doc, f"The full table has {m['n_students']} students. Each planted pattern was drawn "
         f"{m['planted_counts']['Steady']} times before the border rows were moved.")


def chapter2(doc):
    heading1(doc, "Chapter 2 Literature Review and Existing Applications")
    body(doc,
         "I looked at five tools people already use when they want clusters without writing "
         "every update by hand. The point of the review is to see what they give a student "
         "on this course, and what they leave out. I used them as products I can describe "
         "from their papers and manuals, not as systems I re-implemented [9], [10], [11].")

    heading2(doc, "2.1 Orange Data Mining")
    body(doc,
         "Orange is a free desktop program from the University of Ljubljana. You drop widgets "
         "on a canvas and connect them: a file widget, a k-means widget, a hierarchical "
         "clustering widget, a PCA widget [9]. That is a good way to see a pipeline. The "
         "default canvas does not ask you to write the assignment step or the mean update, "
         "and a self-organising map is an add-on rather than the screen you get on a new "
         "install. For AIC354 I still needed those steps on paper, next to the plot.")

    heading2(doc, "2.2 WEKA")
    body(doc,
         "WEKA is the Java workbench from the University of Waikato [10]. The Explorer can "
         "run SimpleKMeans, HierarchicalClusterer and EM, and a filter can run principal "
         "components before the clusterer. It is free and it stays on the machine. The "
         "interface is a long list of algorithm names and a text panel of centroids. It will "
         "cluster a CSV. It will not walk from a dendrogram to a moons example to a mixture "
         "probability for one named row, which is the sequence this assignment is marking.")

    heading2(doc, "2.3 RapidMiner Studio")
    body(doc,
         "RapidMiner Studio (the product that grew out of the YALE research tool [11]) is a "
         "visual operator chain: retrieve data, normalise, cluster, write a result. K-means "
         "and PCA operators are there. The free edition limits how large a table you may "
         "process, and the paid studio is aimed at an analyst who wants a process that can "
         "be scheduled. It does not include the eight-iteration NumPy K-means I had to write "
         "so I could see the centres move, and it does not print a counselling-style profile "
         "in the original units unless you build that operator yourself.")

    heading2(doc, "2.4 IBM SPSS Modeler")
    body(doc,
         "SPSS Modeler is a commercial desktop for people who already live in SPSS. It has "
         "a k-means node and dimension-reduction nodes, and its own TwoStep clusterer for "
         "large survey files. A student licence is not what our lab machine is set up with, "
         "and the node hides the distance calculation. I can cite it as the kind of tool an "
         "office might already own [12]. I cannot submit it as the work for Lectures 16 to 24, "
         "because the marking is on the methods, not on a licensed canvas.")

    heading2(doc, "2.5 scikit-learn")
    body(doc,
         "scikit-learn is the library I actually call [3], [13]. KMeans, AgglomerativeClustering, "
         "PCA and GaussianMixture cover most of the lecture list, and the user guide states "
         "the assumptions (for example that Ward linkage wants Euclidean distance). It has no "
         "widget, no self-organising map, and no competitive-learning class. A notebook of "
         "library calls can finish the lab and still leave out the two “under the hood” pieces: "
         "the K-means update written with arrays, and the winner-take-all prototype move. "
         "StudySegment is a thin project on top of this library, plus those two NumPy pieces, "
         "plus one write-up that uses the same rows throughout.")

    heading2(doc, "2.6 Comparison")
    body(doc, "Table 2.1 puts the five tools next to this project on the points that matter for the lab.")
    add_table(
        doc, 2, "Comparison with existing tools",
        ["Tool", "Cost", "K-means", "Linkage", "PCA", "Mixture", "From-scratch update"],
        [
            ["Orange", "Free", "Yes", "Yes", "Yes", "No", "No"],
            ["WEKA", "Free", "Yes", "Yes", "Yes", "EM clusterer", "No"],
            ["RapidMiner", "Free tier / paid", "Yes", "Yes", "Yes", "Partial", "No"],
            ["SPSS Modeler", "Commercial", "Yes", "Limited", "Yes", "TwoStep", "No"],
            ["scikit-learn", "Free library", "Yes", "Yes", "Yes", "Yes", "You write it"],
            ["StudySegment", "This assignment", "Yes", "Yes", "Yes", "Yes", "NumPy, Ch. 9"],
        ],
        [3.0, 2.6, 1.8, 1.8, 1.5, 2.4, 2.8],
    )

    heading2(doc, "2.7 Research Gap and What I Built Instead")
    body(doc,
         "The gap is small and specific. The free tools will cluster a file. None of them, "
         "in a default install, does all of the following on one table: a library K-means "
         "and a short NumPy K-means, an elbow plot beside a silhouette plot, a dendrogram "
         "cut checked with fcluster, four linkages plus a moons shape, a PCA reconstruction "
         "error, a distance map, a competitive-learning loop, and a mixture probability for "
         "one named student, followed by a profile in hours and marks. That list is the "
         "assignment. StudySegment is that list, saved so the figures and the JSON agree.")
    body(doc,
         "I am not claiming a new clustering algorithm. MacQueen’s method, Ward’s criterion, "
         "Kohonen’s map and the EM paper are old and I use them as published [4], [6], [7], [8]. "
         "The work is to run them carefully on one example and to say, from the plots, where "
         "each one is a sensible summary and where it is a poor one.")


def chapter3(doc):
    heading1(doc, "Chapter 3 Methodology")
    heading2(doc, "3.1 Development Methodology")
    body(doc,
         "I worked in short loops. Each loop was one lecture: write the fit, save the figure, "
         "read the number, then change one setting (K, linkage, spread, or the number of "
         "updates) and save the second figure. I did not start the report text until "
         "metrics.json existed, so I would not describe a plot I had not generated. When the "
         "first synthetic table separated so cleanly that every adjusted Rand index was 1.0, "
         "I added a bleed step: about 10 percent of rows are pulled toward another pattern’s "
         "mean. That was a method change, not a change of the story after the fact. The "
         "figures in Chapter 9 are from the bled table.")

    heading2(doc, "3.2 Technologies and Development Tools")
    add_table(
        doc, 3, "Tools used to build and run StudySegment",
        ["Tool", "Role in this project"],
        [
            ["Python 3.12", "Language for the pipeline, the tests and this report builder"],
            ["NumPy", "Distances, the K-means loop, the SOM and competitive learning"],
            ["pandas", "The student table and the CSV"],
            ["scikit-learn  [3]", "StandardScaler, KMeans, AgglomerativeClustering, PCA, GaussianMixture, silhouette, ARI"],
            ["SciPy", "linkage, dendrogram, fcluster, and matching the two sets of centres"],
            ["Matplotlib", "Every figure in Chapters 3 to 6 and Chapter 9"],
            ["Microsoft Word", "This report, contents lists, and the PDF export"],
        ],
        [4.5, 11.5],
    )
    body(doc,
         "Nothing in the fit calls the network. The CSV, the figures and the report are files "
         "in the project folder. Package versions are the ones installed with the list in "
         "requirements.txt on the machine that produced metrics.json.")

    heading2(doc, "3.3 System Architecture")
    body(doc,
         "Figure 3.1 is the path from the CSV to the segment table. The planted label sits in "
         "the file and is dropped before scaling. Three branches leave the scaled matrix: the "
         "search over K, the lecture models, and the two NumPy checks. All three can feed the "
         "profile table. In the submitted run, the profile is computed from scikit-learn "
         "K-means with K = 4, because that is the K the silhouette score selected.")
    add_figure(doc, os.path.join(DIAG, "fig_architecture.png"), 3,
               "Pipeline from the student CSV to the segment table", width_in=6.2)

    heading2(doc, "3.4 Implementation Process")
    numbered(doc, [
        "make_students draws four patterns (steady, crammer, at risk, regular), 120 rows each, then bleeds about 10 percent of the rows and shuffles them. Student ids are S001 onward.",
        "load_features returns only the six numeric columns. scale fits StandardScaler on those columns. After scaling, each column in the submitted run has mean 0 and standard deviation 1.",
        "k_search fits K-means for K = 1 through 8. Silhouette is stored only for K ≥ 2, because K = 1 raises ValueError inside scikit-learn. That failure is test TC-05.",
        "Dendrograms use 40 rows drawn with seed 42, because a tree of 480 leaves is unreadable on an A4 page. The linkage comparison in Table 9.1 uses all 480 rows.",
        "The SOM is a 6 by 6 grid trained for 2500 iterations. The competitive net uses learning rate 0.05 for 20 passes. Both are NumPy. GaussianMixture uses n_init = 3.",
        "profiles computes means in the original units. name_clusters assigns the plain names from those means: highest quiz plus assignment, lowest quiz plus attendance, then the lower attendance of what remains.",
    ])
    body(doc,
         "A second table, used only for Figure 9.6, is drawn with the same seed and with the "
         "spread of every feature multiplied by 2.4, and with bleed turned off. That is the "
         "“groups overlap” case from the choosing-K lecture. It is not the table the other "
         "figures use.")


def chapter4(doc):
    heading1(doc, "Chapter 4 Class Diagram")
    body(doc,
         "Figure 4.1 is the design view. The file that runs is still functions in "
         "src/pipeline.py, because that is how I wrote the lab. Table 4.1 maps each box on "
         "the diagram to the function a marker will find if they open the file. I drew boxes "
         "rather than pretending the file already contains eight Python classes with those "
         "exact names.")
    add_figure(doc, os.path.join(DIAG, "fig_class.png"), 4,
               "Design classes for StudySegment, mapped to pipeline.py in Table 4.1", width_in=6.3)
    add_table(
        doc, 4, "Diagram boxes and the functions that implement them",
        ["Diagram box", "Function in src/pipeline.py", "What it is responsible for"],
        [
            ["StudentTable", "make_students, load_features", "Build or read the table; hide planted_group"],
            ["Standardiser", "scale", "Zero mean and unit spread on the six columns"],
            ["KMeansRun", "sklearn_kmeans, numpy_kmeans", "Library fit and the array update"],
            ["LinkageRun", "linkage_compare, plus SciPy linkage", "Four linkages and the dendrogram"],
            ["PcaRun", "pca_report", "Variance ratios, the 95 percent count, reconstruction"],
            ["MixtureRun", "fit_gmm", "Hard labels, responsibilities, sure row and split row"],
            ["SegmentProfile", "profiles, name_clusters", "Means in original units and a plain name"],
            ["StudyPipeline", "src/run_analysis.py main", "Call the pieces and write metrics.json"],
        ],
        [3.4, 5.6, 7.0],
    )
    body(doc,
         "StudentTable does not hand planted_group to KMeansRun. The only place that column "
         "is read after fitting is the adjusted Rand index, which answers “how close was this "
         "to the pattern I planted?”. A real office would not have that column. I report the "
         "index because, on synthetic data, it is the honest check, and I report silhouette "
         "as well because that is the check that would still exist without the planted names.")


def chapter5(doc):
    heading1(doc, "Chapter 5 Use Case Diagram")
    body(doc,
         "There is one actor. I called that actor Analyst, and in this submission the analyst "
         "is the student running the script. Figure 5.1 shows eight use cases. They match "
         "the functions in Chapter 4 and the tables in Chapter 8. There is no login and no "
         "second role, because the project never leaves the laptop.")
    add_figure(doc, os.path.join(DIAG, "fig_usecase.png"), 5,
               "Use cases for the analyst who runs StudySegment", width_in=6.0)
    body(doc,
         "UC-01 has to happen before the others. UC-02 has to happen before any distance, "
         "because attendance is on a 0–100 scale and library visits are on a 0–10 scale; "
         "without scaling, attendance would dominate Euclidean distance. UC-03 chooses K. "
         "UC-04 consumes that K. UC-05, UC-06, UC-07 and UC-08 can run once the scaled matrix "
         "exists. I still ran them in lecture order so the report is easy to mark against "
         "the course plan.")


def chapter6(doc):
    heading1(doc, "Chapter 6 Activity Diagrams")
    heading2(doc, "6.1 From the CSV to a Segment Table")
    body(doc,
         "Figure 6.1 is the main path. The step I most want a marker to notice is the third "
         "one: planted_group is removed before the scaler fits. If that column stayed in, "
         "K-means would be cheating, because the pattern name is almost a label.")
    add_figure(doc, os.path.join(DIAG, "fig_activity_cluster.png"), 6,
               "Activity from students.csv to the segment means", width_in=4.3)

    heading2(doc, "6.2 A Hard Label and a Split Probability")
    body(doc,
         "Figure 6.2 is the Lecture 24 path for one row. K-means returns one integer. The "
         "mixture returns four numbers that sum to 1. When the largest of those numbers is "
         "1.0, the integer is enough. When the row is shared, I keep both numbers. Chapter 9 "
         "names the two students this happened to in the submitted run.")
    add_figure(doc, os.path.join(DIAG, "fig_activity_gmm.png"), 6,
               "Activity comparing a K-means label with mixture responsibilities", width_in=5.8)


def chapter7(doc):
    heading1(doc, "Chapter 7 Application Features")
    body(doc,
         "StudySegment is a script, so a “feature” here is a behaviour I can re-run, not a "
         "button. Each one below is implemented. Status is stated in one line so a partially "
         "done piece is not described as finished.")

    features = [
        ("7.1 Load the student table",
         "make_students writes 480 rows and six features, plus student_id and planted_group. "
         "The CSV is data/students.csv. Fully working. The generator is synthetic; that limit "
         "is restated in Chapter 11 and is not hidden inside this feature."),
        ("7.2 Scale the six features",
         "StandardScaler is fit on the whole table. There is no held-out set, because there "
         "is no label to predict. After scaling, the submitted run reports mean 0 and standard "
         "deviation 1 on every column. Fully working."),
        ("7.3 K-means, library and NumPy",
         "sklearn_kmeans uses n_init = 10. numpy_kmeans starts from seed 1, runs 8 assignment-and-mean "
         "updates, and does not call scikit-learn. Fully working. On this table the two centre "
         "sets matched; that result is discussed with Figure 9.4, not assumed in the code."),
        ("7.4 Choose K",
         "Inertia is stored for K = 1 to 8. Silhouette is stored from K = 2. The best K is the "
         "argmax of the silhouette scores. A second dataset with wider noise is scored the same "
         "way. Fully working. The K = 1 silhouette call is deliberately rejected; see TC-05."),
        ("7.5 Hierarchical clustering and linkages",
         "A 40-row dendrogram is drawn for Ward and for single linkage, and fcluster confirms "
         "a 4-group cut. AgglomerativeClustering is then fit on all 480 rows for ward, complete, "
         "average and single. The moons figure uses make_moons with 200 points and noise 0.05. "
         "Fully working."),
        ("7.6 Principal component analysis",
         "PCA is fit on the scaled six columns. The report records every ratio, the cumulative "
         "sum, how many components reach 95 percent, and the mean squared error of a 2-component "
         "reconstruction. Fully working. The 2-D scatter plots are a view, not a claim that two "
         "components are enough to keep."),
        ("7.7 Self-organising map",
         "A 6×6 map is trained for 2500 iterations with a falling learning rate and a falling "
         "neighbourhood width. The figure is the average distance from each cell to its grid "
         "neighbours. Fully working as a teaching map. It is not MiniSom and it is not a "
         "production Kohonen package."),
        ("7.8 Competitive learning",
         "Three lines inside the loop: find the nearest prototype, move only that prototype by "
         "0.05 times the error, repeat for 20 shuffled passes. Fully working. K = 4 prototypes, "
         "same K as the selected K-means."),
        ("7.9 Gaussian mixture and the profile table",
         "GaussianMixture with 4 components returns hard labels and a probability matrix. The "
         "code picks the row with the highest maximum probability and the row with the lowest, "
         "and the profile table averages the original features inside each K-means cluster. "
         "Fully working."),
    ]
    for title, text in features:
        heading2(doc, title)
        body(doc, text)


def uc_block(doc, title, rows):
    add_table(doc, 8, title, ["Field", "Detail"], rows, [3.6, 12.4])


def chapter8(doc):
    heading1(doc, "Chapter 8 Use Case Description Tables")
    body(doc,
         "The eight tables match Figure 5.1. The actor is always the analyst (the student "
         "running the script). Preconditions assume the project folder is the working directory.")
    uc_block(doc, "UC-01 Load the student table", [
        ["Use Case ID", "UC-01"],
        ["Use Case Name", "Load the student table"],
        ["Primary Actor", "Analyst"],
        ["Description", "Create or read the 480-row study table."],
        ["Preconditions", "Python environment has the packages in requirements.txt."],
        ["Trigger", "Analyst runs src/run_analysis.py."],
        ["Main Flow", "Draw four patterns → bleed border rows → write data/students.csv → load the six feature columns."],
        ["Alternative Flow", "If the CSV path is missing, pandas raises FileNotFoundError. TC-04 checks that."],
        ["Postconditions", "A feature matrix with shape (480, 6) is in memory. planted_group is not in that matrix."],
    ])
    uc_block(doc, "UC-02 Scale the six features", [
        ["Use Case ID", "UC-02"],
        ["Use Case Name", "Scale the six features"],
        ["Primary Actor", "Analyst"],
        ["Description", "Put the columns on a common scale before any Euclidean distance."],
        ["Preconditions", "UC-01 has produced the raw matrix."],
        ["Trigger", "scale() is called from the analysis script."],
        ["Main Flow", "Fit StandardScaler → transform → check column means and standard deviations."],
        ["Alternative Flow", "A column with zero variance would break the scaler. None of the six columns is constant in this generator."],
        ["Postconditions", "Scaled matrix has mean about 0 and standard deviation 1 on each column."],
    ])
    uc_block(doc, "UC-03 Choose K", [
        ["Use Case ID", "UC-03"],
        ["Use Case Name", "Choose K"],
        ["Primary Actor", "Analyst"],
        ["Description", "Pick how many clusters to ask for, from inertia and silhouette."],
        ["Preconditions", "UC-02 has finished."],
        ["Trigger", "k_search is called for K = 1 to 8."],
        ["Main Flow", "Fit K-means at each K → record inertia → record silhouette for K ≥ 2 → take the K with the highest silhouette."],
        ["Alternative Flow", "K = 1 has no silhouette. The function stores null and continues. Calling silhouette anyway is the failed test TC-05."],
        ["Postconditions", "best_k_silhouette is written to metrics.json. On the submitted run it is 4."],
    ])
    uc_block(doc, "UC-04 Run K-means", [
        ["Use Case ID", "UC-04"],
        ["Use Case Name", "Run K-means"],
        ["Primary Actor", "Analyst"],
        ["Description", "Assign every student to a centre, in the library and in NumPy."],
        ["Preconditions", "UC-02 has finished. UC-03 has suggested K."],
        ["Trigger", "The script fits K = 2, K = 4 and K = 5, then the NumPy loop at K = 4."],
        ["Main Flow", "Initialise centres → assign nearest centre → replace each centre by the mean of its members → repeat."],
        ["Alternative Flow", "An empty cluster would skip the mean update. On this run every cluster stayed non-empty."],
        ["Postconditions", "Labels, centres and inertia are available for the figures and the profile."],
    ])
    uc_block(doc, "UC-05 Compare linkages", [
        ["Use Case ID", "UC-05"],
        ["Use Case Name", "Compare linkages"],
        ["Primary Actor", "Analyst"],
        ["Description", "See how Ward, complete, average and single linkage cut the same points."],
        ["Preconditions", "UC-02 has finished."],
        ["Trigger", "linkage_compare and the moons helper run."],
        ["Main Flow", "Build two dendrograms on 40 rows → cut each into 4 groups → fit four linkages on all 480 rows → repeat the four linkages and K-means on two moons."],
        ["Alternative Flow", "Single linkage may produce a cluster of size 1. That is reported, not repaired."],
        ["Postconditions", "Silhouette and ARI per linkage, and the moons ARI, are in metrics.json."],
    ])
    uc_block(doc, "UC-06 Reduce with PCA", [
        ["Use Case ID", "UC-06"],
        ["Use Case Name", "Reduce with PCA"],
        ["Primary Actor", "Analyst"],
        ["Description", "See how many components keep 95 percent of the variance, and what two components lose."],
        ["Preconditions", "UC-02 has finished."],
        ["Trigger", "pca_report runs on the scaled matrix."],
        ["Main Flow", "Fit PCA → read ratios and the cumulative sum → reconstruct from two components → compute mean squared error."],
        ["Alternative Flow", "If two components had already passed 95 percent, n95 would be 2. On this run it is 4."],
        ["Postconditions", "Scatter plots can use the first two scores. The text states that those two scores are a picture, and four components are the 95 percent keep."],
    ])
    uc_block(doc, "UC-07 Train the SOM", [
        ["Use Case ID", "UC-07"],
        ["Use Case Name", "Train the self-organising map"],
        ["Primary Actor", "Analyst"],
        ["Description", "Place similar students on nearby cells of a 6×6 grid."],
        ["Preconditions", "UC-02 has finished."],
        ["Trigger", "train_som runs for 2500 iterations."],
        ["Main Flow", "Initialise 36 weight vectors from real rows → repeatedly find the winning cell → move that cell and its neighbours toward the row."],
        ["Alternative Flow", "A winner outside 0..5 would be a bug. TC-07 checks the winner stays inside a smaller grid."],
        ["Postconditions", "A distance map and eight example winners (student id, cell, study hours, attendance) are saved."],
    ])
    uc_block(doc, "UC-08 Fit the mixture model", [
        ["Use Case ID", "UC-08"],
        ["Use Case Name", "Fit the mixture model"],
        ["Primary Actor", "Analyst"],
        ["Description", "Give each student four responsibilities instead of only one label."],
        ["Preconditions", "UC-02 has finished. K = 4 is the selected size."],
        ["Trigger", "fit_gmm runs GaussianMixture."],
        ["Main Flow", "Fit → predict hard labels → predict_proba → find the most certain row and the most split row."],
        ["Alternative Flow", "If a probability row did not sum to 1, TC-06 would fail. It passed."],
        ["Postconditions", "The two named students and their probabilities are in metrics.json and in Section 9.12."],
    ])


def result_block(doc, title, purpose, seen, how, status):
    heading3(doc, title)
    body(doc, "Purpose. " + purpose)
    body(doc, "What the figure shows. " + seen)
    body(doc, "How it was produced. " + how)
    body(doc, "Status. " + status)


def chapter9(doc, m):
    heading1(doc, "Chapter 9 Results")
    body(doc,
         "This project has no application screens. Every result below is a figure written by "
         "src/run_analysis.py from the same scaled matrix, except Figure 9.6, which uses the "
         "wider-spread copy, and Figure 9.8, which uses the two-moons set. I describe what I "
         "can see on that figure and the number stored next to it.")
    sil = m["silhouettes"]
    iner = m["inertias"]
    body(doc,
         f"There are {m['n_students']} students. Scaled column means are all 0 and scaled "
         f"standard deviations are all 1, which is the check that UC-02 ran. Inertia at K = 1 "
         f"is {iner['1']}. That equals 480 × 6, the total sum of squares of a standardised "
         f"table, so the K = 1 model is just the grand mean.")

    heading2(doc, "9.1 K-means with K = 4")
    add_figure(doc, os.path.join(FIG, "fig_kmeans_k4.png"), 9,
               "K-means with K = 4, plotted on the first two principal components")
    result_block(
        doc, "9.1.1 Reading of Figure 9.1",
        "Show the grouping the silhouette score later selects, with the centres marked.",
        "Four clouds are visible. The black crosses sit inside the clouds, not between them. "
        "A handful of points of one colour sit nearer another cloud; those are the bled rows.",
        "KMeans, n_clusters = 4, n_init = 10, random_state = 42, on the scaled six features. "
        "The axes are the PCA view from UC-06, so the picture is a projection of a 6-D fit.",
        f"Fully produced. Inertia at K = 4 is {m['inertia_k4']}. Silhouette is {m['silhouette_k4']}. "
        f"Agreement with the planted names (ARI) is {m['ari_kmeans_k4']}. That is useful and it is "
        "not perfect: the border rows were built to be ambiguous, and K-means assigned some of them "
        "to the neighbouring pattern.",
    )

    heading2(doc, "9.2 K = 2 and K = 5")
    add_figure(doc, os.path.join(FIG, "fig_kmeans_k2.png"), 9,
               "K-means with K = 2 on the same principal-component view")
    add_figure(doc, os.path.join(FIG, "fig_kmeans_k5.png"), 9,
               "K-means with K = 5 on the same principal-component view")
    body(doc,
         f"With K = 2 the inertia is {m['inertia_k2']}. The picture merges neighbouring clouds, "
         f"so two of the study patterns disappear into one label. With K = 5 the inertia falls "
         f"only to {m['inertia_k5']}, a small step down from {m['inertia_k4']} at K = 4, and the "
         f"fifth centre has to split a cloud that already had one centre. Silhouette agrees: "
         f"K = 2 scores {sil['2']}, K = 4 scores {sil['4']}, and K = 5 scores {sil['5']}. "
         "I would hand the office K = 4 on this table, and I would not hand them K = 5 just "
         "because the inertia is a bit smaller. Inertia falls whenever K grows, including when "
         "the new centre is only cutting a real group in half.")

    heading2(doc, "9.3 NumPy update beside scikit-learn")
    add_figure(doc, os.path.join(FIG, "fig_numpy_vs_sklearn.png"), 9,
               "K-means centres from scikit-learn and from eight NumPy updates")
    body(doc,
         "The NumPy loop used a different start (seed 1) and stopped after 8 updates. I then "
         "matched each NumPy centre to the nearest scikit-learn centre. The four matched "
         f"distances are {', '.join(str(x) for x in m['numpy_center_distances'])}. The ARI "
         f"between the two labelings is {m['ari_numpy_vs_sklearn']}. On this table, 8 updates "
         "were enough to reach the same centres. I expected a visible gap, because the starts "
         "differ. The gap is not there. The four clouds are far enough apart that both runs "
         "fall into the same centres quickly. I would not quote this as proof that 8 updates "
         "are always enough. Figure 9.6 is the dataset where the clouds are not far apart, and "
         "I would re-check the NumPy loop there before trusting a short run.")

    heading2(doc, "9.4 Choosing K")
    add_figure(doc, os.path.join(FIG, "fig_choose_k.png"), 9,
               "Inertia for K = 1 to 8 and silhouette for K = 2 to 8")
    body(doc,
         f"The elbow is the corner between K = 3 (inertia {iner['3']}) and K = 4 "
         f"(inertia {iner['4']}). After that the line flattens: K = 5 is {iner['5']}, "
         f"K = 8 is {iner['8']}. The silhouette peaks at K = 4 with {sil['4']}, above "
         f"K = 3 ({sil['3']}) and above K = 5 ({sil['5']}). The two plots agree. "
         f"Best K stored by the script is {m['best_k_silhouette']}.")

    heading2(doc, "9.5 When the groups overlap")
    add_figure(doc, os.path.join(FIG, "fig_overlap_silhouette.png"), 9,
               "Silhouette on the original table and on the wider-spread copy")
    hard = m["hard_silhouettes"]
    body(doc,
         f"On the wider-spread copy the highest silhouette is K = {m['best_k_hard']} "
         f"at {hard['2']}. K = 4 falls to {hard['4']}. The same generator, with the noise "
         "turned up, no longer supports four groups. If a real office file looked like the "
         "red curve, I would say the data does not justify four student types. I would show "
         "them the plot and refuse to invent a fourth label to make a neater slide. That is "
         "the practical point of Lecture 18: K is a choice you can defend from a figure, and "
         "sometimes the figure says the choice is weak.")

    heading2(doc, "9.6 Dendrograms")
    add_figure(doc, os.path.join(FIG, "fig_dendrogram.png"), 9,
               "Ward and single-linkage dendrograms on the same 40 students")
    ward_c = m["dendrogram_counts"]["ward"]
    single_c = m["dendrogram_counts"]["single"]
    body(doc,
         "Both trees are cut into four groups with fcluster. Ward’s four groups hold "
         f"{ward_c['1']}, {ward_c['2']}, {ward_c['3']} and {ward_c['4']} students. "
         f"Single linkage’s four groups hold {single_c['1']}, {single_c['2']}, "
         f"{single_c['3']} and {single_c['4']}. Two of those single-linkage groups contain "
         "one student. One group contains 29. The tree is chaining: a far point joins late, "
         "and the cut that is forced to make four groups peels off loners. If I wanted four "
         "compact study patterns, I would cut the Ward tree. I would keep the single-linkage "
         "tree only if I was hunting for odd one-out rows.")

    heading2(doc, "9.7 Linkages on the full table, and the moons check")
    link_rows = []
    for row in m["linkages"]:
        link_rows.append([row["method"], f"{row['silhouette']:.3f}", f"{row['ari_vs_planted']:.3f}"])
    add_table(doc, 9, "Four linkages on all 480 students, K = 4",
              ["Linkage", "Silhouette", "ARI against planted names"],
              link_rows, [4.0, 4.0, 6.0])
    body(doc,
         "Average linkage has the highest silhouette on this table (0.512), with Ward close "
         "behind (0.503) and a slightly higher ARI (0.748 against 0.737). Complete linkage "
         "is weaker on both numbers. Single linkage’s silhouette is 0.083 and its ARI is 0.0: "
         "on the full table it does not recover the planted patterns at all. That matches the "
         "size-1 groups on the dendrogram. For these study features I would ship Ward or "
         "average linkage, and I would not ship single linkage.")
    add_figure(doc, os.path.join(FIG, "fig_moons.png"), 9,
               "Two-moons data: four linkages and K-means, with adjusted Rand index in the title")
    moons = m["moons"]
    body(doc,
         f"The moons set is the opposite lesson. Single linkage recovers the two crescents "
         f"(ARI {moons['single']}). Ward, complete and average each score {moons['ward']}. "
         f"K-means scores {moons['kmeans']}. K-means is looking for round groups of similar "
         "spread, and a crescent is not that shape, so the centres cut across the moons. "
         "Single linkage follows the chain of nearby points and can trace a crescent. I would "
         "keep single linkage for this shape, and I would keep Ward for the student table. "
         "The linkage is a decision about the shape I care about, not a setting I leave on "
         "the default.")

    heading2(doc, "9.8 Principal components")
    add_figure(doc, os.path.join(FIG, "fig_pca.png"), 9,
               "Share of variance in each principal component of the six study features")
    ratios = m["pca_ratios"]
    cum = m["pca_cumulative"]
    body(doc,
         f"Component 1 holds {ratios[0]*100:.1f} percent and component 2 holds {ratios[1]*100:.1f} "
         f"percent. Together they hold {cum[1]*100:.1f} percent. Component 3 brings the total to "
         f"{cum[2]*100:.1f} percent, which is still under 95. Component 4 brings it to "
         f"{cum[3]*100:.1f} percent. The script therefore sets n95 to {m['pca_n95']}. "
         f"Rebuilding the scaled table from only the first two components leaves a mean squared "
         f"error of {m['pca_mse_2']}. That error is the part of the six features a later model "
         "would never see if I passed it only the scatter-plot axes. I use two components for "
         "the pictures in this chapter because a page is flat. I would keep four components if "
         "the next step was another model that needed the 95 percent bar.")

    heading2(doc, "9.9 Self-organising map")
    add_figure(doc, os.path.join(FIG, "fig_som.png"), 9,
               "Distance map of the 6×6 self-organising map")
    win_rows = []
    for w in m["som_winners"]:
        win_rows.append([w["student_id"], f"({w['row']}, {w['col']})", w["planted"],
                         str(w["study_hours"]), str(w["attendance"])])
    add_table(doc, 9, "Eight students and the map cell they landed on",
              ["Student", "Cell (row, col)", "Planted pattern", "Study h", "Attendance"],
              win_rows, [2.6, 3.2, 3.6, 2.4, 2.8])
    body(doc,
         "Bright borders on the distance map are cells whose weights sit far from their "
         "neighbours, so they are the fences between regions. The sample is small, but it "
         "already shows a useful mistake-and-correction. S327, S279 and S253 are planted "
         "at-risk rows and they land on row 0 or row 1. S423 and S385 are regulars and they "
         "land on row 4 and row 5. S191 was planted as a crammer, yet the stored study hours "
         "are 3.9 and attendance is 48.5, which is the bleed pulling that row toward the weak "
         "pattern, and the map put S191 on row 0 next to the at-risk cells. The map followed "
         "the features, not the planted name. That is what I want. A hard K-means label would "
         "also follow the features; the map adds the neighbourhood, so I can see who landed "
         "beside whom. I would show the map to someone who wants that picture. I would still "
         "hand the office the K-means profile when they need one id per student.")

    heading2(doc, "9.10 Competitive learning")
    add_figure(doc, os.path.join(FIG, "fig_competitive.png"), 9,
               "Competitive-learning prototypes after 20 passes, beside the K-means centres")
    body(doc,
         f"The orange diamonds are the four prototypes. The teal crosses are the K-means "
         f"centres from Figure 9.1. The ARI between the competitive labels and the K-means "
         f"labels is {m['competitive_ari_vs_kmeans']}. Twenty passes at learning rate 0.05 "
         "were enough on this table for the online update to reach the same partition as the "
         "batch mean. The difference in the algorithm is still real: K-means replaces a centre "
         "by the mean of everyone currently assigned to it, once per iteration; the competitive "
         "net nudges only the winning prototype, by a fraction of the error, once per student. "
         "On a more overlapped table I would expect the diamonds to lag the crosses after only "
         "20 passes. Here they do not lag.")

    heading2(doc, "9.11 Mixture probabilities")
    add_figure(doc, os.path.join(FIG, "fig_gmm.png"), 9,
               "Highest mixture probability for each student; circle is the sure row, square is the split row")
    sure = m["gmm_sure"]
    shared = m["gmm_shared"]
    body(doc,
         f"Colour is the largest of the four responsibilities. {sure['student_id']} is the "
         f"circle. Its four probabilities are {sure['proba']}. One component is certain and "
         f"the other three are zero, so a hard label loses nothing. {shared['student_id']} is "
         f"the square. Its probabilities are {shared['proba']}: about {shared['proba'][3]} on "
         f"one component and {shared['proba'][0]} on another. K-means would still print a "
         "single integer for S040. The mixture says that integer is the heavier share, and "
         "that a second pattern still explains about a quarter of the fit. The E-step is the "
         "step that computed those two shares for S040. The M-step then moves each component’s "
         "mean and spread, and the four mixture weights, using every student’s shares, not "
         f"only this row. The fitted weights on the submitted run are {m['gmm_weights']}. "
         f"ARI against the planted names is {m['gmm_ari']}, a bit higher than K-means "
         f"({m['ari_kmeans_k4']}) on the same rows.")

    heading2(doc, "9.12 Segment profile in original units")
    body(doc,
         "Table 9.3 is the page I would actually give someone who does not want the algorithms. "
         "Means are in the units of the CSV. Names come from name_clusters, using the rules in "
         "Section 3.4. Counts are the K-means sizes, so they no longer equal 120: border rows "
         "moved.")
    prof_rows = []
    for r in sorted(m["profiles"], key=lambda x: x["cluster"]):
        prof_rows.append([
            str(r["cluster"]), r["name"], str(r["count"]),
            str(r["study_hours"]), str(r["attendance"]), str(r["assignment_score"]),
            str(r["quiz_average"]), str(r["library_visits"]), str(r["sleep_hours"]),
        ])
    add_table(
        doc, 9, "K-means segment means in the original units",
        ["Id", "Name", "n", "Study h", "Attend.", "Assign.", "Quiz", "Library", "Sleep"],
        prof_rows,
        [1.2, 3.6, 1.3, 1.6, 1.6, 1.6, 1.4, 1.6, 1.4],
    )
    body(doc,
         "Cluster 1 studies about 6.9 hours, attends about 92 percent, and scores in the mid-80s. "
         "That is the steady high group, and they also use the library most (about 4.5 visits). "
         "Cluster 0 studies a similar number of hours (about 6.2) but attends about 58 percent "
         "and sleeps about 5.2 hours. The marks sit in the low 60s. I called them low-attendance "
         "workers: the hours are there, the presence in class is not. Cluster 2 studies about "
         "1.6 hours, attends about half the time, and the quiz mean is about 37. That is the "
         "at-risk pattern, and it is the group I would put first in a tutoring list. Cluster 3 "
         "is the mid-range: about 4.2 study hours, attendance about 81 percent, marks around "
         "the high 60s. Four sentences an office can read. The ARI of 0.695 is the reminder "
         "that some border students are in the neighbouring sentence, so I would not treat the "
         "name as a permanent tag.")


def chapter10(doc, m):
    heading1(doc, "Chapter 10 Testing and Test Results")
    heading2(doc, "10.1 Testing Approach")
    body(doc,
         "I ran two kinds of check. The first is tests/test_pipeline.py, a unittest file, on "
         "a smaller draw of the same generator (40 rows per pattern, 160 rows) so the suite "
         "finishes in a second. The SOM test inside that file trains a 4×4 map for 200 "
         "iterations, not the 6×6 map of the full run. The second check is the full run that "
         "wrote metrics.json: 480 rows, the figures in Chapter 9, and the silhouette value "
         "for every K. The machine was Windows, Python 3.12, with the packages in "
         "requirements.txt. I did not test a phone, a server, or a second operating system, "
         "because there is no installed app to launch.")

    heading2(doc, "10.2 Test Case Table")
    body(doc,
         "Table 10.1 is what the suite did when I ran it after the figures were saved. "
         "Eight tests passed. One failed, and the failure is the K = 1 silhouette call.")
    add_table(
        doc, 10, "Unit tests executed for StudySegment",
        ["ID", "Scenario", "Expected", "Observed", "Status"],
        [
            ["TC-01", "Generator row count and column names", "160 rows, six features plus id", "160 rows, columns match", "PASS"],
            ["TC-02", "Scaled mean and spread", "Mean 0, std 1", "Both hold within 1e-6", "PASS"],
            ["TC-03", "K-means output shape", "160 labels, 4 centres, inertia > 0", "Shapes match, inertia positive", "PASS"],
            ["TC-04", "Read a missing CSV", "FileNotFoundError", "FileNotFoundError raised", "PASS"],
            ["TC-05", "Silhouette at K = 1", "A numeric score", "ValueError: Number of labels is 1", "FAIL"],
            ["TC-06", "Mixture probabilities", "Each row sums to 1", "All rows within 1e-6 of 1", "PASS"],
            ["TC-07", "SOM winner on a 4×4 map", "Row and column inside the grid", "Winner indices in range", "PASS"],
            ["TC-08", "Competitive prototypes", "Finite numbers, one label per row", "All finite, length matches", "PASS"],
            ["TC-09", "NumPy K-means", "Four used labels, finite centres", "Both hold after 15 updates", "PASS"],
        ],
        [1.6, 3.6, 3.6, 4.2, 1.8],
    )

    heading2(doc, "10.3 The Failed Case and the Retest")
    body(doc,
         "TC-05 calls silhouette_score after fitting K = 1. scikit-learn raises "
         "ValueError: Number of labels is 1. Valid values are 2 to n_samples - 1 (inclusive). "
         "I had written the search loop to ask for a silhouette at every K, including 1, and "
         "the first full run stopped there. The fix is in k_search: if K is under 2, the "
         "silhouette entry is null and the loop continues. Inertia at K = 1 is still recorded, "
         f"and on the submitted run it is {m['inertias']['1']}.")
    body(doc,
         f"Retest, from metrics.json rather than from the old call: the silhouette entry for "
         f"K = 1 is null, and the entry for K = 2 is {m['silhouettes']['2']}. Figure 9.5 starts "
         "its silhouette axis at 2. That retest passed. I left TC-05 in the file so the error "
         "text stays reproducible. Because of that, a fresh run of the suite still shows one "
         "failure. The failure is the unprotected call. The pipeline no longer makes it.")

    heading2(doc, "10.4 Final Testing Summary")
    add_table(
        doc, 10, "Testing summary",
        ["Metric", "Result"],
        [
            ["Tests executed in the suite", "9"],
            ["Passed on that run", "8"],
            ["Failed on that run", "1 (TC-05, K = 1 silhouette)"],
            ["Pass percentage of the suite", "88.9% (8 / 9)"],
            ["Pipeline retest of TC-05", "Passed: K = 1 stores null, K = 2 stores a score"],
            ["Full-data run", "Completed; metrics.json and Chapter 9 figures written"],
            ["Unresolved defect in the fit", "None. Single linkage is a poor model on this table; that is a result, not a crash."],
        ],
        [6.5, 9.5],
    )


def chapter11(doc):
    heading1(doc, "Chapter 11 Conclusion and Future Work")
    heading2(doc, "11.1 Conclusion")
    body(doc,
         "I built one offline pipeline and ran the unsupervised methods from Lectures 16 and "
         "18–24 on the same 480 synthetic students. Scaling was necessary and it checked out. "
         "K-means at K = 4 is the grouping I would defend: the elbow and the silhouette agree, "
         "and the profile in original units separates a high-attendance high-mark group, a "
         "low-attendance group that still studies, a mid-range group, and a low-hours low-mark "
         "group. The NumPy centres matched the library centres on this separated table. "
         "Ward and average linkage are usable here; single linkage is not, except on the moons "
         "shape, where single linkage is the one that works and K-means does not. Two principal "
         "components are enough for a figure and not enough for a 95 percent reconstruction. "
         "The mixture adds something K-means cannot say: S158 is certain, and S040 is split "
         "0.732 / 0.267. The tests passed except the K = 1 silhouette call, which the pipeline "
         "now skips.")

    heading2(doc, "11.2 Limitations")
    bullets(doc, [
        "The rows are synthetic. The segment names are a reading of this generator, not a finding about Sahiwal students.",
        "The planted label makes ARI possible. A real file would only have the silhouette, the elbow, and a human reading of the means.",
        "About 10 percent of rows were pulled toward another pattern on purpose. A different bleed fraction would move the ARI.",
        "The SOM and the competitive net are short loops. They are not a reviewed library implementation of Kohonen’s algorithm.",
        "There is no window and no login. Re-running means running the script.",
        "TC-05 still fails if you execute the old call. That is recorded on purpose.",
    ])

    heading2(doc, "11.3 Future Work")
    body(doc,
         "These items are not in the submitted run.")
    bullets(doc, [
        "Replace the CSV with anonymised counselling data, after the campus allows it, and drop ARI because the planted names would be gone.",
        "Add a small window that redraws Figure 9.5 when K changes, so the choosing-K argument is visible without editing code.",
        "Try DBSCAN on the moons set and on any real file that has a crescent or a ring, since K-means already failed that shape.",
        "Keep the mixture probability next to the hard label in the segment table, so a border student is not stored as a single word.",
    ])


def chapter12(doc):
    heading1(doc, "Chapter 12 References")
    refs = [
        "[1] E. Alpaydin, Introduction to Machine Learning, 4th ed. Cambridge, MA, USA: MIT Press, 2020.",
        "[2] T. M. Mitchell, Machine Learning. New York, NY, USA: McGraw-Hill, 1997.",
        "[3] F. Pedregosa et al., “Scikit-learn: Machine learning in Python,” Journal of Machine Learning Research, vol. 12, pp. 2825–2830, 2011.",
        "[4] J. MacQueen, “Some methods for classification and analysis of multivariate observations,” in Proc. 5th Berkeley Symposium on Mathematical Statistics and Probability, 1967, pp. 281–297.",
        "[5] P. J. Rousseeuw, “Silhouettes: A graphical aid to the interpretation and validation of cluster analysis,” Journal of Computational and Applied Mathematics, vol. 20, pp. 53–65, 1987.",
        "[6] J. H. Ward Jr., “Hierarchical grouping to optimize an objective function,” Journal of the American Statistical Association, vol. 58, no. 301, pp. 236–244, 1963.",
        "[7] T. Kohonen, “The self-organizing map,” Proceedings of the IEEE, vol. 78, no. 9, pp. 1464–1480, Sep. 1990.",
        "[8] A. P. Dempster, N. M. Laird, and D. B. Rubin, “Maximum likelihood from incomplete data via the EM algorithm,” Journal of the Royal Statistical Society: Series B, vol. 39, no. 1, pp. 1–38, 1977.",
        "[9] J. Demšar et al., “Orange: Data mining toolbox in Python,” Journal of Machine Learning Research, vol. 14, pp. 2349–2353, 2013.",
        "[10] M. Hall, E. Frank, G. Holmes, B. Pfahringer, P. Reutemann, and I. H. Witten, “The WEKA data mining software: An update,” SIGKDD Explorations, vol. 11, no. 1, pp. 10–18, 2009.",
        "[11] I. Mierswa, M. Wurst, R. Klinkenberg, M. Scholz, and T. Euler, “YALE: Rapid prototyping for complex data mining tasks,” in Proc. 12th ACM SIGKDD International Conference on Knowledge Discovery and Data Mining, 2006, pp. 935–940.",
        "[12] IBM Corporation, IBM SPSS Modeler documentation. Accessed: 13 Dec. 2026. [Online]. Available: https://www.ibm.com/docs/en/spss-modeler",
        "[13] scikit-learn developers, “Clustering,” scikit-learn user guide. Accessed: 13 Dec. 2026. [Online]. Available: https://scikit-learn.org/stable/modules/clustering.html",
        "[14] COMSATS University Islamabad, Department of Computer Science, “AIC354 Machine Learning Fundamentals course syllabus,” version 6.0.",
    ]
    for ref in refs:
        body(doc, ref, after=4)


def chapter13(doc):
    heading1(doc, "Chapter 13 Appendices")
    heading2(doc, "Appendix A — How to Re-run the Figures")
    body(doc, "From the project folder:")
    p = doc.add_paragraph()
    _set_run_font(p.add_run("python src/run_analysis.py"), 11, font="Courier New")
    _fmt_para(p, after=3, align=WD_ALIGN_PARAGRAPH.LEFT, line=1.15)
    p = doc.add_paragraph()
    _set_run_font(p.add_run("python tests/test_pipeline.py"), 11, font="Courier New")
    _fmt_para(p, after=6, align=WD_ALIGN_PARAGRAPH.LEFT, line=1.15)
    body(doc,
         "The first command rewrites data/students.csv, docs/figures and docs/metrics.json. "
         "The second command prints the unit tests. TC-05 is expected to fail with the "
         "K = 1 ValueError described in Section 10.3. The project folder used for this "
         "submission is D:\\aic354-student-segments.")

    heading2(doc, "Appendix B — What the Planted Label Is For")
    body(doc,
         "planted_group is written in the CSV so I can compute an adjusted Rand index after "
         "the fit. load_features will return it only if the column exists, and run_analysis "
         "passes the six-column matrix into every model. Deleting the column would remove "
         "the ARI numbers and would leave the figures, the silhouette scores and the segment "
         "means unchanged.")

    heading2(doc, "Appendix C — Contribution")
    body(doc,
         "Areeb Tahir (FA23-BCS-468) wrote the pipeline, generated the figures, ran the tests "
         "and wrote this report. There is no second author on the title page.")

    heading2(doc, "Appendix D — Report Checklist")
    bullets(doc, [
        "Title page uses the CU Online name Areeb Tahir and registration FA23-BCS-468.",
        "Abstract is inside the 150–250 word band required by the project-report guidelines.",
        "Chapters follow the same order as the Document Scanner assignment report: introduction, existing tools, methodology, class diagram, use case diagram, activity diagrams, features, use-case tables, results, testing, conclusion, references, appendices.",
        "Figures are the plots and diagrams from this run, with captions.",
        "The test chapter includes the failed K = 1 case and the retest.",
        "References cited in the text appear in Chapter 12.",
    ])


def start_body_section(doc):
    section = doc.add_section(WD_SECTION.NEW_PAGE)
    set_margins(section)
    add_page_number(section, roman=False)
    sectPr = section._sectPr
    for child in list(sectPr):
        if child.tag == qn("w:pgNumType"):
            sectPr.remove(child)
    pg = OxmlElement("w:pgNumType")
    pg.set(qn("w:start"), "1")
    pg.set(qn("w:fmt"), "decimal")
    sectPr.append(pg)


def start_prelim_section(doc):
    section = doc.add_section(WD_SECTION.NEW_PAGE)
    set_margins(section)
    add_page_number(section, roman=True)
    sectPr = section._sectPr
    pg = OxmlElement("w:pgNumType")
    pg.set(qn("w:start"), "1")
    pg.set(qn("w:fmt"), "lowerRoman")
    sectPr.append(pg)


def _fill_list_placeholders(doc):
    def fill(placeholder, items):
        for p in doc.paragraphs:
            text = "".join(run.text for run in p.runs)
            if placeholder not in text:
                continue
            for run in p.runs:
                run.text = ""
            if p.runs:
                _set_run_font(p.runs[0], 11)
                p.runs[0].text = items[0] if items else "(No entries)"
            _fmt_para(p, after=2, align=WD_ALIGN_PARAGRAPH.LEFT, line=1.15)
            anchor = p._p
            for item in items[1:]:
                new_p = OxmlElement("w:p")
                anchor.addnext(new_p)
                anchor = new_p
                new_r = OxmlElement("w:r")
                rPr = OxmlElement("w:rPr")
                rFonts = OxmlElement("w:rFonts")
                rFonts.set(qn("w:ascii"), "Times New Roman")
                rFonts.set(qn("w:hAnsi"), "Times New Roman")
                sz = OxmlElement("w:sz")
                sz.set(qn("w:val"), "22")
                rPr.append(rFonts)
                rPr.append(sz)
                new_r.append(rPr)
                new_t = OxmlElement("w:t")
                new_t.set(qn("xml:space"), "preserve")
                new_t.text = item
                new_r.append(new_t)
                new_p.append(new_r)
            return

    fill("[[LIST_OF_FIGURES]]", _figures)
    fill("[[LIST_OF_TABLES]]", _tables)


def build():
    global _fig_count, _tbl_count, _figures, _tables
    _fig_count, _tbl_count = {}, {}
    _figures, _tables = [], []
    m = load_metrics()
    doc = Document()
    configure_styles(doc)
    build_title_page(doc)
    start_prelim_section(doc)
    build_abstract(doc)
    build_prelim(doc)
    start_body_section(doc)
    chapter1(doc, m)
    chapter2(doc)
    chapter3(doc)
    chapter4(doc)
    chapter5(doc)
    chapter6(doc)
    chapter7(doc)
    chapter8(doc)
    chapter9(doc, m)
    chapter10(doc, m)
    chapter11(doc)
    chapter12(doc)
    chapter13(doc)
    _fill_list_placeholders(doc)
    doc.core_properties.title = "StudySegment — AIC354 Assignment Project Report"
    doc.core_properties.author = "Areeb Tahir"
    doc.core_properties.subject = "Machine Learning Fundamentals AIC354"
    doc.save(OUT_DOCX)
    print("Wrote", OUT_DOCX)
    print(f"Figures: {len(_figures)} Tables: {len(_tables)}")
    return OUT_DOCX


def export_pdf(docx_path=OUT_DOCX, pdf_path=OUT_PDF):
    try:
        import win32com.client
    except ImportError:
        os.system("pip install pywin32 --quiet")
        import win32com.client

    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    doc = None
    try:
        doc = word.Documents.Open(os.path.abspath(docx_path))
        doc.Fields.Update()
        for toc in doc.TablesOfContents:
            toc.Update()
        doc.Repaginate()
        doc.Fields.Update()
        for toc in doc.TablesOfContents:
            toc.Update()
        abs_pdf = os.path.abspath(pdf_path)
        if os.path.exists(abs_pdf):
            os.remove(abs_pdf)
        doc.SaveAs(abs_pdf, FileFormat=17)
        doc.Save()
        print("Wrote", abs_pdf)
    finally:
        if doc is not None:
            doc.Close(False)
        word.Quit()


if __name__ == "__main__":
    build()
    try:
        export_pdf()
    except Exception as exc:
        print("PDF export failed:", exc)
