"""
Builds the end-term project report (DOCX) in the UPES format used by the template report.
Word (via COM, see export_pdf.ps1) then refreshes the TOC / list fields and exports the PDF.

Run from the repo root:  python docs/report/build_report.py
"""
import csv
import json
import os

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FIG = os.path.join(ROOT, "docs", "figures")
SCR = os.path.join(FIG, "screens")
OUTP = os.path.join(ROOT, "outputs")
OUT_DOCX = os.path.join(ROOT, "docs", "report", "Mentalysis_End_Term_Report.docx")

TITLE = "Mentalysis: An AI-Assisted Mental Health Monitoring System using Hybrid Text Classification"
TEAM = [("Huwaid Siddiqui", "500119722"), ("Jahanvi Sengar", "500120543"),
        ("Prastuti Mundra", "500119454"), ("Aagman Sharma", "500123462")]
GUIDE = "Ms. Shahina Anwarul"

BENCH = list(csv.DictReader(open(os.path.join(OUTP, "model_comparison.csv"), encoding="utf-8")))
PCR = json.load(open(os.path.join(OUTP, "per_class_report.json"), encoding="utf-8"))
CLASSES = ["Normal", "Depression", "Anxiety", "Suicidal"]


def pct(x):
    return f"{float(x) * 100:.1f}%"


# --------------------------------------------------------------------------------------------
# document helpers
# --------------------------------------------------------------------------------------------
doc = Document()


def set_font(run, size=12, bold=None, italic=None, name="Times New Roman", color=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color:
        run.font.color.rgb = RGBColor.from_string(color)


def setup_styles():
    st = doc.styles
    normal = st["Normal"]
    normal.font.name = "Times New Roman"
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    normal.font.size = Pt(12)
    pf = normal.paragraph_format
    pf.line_spacing = 1.5
    pf.space_after = Pt(6)
    pf.space_before = Pt(0)
    for name, size, align, before, after in [("Heading 1", 16, WD_ALIGN_PARAGRAPH.CENTER, 0, 18),
                                             ("Heading 2", 13, WD_ALIGN_PARAGRAPH.LEFT, 12, 6),
                                             ("Heading 3", 12, WD_ALIGN_PARAGRAPH.LEFT, 10, 4)]:
        s = st[name]
        s.font.name = "Times New Roman"
        s.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        rf = s.element.rPr.rFonts
        for k in ("w:ascii", "w:hAnsi", "w:cs"):
            rf.set(qn(k), "Times New Roman")
        s.font.size = Pt(size)
        s.font.bold = True
        s.font.italic = False
        s.font.color.rgb = RGBColor(0, 0, 0)
        s.paragraph_format.alignment = align
        s.paragraph_format.space_before = Pt(before)
        s.paragraph_format.space_after = Pt(after)
        s.paragraph_format.keep_with_next = True
        s.paragraph_format.line_spacing = 1.15
    cap = st["Caption"]
    cap.font.name = "Times New Roman"
    cap.font.size = Pt(11)
    cap.font.italic = False
    cap.font.bold = False
    cap.font.color.rgb = RGBColor(0, 0, 0)
    cap.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(10)
    cap.paragraph_format.line_spacing = 1.15
    for lvl in (1, 2):
        try:
            t = st[f"TOC {lvl}"]
        except KeyError:
            t = st.add_style(f"TOC {lvl}", 1)
        t.font.name = "Times New Roman"
        t.font.size = Pt(12)
        t.paragraph_format.line_spacing = 1.15
        t.paragraph_format.space_after = Pt(3)


def margins(section):
    section.page_width, section.page_height = Inches(8.5), Inches(11)
    section.left_margin = Inches(1.25)
    section.right_margin = Inches(1.0)
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)


def add_field(paragraph, instr):
    r = paragraph.add_run()
    f1 = OxmlElement("w:fldChar")
    f1.set(qn("w:fldCharType"), "begin")
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = instr
    f2 = OxmlElement("w:fldChar")
    f2.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t")
    t.text = "1"
    f3 = OxmlElement("w:fldChar")
    f3.set(qn("w:fldCharType"), "end")
    r._r.append(f1)
    r._r.append(it)
    r._r.append(f2)
    r._r.append(t)
    r._r.append(f3)
    return r


def page_numbers(section, fmt, start=1, first_page_blank=False):
    sp = section._sectPr
    pg = OxmlElement("w:pgNumType")
    pg.set(qn("w:fmt"), fmt)
    pg.set(qn("w:start"), str(start))
    sp.append(pg)
    section.footer.is_linked_to_previous = False
    section.different_first_page_header_footer = first_page_blank
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = add_field(p, "PAGE")
    set_font(r, 11)


def para(text="", size=12, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=True, after=6,
         spacing=1.5, keep=False):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = spacing
    if keep:
        p.paragraph_format.keep_with_next = True
    if indent and align == WD_ALIGN_PARAGRAPH.JUSTIFY:
        p.paragraph_format.first_line_indent = Inches(0.4)
    add_rich(p, text, size, bold, italic)
    return p


def add_rich(p, text, size=12, bold=False, italic=False):
    """Supports **bold** spans inside text."""
    parts = text.split("**")
    for i, part in enumerate(parts):
        if not part:
            continue
        r = p.add_run(part)
        set_font(r, size, bold=(bold or i % 2 == 1), italic=italic)


def bullets(items, numbered=False, size=12):
    style = "List Number" if numbered else "List Bullet"
    for it in items:
        p = doc.add_paragraph(style=style)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(3)
        add_rich(p, it.replace("**", ""), size)


CHAP = ["0"]


def heading(text, level):
    if level == 1 and text[0].isdigit():
        CHAP[0] = text.split(".")[0]
    h = doc.add_heading(text, level=level)
    for r in h.runs:
        set_font(r, {1: 16, 2: 13, 3: 12}[level], bold=True, color="000000")
    return h


def chapter(title, note=None):
    heading(title, 1).paragraph_format.page_break_before = True
    if note:
        q = doc.add_paragraph()
        q.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        q.paragraph_format.left_indent = Inches(0.3)
        q.paragraph_format.right_indent = Inches(0.3)
        q.paragraph_format.line_spacing = 1.15
        q.paragraph_format.space_after = Pt(12)
        r = q.add_run("Author declaration and use of AI tools: ")
        set_font(r, 11, bold=True, italic=True)
        r = q.add_run(note)
        set_font(r, 11, italic=True)


AI_NOTE = ("This chapter was written by the project team. In line with UPES guidelines on generative AI, AI "
           "tools (Claude) were used to help draft and edit the text, to cross-check numbers against the "
           "repository's output files, and to help write parts of the code. The team directed the work, reviewed "
           "and corrected the text, and is responsible for its content.")


def caption(kind, text):
    p = doc.add_paragraph(style="Caption")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(f"{'Fig.' if kind == 'Figure' else 'Table'} ")
    set_font(r, 11, bold=True)
    r = p.add_run(f"{CHAP[0]}.")
    set_font(r, 11, bold=True)
    r = add_field(p, f"SEQ {kind} \\* ARABIC \\s 1")
    set_font(r, 11, bold=True)
    r = p.add_run(f" {text}")
    set_font(r, 11)
    return p


def figure(path, text, width=6.0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.0
    p.add_run().add_picture(path, width=Inches(width))
    caption("Figure", text)


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:color"), "auto")
    sh.set(qn("w:fill"), hexcolor)
    tcPr.append(sh)


def table(caption_text, header, rows, widths=None, size=10.5, bold_last=False):
    c = caption("Table", caption_text)
    c.paragraph_format.keep_with_next = True
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(header):
        cell = t.rows[0].cells[i]
        cell.text = ""
        r = cell.paragraphs[0].add_run(h)
        set_font(r, size, bold=True)
        shade(cell, "E7E6E6")
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            r = cells[i].paragraphs[0].add_run(str(v))
            set_font(r, size, bold=bold_last and ri == len(rows) - 1)
    nrows = len(t.rows)
    for ri, row in enumerate(t.rows):
        trPr = row._tr.get_or_add_trPr()
        cs = OxmlElement("w:cantSplit")
        trPr.append(cs)
        if ri == 0:
            th = OxmlElement("w:tblHeader")
            trPr.append(th)
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.keep_with_next = ri < nrows - 1 and nrows <= 14
                p.paragraph_format.line_spacing = 1.0
                p.paragraph_format.space_after = Pt(2)
                p.paragraph_format.first_line_indent = 0
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Inches(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def equation(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    set_font(r, 12, italic=True, name="Cambria Math")


def center(text, size=12, bold=False, italic=False, after=0, spacing=1.15):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = spacing
    r = p.add_run(text)
    set_font(r, size, bold=bold, italic=italic)
    return p


def front_heading(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(18)
    r = p.add_run(text)
    set_font(r, 16, bold=True)


def toc(instr):
    p = doc.add_paragraph()
    add_field(p, instr)


def page_break():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


# --------------------------------------------------------------------------------------------
# front matter
# --------------------------------------------------------------------------------------------
setup_styles()
sec = doc.sections[0]
margins(sec)
page_numbers(sec, "lowerRoman", 1, first_page_blank=True)

center(f"\"{TITLE}\"", 16, bold=True, after=14)
center("A", 12, bold=True, italic=True)
center("Project Report", 12, bold=True, italic=True)
center("submitted in partial fulfillment of the", 12, italic=True)
center("requirements for the award of the degree of", 12, italic=True, after=14)
center("BACHELOR OF TECHNOLOGY", 14, bold=True)
center("in", 14, bold=True)
center("COMPUTER SCIENCE & ENGINEERING", 14, bold=True, after=14)
center("by", 12, bold=True, after=6)
tt = doc.add_table(rows=1, cols=2)
tt.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, h in enumerate(["Name", "SAP ID"]):
    r = tt.rows[0].cells[i].paragraphs[0].add_run(h)
    set_font(r, 12, bold=True)
    tt.rows[0].cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
for n, s in TEAM:
    cells = tt.add_row().cells
    for i, v in enumerate([n, s]):
        r = cells[i].paragraphs[0].add_run(v)
        set_font(r, 12)
        cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        cells[i].paragraphs[0].paragraph_format.space_after = Pt(0)
        cells[i].paragraphs[0].paragraph_format.line_spacing = 1.1
center("", after=6)
center("under the guidance of", 12, bold=True, italic=True)
center(GUIDE, 14, bold=True, after=10)
lp = doc.add_paragraph()
lp.alignment = WD_ALIGN_PARAGRAPH.CENTER
lp.add_run().add_picture(os.path.join(FIG, "upes_logo_0.png"), width=Inches(1.3))
center("School of Computer Science", 15, bold=True)
center("University of Petroleum & Energy Studies", 15, bold=True)
center("Bidholi, Via Prem Nagar, Dehradun, Uttarakhand", 13, bold=True)
center("December \u2013 2026", 12, bold=True)

# Declaration
page_break()
front_heading("CANDIDATE'S DECLARATION")
p = para("", indent=True)
add_rich(p, f"We hereby certify that the project work entitled **\"{TITLE}\"** in partial fulfilment of the "
            "requirements for the award of the Degree of BACHELOR OF TECHNOLOGY in COMPUTER SCIENCE AND "
            "ENGINEERING with specialization in **AIML** and submitted to the School of Computer Science, University "
            "of Petroleum & Energy Studies, Dehradun, is an authentic record of our work carried out during a period "
            f"from **July, 2026** to **December, 2026** under the supervision of **{GUIDE}, School of Computer "
            "Science, UPES Dehradun**.")
para("The matter presented in this project has not been submitted by us for the award of any other degree of this "
     "or any other University. The use of generative AI tools is declared at the start of each chapter, in line "
     "with the University's guidelines.")
for n, s in TEAM:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(f"{n}   (SAP ID {s})")
    set_font(r, 12, bold=True)
para("")
para("This is to certify that the above statement made by the candidates is correct to the best of my knowledge.",
     indent=False)
para("")
p = doc.add_paragraph()
p.paragraph_format.tab_stops.add_tab_stop(Inches(6.2), 2)
r = p.add_run(f"Date: ____________\t({GUIDE})")
set_font(r, 12, bold=False)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
r = p.add_run("Project Guide")
set_font(r, 12)

# Acknowledgement
page_break()
front_heading("ACKNOWLEDGEMENT")
para(f"We wish to express our deep gratitude to our guide, {GUIDE}, for her advice, encouragement and constant "
     "support throughout our project work. Her questions about how the system would behave with real users shaped "
     "several of the design decisions in this report.")
para("We sincerely thank the Head of the Department for the support given to us during the project. We are also "
     "grateful to the Dean, SoCS, UPES, for giving us the facilities we needed, and to our Course Coordinator and "
     "Activity Coordinator for timely information and support.")
para("We thank the people who released the public datasets used here: the Mental Health Text Classification "
     "dataset on Kaggle that our first models were trained on, and the Sentiment Analysis for Mental Health corpus "
     "that we added in the final phase. We also thank the open-source communities behind PyTorch, Hugging Face "
     "Transformers, scikit-learn, FastAPI and React.")
para("We would like to thank all our friends for their help and constructive criticism during our project work. "
     "Finally, we have no words to express our gratitude to our parents, who have shown us this world and supported "
     "us in everything.")
ta = doc.add_table(rows=1, cols=2)
ta.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, h in enumerate(["Name", "SAP ID"]):
    r = ta.rows[0].cells[i].paragraphs[0].add_run(h)
    set_font(r, 12, bold=True)
for n, s in TEAM:
    cells = ta.add_row().cells
    for i, v in enumerate([n, s]):
        r = cells[i].paragraphs[0].add_run(v)
        set_font(r, 12)

# Abstract
page_break()
front_heading("ABSTRACT")
para("Mental health problems often show up first in how people write: the words they choose in a journal, a chat "
     "message or a forum post. Clinicians cannot read everything their patients write between appointments, and most "
     "screening still relies on questionnaires filled in at the clinic. This project, Mentalysis, asks whether a "
     "text classifier can read short free-text check-ins and flag signs of anxiety, depression or suicidal thinking "
     "early enough to be useful, while staying honest about how accurate it is.")
para("We built a complete system around that classifier. A patient-facing web app collects a daily check-in "
     "(mood, sleep, energy and a short journal entry), sends the text to a FastAPI service and returns a plain-language "
     "insight with suggestions, including crisis-line details when the text indicates risk. A clinician console shows "
     "every check-in with a 0\u2013100 risk score, a risk trend, a word-level explanation of each prediction, batch "
     "screening of CSV files and downloadable PDF reports.")
para("For the model we first fine-tuned RoBERTa-base and DistilBERT on a balanced 12,000-post dataset. Because "
     "the transformers had to be trained on a laptop CPU, we then added a second public corpus of about 53,000 posts, "
     "mapped its labels onto our four classes and trained a word and character n-gram TF-IDF logistic regression on "
     "46,805 posts. The final hybrid model averages the probabilities of RoBERTa and the TF-IDF model, with the "
     "weight (0.35 for RoBERTa) tuned on a validation split. We evaluate everything on a held-out 15% of the original "
     "dataset that never enters training.")
para(f"On these 1,787 test posts the hybrid model reaches {pct(BENCH[3]['Accuracy'])} accuracy, "
     f"{pct(BENCH[3]['F1-Score'])} macro F1-score and a ROC-AUC of {float(BENCH[3]['ROC-AUC']):.3f}, against "
     f"{pct(BENCH[0]['Accuracy'])} for RoBERTa alone and {pct(BENCH[1]['Accuracy'])} for the same TF-IDF model trained "
     "on the original data only. The most common error is confusing depression with suicidal posts. The full system "
     "runs on a single laptop, answers a check-in in well under a second, and passes its automated test suite.")
p = para("", indent=False)
add_rich(p, "**Keywords:** mental health screening, text classification, RoBERTa, TF-IDF, model fusion, "
            "explainable AI, FastAPI, React, digital mental health")

# TOC / lists
page_break()
front_heading("TABLE OF CONTENTS")
toc('TOC \\o "1-2" \\h \\z \\u')
page_break()
front_heading("LIST OF FIGURES")
toc('TOC \\h \\z \\c "Figure"')
page_break()
front_heading("LIST OF TABLES")
toc('TOC \\h \\z \\c "Table"')

# main body section, arabic numbering
body = doc.add_section(WD_SECTION.NEW_PAGE)
margins(body)
page_numbers(body, "decimal", 1)
body.different_first_page_header_footer = False

# --------------------------------------------------------------------------------------------
# Chapter 1
# --------------------------------------------------------------------------------------------
heading("1. INTRODUCTION", 1)
q = doc.add_paragraph()
q.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
q.paragraph_format.left_indent = Inches(0.3)
q.paragraph_format.right_indent = Inches(0.3)
q.paragraph_format.line_spacing = 1.15
q.paragraph_format.space_after = Pt(12)
r = q.add_run("Author declaration and use of AI tools: ")
set_font(r, 11, bold=True, italic=True)
r = q.add_run(AI_NOTE)
set_font(r, 11, italic=True)

heading("1.1 Background and Motivation", 2)
para("The World Health Organization estimated in its 2022 World Mental Health Report that close to one in eight "
     "people worldwide live with a mental disorder, and that anxiety and depressive disorders are the most common. "
     "Most of these people never receive care, and among those who do, the gap between appointments can be weeks. "
     "What happens in that gap is mostly invisible to the clinician.")
para("At the same time, people write a lot about how they feel. Journaling apps, messaging and online forums such "
     "as Reddit hold large amounts of first-person text about stress, low mood and crisis. Research going back more "
     "than a decade (Coppersmith et al., 2014; De Choudhury et al., 2013) has shown that this kind of text carries "
     "measurable signals of mental health conditions. The open question for a practical system is less whether the "
     "signal exists and more how to turn it into something a patient will use daily and a clinician can trust.")
para("Mentalysis is our attempt at that. A patient writes a short daily check-in. The system classifies the text "
     "into one of four categories (Normal, Anxiety, Depression or Suicidal), turns the result into a risk score and "
     "practical suggestions, and makes every check-in visible to a clinician with an explanation of why the model "
     "decided what it did. The system is a screening aid. It does not diagnose anyone, and it says so on every screen "
     "where a result appears.")

heading("1.2 Problem Statement", 2)
para("Clinicians need early warning of deterioration between visits, but they cannot read every message a patient "
     "writes, and questionnaires such as the PHQ-9 are filled in only occasionally. Keyword-based tools that count "
     "words like \"sad\" or \"anxious\" miss context and negation. Deep learning classifiers do better, "
     "but they are usually reported as a single accuracy number on data similar to what they were trained on, offer no "
     "explanation to the clinician, and stop at the notebook stage without an interface anyone can use. There is a "
     "need for a screening system that classifies free text into clinically meaningful categories with honest, "
     "held-out accuracy figures, explains each decision at the word level, and is delivered through interfaces built "
     "for both the patient and the clinician, all on ordinary hardware.")

heading("1.3 Objectives", 2)
para("**Main objective.** To design, build and evaluate an AI-assisted system that screens patients' free-text "
     "check-ins for signs of anxiety, depression and suicidal thinking and presents the results to patients and "
     "clinicians.", indent=False)
para("**Sub-objectives.**", indent=False, after=2)
bullets([
    "To clean and analyse a balanced four-class mental health text dataset, and to extend it with a second public "
    "corpus that can be trained on within a laptop's limits.",
    "To train and compare a TF-IDF baseline, DistilBERT and RoBERTa-base, and to combine the best transformer with a "
    "multi-dataset TF-IDF model into a single hybrid classifier.",
    "To evaluate every model on the same held-out test split that is removed from all training data.",
    "To turn class probabilities into a 0\u2013100 risk score, a traffic-light level and tailored recommendations, with "
    "crisis-line information for the highest-risk class.",
    "To explain each prediction by measuring how much every word changes the predicted probability.",
    "To deliver the system as a FastAPI service, a React patient app and a clinician console, with automated tests "
    "and a one-click start script.",
])

heading("1.4 System Overview", 2)
para("Fig. 1.1 shows the system in two halves. The offline half runs once: it merges the two datasets, holds out "
     "the test split, trains the TF-IDF model and tunes the blend weight against the already fine-tuned RoBERTa model. "
     "The online half runs for every check-in: the patient app sends the text to the API, the hybrid predictor "
     "returns class probabilities, and the API adds the risk score, emotions and recommendation before replying. The "
     "check-in is logged in the background, and the clinician console polls the log every 15 seconds.")
figure(os.path.join(FIG, "system_architecture.png"),
       "System architecture: the offline pipeline that trains and tunes the hybrid model, and the live path "
       "followed by every check-in", 6.2)

heading("1.5 Summary of Contributions", 2)
bullets([
    "**A leakage-free, two-dataset training set.** We merge 8,337 training posts from the original dataset with "
    "about 38,500 posts from a second public corpus, after removing every post that also appears in our validation "
    "or test splits (2,867 such overlaps were found and dropped).",
    "**A hybrid classifier that runs on a laptop.** Blending RoBERTa with a word and character n-gram TF-IDF model "
    f"raises held-out accuracy from {pct(BENCH[0]['Accuracy'])} (RoBERTa alone) to {pct(BENCH[3]['Accuracy'])}. "
    "Training the TF-IDF part takes about two and a half minutes on a CPU.",
    "**Word-level explanations for clinicians.** A leave-one-out attribution engine marks the words that "
    "pushed a prediction towards or away from its class, directly on the patient's text.",
    "**Two working interfaces.** A patient app for daily check-ins, journaling, insights and guided breathing, and a "
    "clinician console with an overview, risk alerts, a searchable patient feed, batch screening and model "
    "benchmarks.",
], numbered=True)

heading("1.6 Results in Brief", 2)
para("Table 1.1 summarises the headline results. All four models were scored on the same 1,787 held-out posts.")
table("Summary of held-out test results (N = 1,787)",
      ["Model", "Training data", "Accuracy", "Macro F1", "ROC-AUC"],
      [["RoBERTa-base (fine-tuned)", "Original dataset", pct(BENCH[0]["Accuracy"]), pct(BENCH[0]["F1-Score"]),
        f"{float(BENCH[0]['ROC-AUC']):.3f}"],
       ["TF-IDF LR", "Original dataset", pct(BENCH[1]["Accuracy"]), pct(BENCH[1]["F1-Score"]),
        f"{float(BENCH[1]['ROC-AUC']):.3f}"],
       ["TF-IDF LR", "Both datasets", pct(BENCH[2]["Accuracy"]), pct(BENCH[2]["F1-Score"]),
        f"{float(BENCH[2]['ROC-AUC']):.3f}"],
       ["Hybrid (0.35 RoBERTa + 0.65 TF-IDF)", "Both datasets", pct(BENCH[3]["Accuracy"]),
        pct(BENCH[3]["F1-Score"]), f"{float(BENCH[3]['ROC-AUC']):.3f}"]],
      [2.2, 1.3, 0.9, 0.9, 0.8], bold_last=True)

heading("1.7 Project Planning", 2)
para("The project ran from July to December 2026. Fig. 1.2 shows the plan as it was actually followed. The "
     "largest change from the original plan was the last phase: once the dashboards were working, we found that the "
     "RoBERTa model trained on a CPU was the weakest part of the system, and we spent the final month on the second "
     "dataset and the hybrid model rather than on further interface work.")
figure(os.path.join(FIG, "project_timeline.png"), "Project timeline (July to December 2026)", 6.2)

heading("1.8 Organisation of the Report", 2)
para("Chapter 2 reviews related work. Chapter 3 covers system analysis and design, including the use case model, "
     "activity, sequence and class diagrams. Chapter 4 describes the data and how the splits were built. Chapter 5 "
     "covers the models, the hybrid fusion, the risk score and the explanation engine. Chapter 6 reports results. "
     "Chapter 7 describes the implementation and shows the output screens. Chapter 8 discusses limitations and "
     "future work, and Chapter 9 concludes.")

# --------------------------------------------------------------------------------------------
# Chapter 2
# --------------------------------------------------------------------------------------------
chapter("2. RELATED WORK", AI_NOTE)
heading("2.1 Lexicon-Based Analysis", 2)
para("Early computational work on mental health text counted words from hand-built dictionaries. LIWC "
     "(Tausczik and Pennebaker, 2010) groups words into psychological categories such as negative emotion, first-person "
     "pronouns and cognitive processes, and higher use of first-person singular pronouns and negative emotion words "
     "has been linked to depression in several studies. Lexicons are transparent and cheap, but they ignore word order, "
     "so \"I am not sad anymore\" scores as sad. Our sentiment and emotion layer still uses a small lexicon, "
     "but only as a secondary signal on top of the classifier.")

heading("2.2 Classical Machine Learning on Social Media Text", 2)
para("De Choudhury et al. (2013) predicted depression from Twitter activity before diagnosis, and Coppersmith et "
     "al. (2014) showed that simple language models over tweets can separate users who disclosed a diagnosis from "
     "controls. Yates et al. (2017) built large Reddit datasets for depression and self-harm risk and showed that "
     "careful data collection matters as much as the model. On general text classification, Wang and Manning (2012) "
     "found that linear models over word bigrams are very strong baselines for sentiment, and Joulin et al. (2017) "
     "reached similar conclusions with fastText. These results are the reason we kept a TF-IDF model in the final "
     "system instead of discarding it after the transformers were trained.")

heading("2.3 Transformer Models for Mental Health", 2)
para("Pre-trained transformers (Vaswani et al., 2017; Devlin et al., 2019) changed text classification by learning "
     "context from large corpora before fine-tuning. RoBERTa (Liu et al., 2019) improves BERT's pre-training recipe, "
     "and DistilBERT (Sanh et al., 2019) keeps most of BERT's accuracy at about 60% of the size. Ji et al. (2022) "
     "released MentalBERT and MentalRoBERTa, further pre-trained on Reddit mental health communities, and reported gains "
     "over general-purpose models on depression and suicidal ideation detection. Their results also show the cost: "
     "such models need GPU training, which our project did not have.")

heading("2.4 Explainability", 2)
para("A clinician needs to see why a post was flagged. LIME (Ribeiro et al., 2016) explains a prediction by fitting "
     "a simple model on perturbed copies of the input, and SHAP (Lundberg and Lee, 2017) assigns each feature a share "
     "of the prediction based on Shapley values. Both are model-agnostic but can be slow. We use the simplest member "
     "of this family, leave-one-out occlusion: remove one word at a time and record how much the predicted "
     "probability drops. It is easy to explain to a clinician and fast enough when all perturbed copies are scored in "
     "one batch.")

heading("2.5 Digital Mental Health Tools", 2)
para("Conversational and self-help apps have been tested in trials. Fitzpatrick et al. (2017) found that two weeks of "
     "use of Woebot, a CBT-based chatbot, reduced depression symptoms in students compared with an information-only "
     "control. Most commercial apps, though, do not share what their models detect with a clinician, and research "
     "classifiers rarely come with an app. Mentalysis sits between these: a simple self-help app for the patient that "
     "feeds an explained screening view for the clinician.")

heading("2.6 Positioning of This Work", 2)
para("Table 2.1 compares this project with the closest prior work along the dimensions that mattered to us.")
table("Comparison with closest prior work",
      ["Study", "Data", "Model", "Explains decisions", "Usable interface"],
      [["Coppersmith et al. (2014)", "Twitter users", "Character n-gram language models", "No", "No"],
       ["De Choudhury et al. (2013)", "Twitter users", "SVM on behavioural and language features", "Partly (features)",
        "No"],
       ["Yates et al. (2017)", "Reddit (RSDD)", "CNN over posts", "No", "No"],
       ["Ji et al. (2022) MentalBERT", "Reddit", "Domain-adapted BERT / RoBERTa", "No", "No"],
       ["Fitzpatrick et al. (2017) Woebot", "Chat with students", "Scripted CBT agent", "N/A", "Yes (patient only)"],
       ["This work (2026)", "Two public datasets, 46,805 posts", "RoBERTa + TF-IDF hybrid",
        "Yes (word-level)", "Yes (patient and clinician)"]],
      [1.6, 1.3, 1.5, 1.0, 1.1], size=10, bold_last=True)

# --------------------------------------------------------------------------------------------
# Chapter 3
# --------------------------------------------------------------------------------------------
chapter("3. SYSTEM ANALYSIS AND DESIGN", AI_NOTE)
heading("3.1 Existing System", 2)
para("Today a patient's state between appointments is usually tracked with periodic questionnaires (PHQ-9 for "
     "depression, GAD-7 for anxiety) and whatever the patient chooses to report at the next visit. Digital mood "
     "trackers exist, but they mostly record a self-rated score, and the free text a patient writes is rarely read "
     "by anyone. Automated text tools that do exist tend to be either keyword counters, which miss context, or "
     "research classifiers without an interface or an explanation.")

heading("3.2 Proposed System", 2)
para("Mentalysis connects the patient's daily writing to the clinician through a classifier. The patient app asks "
     "three quick questions (mood, sleep, energy) and for a few sentences of free text. The API classifies the text "
     "with the hybrid model and returns a result within a second. The patient sees a short, non-clinical summary with "
     "suggestions. The clinician sees the same check-in with the full probability breakdown, a risk score and, on "
     "request, a word-level explanation. High-risk check-ins are raised to the top of the clinician's overview.")

heading("3.3 Requirement Analysis", 2)
table("Functional and non-functional requirements",
      ["ID", "Requirement", "Type"],
      [["FR-1", "Classify a text into Normal, Anxiety, Depression or Suicidal with class probabilities", "Functional"],
       ["FR-2", "Compute a 0-100 risk score, risk level and recommendation for every prediction", "Functional"],
       ["FR-3", "Show crisis-line information to the patient when the predicted class is Suicidal", "Functional"],
       ["FR-4", "Store each patient check-in with time, name and result for clinician review", "Functional"],
       ["FR-5", "Explain a prediction by scoring the influence of each word", "Functional"],
       ["FR-6", "Screen a CSV of many texts in one request and allow download of the results", "Functional"],
       ["FR-7", "Generate a PDF screening report for a single assessment", "Functional"],
       ["FR-8", "Let the clinician switch between hybrid, RoBERTa, TF-IDF and baseline models", "Functional"],
       ["NFR-1", "Answer a single check-in in under one second on a laptop CPU", "Non-functional"],
       ["NFR-2", "Report accuracy only on data never used for training or tuning", "Non-functional"],
       ["NFR-3", "Keep the patient's journal on the patient's device (browser storage)", "Non-functional"],
       ["NFR-4", "Run fully on one machine with a one-click start script", "Non-functional"]],
      [0.6, 4.4, 1.1], size=10)

heading("3.4 Use Case Model for Requirement Analysis", 2)
para("Fig. 3.1 shows the use case model. There are four actors. The **Patient** registers with a display name, "
     "submits daily check-ins, reads the AI insight, browses the journal and insights, and can start a breathing "
     "exercise. The **Clinician** monitors the overview and risk trend, reviews the patient feed, assesses individual "
     "statements, views explanations, downloads PDF reports, runs batch screening and switches the active model. The "
     "**AI model** is a system actor that performs the classification, and the **Data scientist / admin** retrains and "
     "evaluates models offline.")
para("Both \"Submit daily check-in\" and \"Assess a statement\" include the shared use case "
     "\"Classify text and compute risk score\", which in turn includes \"Log submission\" for patient "
     "check-ins. \"Receive crisis-line guidance\" extends \"View AI insight\": it only happens when the "
     "predicted class is Suicidal. Table 3.2 describes each use case.")
figure(os.path.join(FIG, "use_case_diagram.png"), "Use case model for the Mentalysis system", 6.2)
table("Use case descriptions",
      ["UC", "Use case", "Actor", "Description"],
      [["UC-1", "Register / enter display name", "Patient", "Patient enters a name; optionally loads a week of sample "
                                                            "history for demonstration"],
       ["UC-2", "Submit daily check-in", "Patient", "Mood, sleep hours, energy and free text are sent to POST /predict"],
       ["UC-3", "View AI insight", "Patient", "Shows the predicted state in plain words, probabilities, emotional tone and "
                                             "three suggestions"],
       ["UC-4", "Receive crisis-line guidance", "Patient", "Extends UC-3 when the class is Suicidal: 988 (US) and local "
                                                          "emergency guidance shown first"],
       ["UC-5", "Browse journal / insights", "Patient", "Search and filter past entries; charts of wellbeing, sleep, "
                                                       "energy and mood"],
       ["UC-6", "Guided breathing", "Patient", "Box, 4-7-8 or quick breathing pattern with an animated guide"],
       ["UC-7", "Monitor overview", "Clinician", "KPIs, risk trend of the last 30 check-ins, class distribution and "
                                                "the list of entries that need attention"],
       ["UC-8", "Review patient feed", "Clinician", "All check-ins, newest first, with search and risk-level filter"],
       ["UC-9", "Assess a statement", "Clinician", "Classify any text without logging it as a patient check-in"],
       ["UC-10", "View word-level explanation", "Clinician", "Leave-one-out attribution shown as highlighted words"],
       ["UC-11", "Download PDF report", "Clinician", "One-page screening report generated by the API"],
       ["UC-12", "Batch CSV screening", "Clinician", "Upload a CSV, classify every row, download the results"],
       ["UC-13", "Switch model / view benchmarks", "Clinician", "Change the active model and see held-out metrics"],
       ["UC-14", "Classify text and compute risk", "AI model", "Hybrid inference, risk score, sentiment and emotions"],
       ["UC-15", "Retrain / evaluate models", "Data scientist", "Run src/train_hybrid.py and src/report_figures.py"]],
      [0.55, 1.55, 0.9, 3.1], size=9.5)

heading("3.5 Activity Diagram", 2)
para("Fig. 3.2 follows one patient check-in from opening the app to seeing the result. Two decisions shape the "
     "flow. If the API cannot be reached, the app shows an error and keeps the draft so nothing the patient wrote is "
     "lost. If the model predicts the Suicidal class, the crisis card is shown above the normal insight.")
figure(os.path.join(FIG, "activity_diagram.png"), "Activity diagram for a patient check-in", 4.2)

heading("3.6 Sequence Diagram", 2)
para("Fig. 3.3 shows the messages exchanged for the same check-in. The API writes the log entry in a FastAPI "
     "background task after the response has been sent, so disk access never delays the patient. The clinician "
     "console does not need a push channel: it polls GET /logs every 15 seconds, which is enough for a screening "
     "workflow.")
figure(os.path.join(FIG, "sequence_diagram.png"), "Sequence diagram: from patient check-in to clinician console",
       6.2)

heading("3.7 Object and Class Design", 2)
para("Fig. 3.4 shows the main classes. MentalHealthPredictor is the centre of the system. It loads whichever model "
     "is active, caches results for repeated texts in an LRU cache, and for the hybrid model calls both RoBERTa and "
     "the TfidfEnsemble before blending their probabilities. TextExplainer wraps a predictor and produces word "
     "attributions. The FastAPI application holds one shared predictor and explainer, created once at start-up.")
figure(os.path.join(FIG, "class_diagram.png"), "Class diagram of the main components", 6.2)

heading("3.8 Modules", 2)
table("System modules and their source files",
      ["Module", "Responsibility", "Main files"],
      [["Pre-processing", "Cleaning, de-duplication, splitting", "src/preprocessing.py, src/dataset.py"],
       ["Training", "Baseline, DistilBERT and RoBERTa fine-tuning with focal loss", "src/train.py, "
                                                                                    "Mentalysis_Training.py"],
       ["Hybrid training", "Second dataset, TF-IDF model, blend weight tuning", "src/train_hybrid.py"],
       ["Inference", "Model loading, caching, risk score, emotions", "src/predict.py"],
       ["Explainability", "Leave-one-out word attribution", "src/explainability.py"],
       ["API", "REST endpoints, logging, PDF reports, serves clinician console", "src/api.py"],
       ["Clinician console", "Overview, assessment, feed, batch, benchmarks", "src/templates/clinician.html"],
       ["Patient app", "Check-in, journal, insights, breathing", "patient-dashboard/src"],
       ["Evaluation", "Benchmarks, confusion matrices, ROC curves", "src/evaluate.py, src/report_figures.py"]],
      [1.4, 2.8, 1.9], size=10)

# --------------------------------------------------------------------------------------------
# Chapter 4
# --------------------------------------------------------------------------------------------
chapter("4. DATA: CORPORA, PRE-PROCESSING AND SPLITS", AI_NOTE)
heading("4.1 Primary Dataset", 2)
para("The project started from the Mental Health Text Classification dataset published on Kaggle. It has 12,000 "
     "posts with two columns, the text and a status label, and is balanced at 3,000 posts for each of Normal, "
     "Depression, Anxiety and Suicidal. Posts are mostly first-person Reddit-style writing with an average of 90 "
     "words after cleaning. Cleaning removed 90 posts that were empty or exact duplicates, leaving 11,910.")

heading("4.2 Second Corpus", 2)
para("To give the model more variety we added the Sentiment Analysis for Mental Health corpus (Sarkar, Kaggle), "
     "which combines several public sources into 53,043 statements with seven labels. We checked the overlap first: "
     "9,278 of its posts also appear in our primary dataset, which suggests the two share upstream sources. Table 4.1 "
     "shows how its labels were mapped.")
table("Label mapping of the second corpus",
      ["Original label", "Posts", "Mapped to", "Reason"],
      [["Normal", "16,351", "Normal", "Same meaning"],
       ["Depression", "15,404", "Depression", "Same meaning"],
       ["Suicidal", "10,653", "Suicidal", "Same meaning"],
       ["Anxiety", "3,888", "Anxiety", "Same meaning"],
       ["Stress", "2,669", "Anxiety", "Stress posts describe worry and tension close to our anxiety class"],
       ["Bipolar", "2,877", "Dropped", "No matching class in our label set"],
       ["Personality disorder", "1,201", "Dropped", "No matching class in our label set"]],
      [1.4, 0.7, 1.0, 3.0], size=10)
para("Mapping Stress to Anxiety was a judgement call. It helps the Anxiety class, which is the smallest in the second "
     "corpus, but it means some posts about everyday pressure are now labelled as anxiety. We return to this in "
     "Chapter 8.")

heading("4.3 Text Pre-processing", 2)
para("Both datasets go through the same cleaning function used at serving time (Fig. 4.1), so the model never sees "
     "text formatted differently from what the API will send it. Text is lower-cased, URLs and emojis are removed, "
     "and only letters, digits, whitespace and basic punctuation (. , ! ? ') are kept. Empty and duplicate rows are "
     "then dropped.")
figure(os.path.join(FIG, "preprocessing_pipeline.png"), "Text pre-processing pipeline", 6.2)

heading("4.4 Leakage-Free Splits", 2)
para("The test set must contain posts the model has never seen, including through the second corpus. We split the "
     "cleaned primary dataset 70 / 15 / 15 with stratification and a fixed seed, then removed from the second corpus "
     "every post whose cleaned text matched a validation or test post. This removed 2,867 posts that would otherwise "
     "have leaked into training. Table 4.2 shows the final sizes.")
table("Final data splits",
      ["Split", "Source", "Posts", "Normal", "Depression", "Anxiety", "Suicidal"],
      [["Train (original only)", "Primary", "8,337", "-", "-", "-", "-"],
       ["Train (merged)", "Primary + second corpus", "46,805", "15,465", "14,659", "6,305", "10,376"],
       ["Validation", "Primary", "1,786", "-", "-", "-", "-"],
       ["Test", "Primary", "1,787", "448", "449", "440", "450"]],
      [1.4, 1.5, 0.65, 0.65, 0.8, 0.65, 0.65], size=10)
para("The validation split is used only to choose the blend weight. The test split was read once, after all "
     "choices were fixed.")

heading("4.5 Limitations of the Data", 2)
bullets([
    "Labels come from the communities posts were collected from (for example, a post in a depression forum is "
    "labelled Depression), not from clinical assessment.",
    "Most posts are long Reddit-style messages, while real check-ins are often one or two sentences.",
    "The merged training set is no longer balanced: Anxiety has 6,305 posts against 15,465 for Normal. We use "
    "class-balanced weights in the logistic regression to compensate.",
    "All text is in English.",
])

# --------------------------------------------------------------------------------------------
# Chapter 5
# --------------------------------------------------------------------------------------------
chapter("5. MODELS, HYBRID FUSION, RISK SCORING AND EXPLAINABILITY", AI_NOTE)
heading("5.1 Problem Formulation", 2)
para("Given a cleaned text x, the classifier outputs a probability vector p(x) = (p_Normal, p_Depression, p_Anxiety, "
     "p_Suicidal) that sums to one. The predicted class is the one with the highest probability, and its probability "
     "is reported as the confidence. Everything shown to users (risk score, emotions, recommendation) is derived from "
     "this vector.")

heading("5.2 Transformer Models", 2)
para("RoBERTa-base (125 M parameters) and DistilBERT (66 M parameters) were fine-tuned with a linear classification "
     "head. Training used AdamW, a linear warm-up over the first 10% of steps, gradient clipping and focal loss "
     "(Lin et al., 2017) with \u03b3 = 2, which down-weights easy examples so training focuses on the hard ones. Early "
     "stopping watched validation loss with a patience of four epochs.")
table("Transformer fine-tuning settings",
      ["Setting", "Value"],
      [["Optimizer", "AdamW, learning rate 2e-5, weight decay 0.01"],
       ["Schedule", "Linear warm-up (10% of steps), then linear decay"],
       ["Loss", "Focal loss, \u03b3 = 2.0"],
       ["Batch size / max length", "8 / 256 tokens"],
       ["Epochs", "Up to 10, early stopping with patience 4"],
       ["Hardware", "Laptop CPU (no GPU)"],
       ["Best checkpoint (RoBERTa)", "Epoch 4: validation loss 0.6095, validation accuracy 80.5%"]],
      [2.2, 3.9], size=10.5)
para("Because the transformers were trained on a CPU, each epoch was slow and training was limited to a subset of "
     "the data. The training log shows that by epoch 8 training accuracy had reached 99.9% while validation loss "
     "had risen from 0.61 to 0.92: the model was memorising its training set. This is the main reason the "
     "transformer alone did not end up as the best model.")

heading("5.3 Multi-Dataset TF-IDF Model", 2)
para("The second model is deliberately simple, so that it can use all 46,805 training posts on a CPU. Each text is "
     "turned into two TF-IDF vectors: one over words and word pairs (up to 250,000 features, minimum document "
     "frequency 2) and one over character sequences of length 3 to 5 inside word boundaries (up to 300,000 features). "
     "Character n-grams help with spelling variation and informal writing such as \"sooo tired\" or "
     "\"cant sleep\". Both use sub-linear term frequency. The two vectors are concatenated and fed to a "
     "multinomial logistic regression with C = 6 and balanced class weights.")
para("Training takes about 150 seconds for both TF-IDF models (one on the original data, one on the merged data) on "
     "a laptop CPU, and prediction takes a few milliseconds per text.")

heading("5.4 Hybrid Fusion", 2)
para("The hybrid model takes a weighted average of the two probability vectors:")
equation("p_hybrid(x) = w \u00b7 p_RoBERTa(x) + (1 \u2212 w) \u00b7 p_TF-IDF(x)")
para("We tried w from 0 to 1 in steps of 0.05 and chose the value with the best macro F1-score on the validation "
     "split. The best value was w = 0.35 (validation macro F1 0.824). Averaging probabilities is one of the oldest "
     "and most reliable ways to combine classifiers (Kittler et al., 1998), and it helps most when the two models "
     "make different mistakes, as a transformer and a bag-of-n-grams model tend to. The weight and the list of "
     "datasets are saved in models/hybrid_config.json, and the API loads the hybrid model by default.")

heading("5.5 Risk Score and Recommendations", 2)
para("Each class maps to a band of the 0\u2013100 risk scale, and the model's confidence places the score inside "
     "the band. Table 5.2 shows the mapping. A confident Normal prediction gets a low score, while a confident "
     "Suicidal prediction gets a score near 100.")
table("Risk score bands",
      ["Predicted class", "Risk score", "Risk level", "Traffic light", "Patient guidance"],
      [["Normal", "25 \u00d7 confidence", "Low", "Green", "Keep healthy habits"],
       ["Anxiety", "25 + 25 \u00d7 confidence", "Moderate", "Yellow", "Breathing, grounding, talk to someone"],
       ["Depression", "50 + 25 \u00d7 confidence", "High", "Orange", "Small steps, reach out, see a professional"],
       ["Suicidal", "75 + 25 \u00d7 confidence", "Critical", "Red", "Crisis line (988 in the US) and emergency "
                                                                     "services"]],
      [1.1, 1.4, 0.9, 0.9, 1.8], size=10)
para("The risk score is a ranking aid for the clinician's feed, not a calibrated clinical probability. Sentiment "
     "and a five-way emotion breakdown (sadness, fear/anxiety, anger, joy, surprise) are computed from the predicted "
     "class and a small keyword list, and are shown as secondary context only.")

heading("5.6 Word-Level Explanations", 2)
para("For a text of n words, the explainer builds n copies, each with one word removed, and scores all of them in a "
     "single batch together with the original. The attribution of word i is the drop in the probability of the "
     "predicted class when that word is removed:")
equation("a_i = p_c(x) \u2212 p_c(x without word i)")
para("A positive value means the word pushed the text towards the predicted class. The clinician console shades "
     "each word red or blue in proportion to its attribution (Fig. 7.7). Because the explainer only needs a "
     "predict_batch method, it works unchanged with every model the API can load, including the hybrid.")

# --------------------------------------------------------------------------------------------
# Chapter 6
# --------------------------------------------------------------------------------------------
chapter("6. RESULTS", AI_NOTE)
heading("6.1 Evaluation Protocol", 2)
para("All models are scored on the same 1,787 test posts (Section 4.4). We report accuracy, macro-averaged "
     "precision, recall and F1-score, and one-vs-rest ROC-AUC. Macro averages weight the four classes equally, which "
     "matters because a model that is good on Normal posts but poor on Suicidal posts would be dangerous here.")

heading("6.2 Headline Results", 2)
table("Held-out test results for all models (N = 1,787)",
      ["Model", "Accuracy", "Precision", "Recall", "F1-score", "ROC-AUC"],
      [[r["Model"], pct(r["Accuracy"]), pct(r["Precision"]), pct(r["Recall"]), pct(r["F1-Score"]),
        f"{float(r['ROC-AUC']):.3f}"] for r in BENCH],
      [2.3, 0.8, 0.8, 0.8, 0.8, 0.8], bold_last=True)
para(f"The hybrid model is the best on every metric. Three comparisons explain where the gain comes from. Adding "
     f"the second dataset improves the TF-IDF model from {pct(BENCH[1]['F1-Score'])} to {pct(BENCH[2]['F1-Score'])} "
     f"macro F1. Adding RoBERTa on top adds a further {float(BENCH[3]['F1-Score']) * 100 - float(BENCH[2]['F1-Score']) * 100:.1f} "
     "points. And RoBERTa on its own is the weakest model in the table, which is consistent with the overfitting seen "
     "during its CPU training.")
figure(os.path.join(OUTP, "f1_comparison.png"), "Macro F1-score of each model on the held-out test set", 5.6)

heading("6.3 Per-Class Results", 2)
rows = []
for c in CLASSES:
    rows.append([c] + [f"{PCR[m][c]['f1-score'] * 100:.1f}%" for m in ["roberta", "tfidf", "hybrid"]] +
                [f"{PCR['hybrid'][c]['precision'] * 100:.1f}%", f"{PCR['hybrid'][c]['recall'] * 100:.1f}%"])
table("Per-class F1-score for each model, and hybrid precision and recall",
      ["Class", "RoBERTa F1", "TF-IDF F1", "Hybrid F1", "Hybrid precision", "Hybrid recall"], rows,
      [1.1, 0.95, 0.95, 0.95, 1.1, 1.0])
para("Normal and Anxiety posts are classified well (F1 87.1% and 85.2%). Depression is the hardest class (68.8%), "
     "followed by Suicidal (75.1%). The hybrid model improves Suicidal recall from 70.2% (TF-IDF alone) to 74.9%, "
     "which is the change we care about most, since a missed suicidal post is the worst error the system can make.")

heading("6.4 Confusion Matrix and Error Analysis", 2)
figure(os.path.join(OUTP, "hybrid_test_cm.png"), "Confusion matrix of the hybrid model on the test set", 4.2)
para("Fig. 6.2 shows where the errors are. Of the 449 Depression posts, 99 were predicted as Suicidal, and of the "
     "450 Suicidal posts, 81 were predicted as Depression. Together these 180 posts account for 46% of the 391 "
     "errors. Reading some of them shows why: many Depression posts describe hopelessness and wishing to "
     "disappear, and many Suicidal posts describe the long low mood that came before. The line between the two labels "
     "in the source forums is not sharp, and the model is in part learning which forum a post came from.")
para("From a safety point of view, confusing Depression with Suicidal is less harmful than confusing either with "
     "Normal. Only 19 of the 450 Suicidal posts (4.2%) were predicted as Normal. The clinician console also shows all four probabilities, so a Depression prediction with a high "
     "Suicidal probability is still visible.")

heading("6.5 ROC Curves", 2)
figure(os.path.join(OUTP, "hybrid_roc.png"), "One-vs-rest ROC curves of the hybrid model", 4.4)
para(f"The ROC curves in Fig. 6.3 show that the hybrid model ranks posts well for every class (macro ROC-AUC "
     f"{float(BENCH[3]['ROC-AUC']):.3f}). For screening this ranking matters more than the arg-max label, because the "
     "clinician feed is ordered by risk.")

heading("6.6 A Note on Earlier Reported Figures", 2)
para("An earlier version of this project reported 86.0% accuracy for RoBERTa. We could not reproduce that figure. "
     "The original training log records 75.2% test accuracy on the split used at the time, and on the clean split "
     "used in this report RoBERTa scores 67.0%. We report the lower, reproducible figures here. Everything in this "
     "chapter can be regenerated with python -m src.train_hybrid followed by python -m src.report_figures.")

# --------------------------------------------------------------------------------------------
# Chapter 7
# --------------------------------------------------------------------------------------------
chapter("7. IMPLEMENTATION AND OUTPUT SCREENS", AI_NOTE)
heading("7.1 Technology Stack", 2)
table("Technology stack",
      ["Layer", "Technology", "Purpose"],
      [["Models", "PyTorch, Hugging Face Transformers", "RoBERTa and DistilBERT fine-tuning and inference"],
       ["Models", "scikit-learn", "TF-IDF features, logistic regression, metrics"],
       ["API", "FastAPI, Uvicorn, Pydantic", "REST endpoints, validation, background logging"],
       ["Reports", "fpdf2", "PDF screening reports"],
       ["Patient app", "React 19, Vite, Recharts, lucide-react", "Check-in, journal, charts, breathing"],
       ["Clinician console", "HTML, CSS, JavaScript (no framework)", "Served by FastAPI at /clinician"],
       ["Testing", "pytest, FastAPI TestClient", "API and pre-processing tests"],
       ["Deployment", "Docker, start_servers.bat", "Container image, one-click local start"]],
      [1.3, 2.2, 2.6], size=10)

heading("7.2 REST API", 2)
table("API endpoints",
      ["Method", "Endpoint", "Description"],
      [["POST", "/predict", "Classify one text; logs it unless source is 'clinician'"],
       ["POST", "/predict/batch", "Classify up to 128 texts"],
       ["POST", "/predict/csv", "Classify every row of an uploaded CSV"],
       ["POST", "/explain", "Word-level attribution for one text"],
       ["GET", "/logs", "All patient check-ins, newest first"],
       ["GET", "/benchmarks", "Held-out model comparison table"],
       ["POST", "/model/switch", "Switch between hybrid, roberta, tfidf, distilbert and baseline"],
       ["POST", "/report/pdf", "Generate a PDF screening report"],
       ["GET", "/clinician", "Serves the clinician console"],
       ["GET", "/health", "Readiness, active model and backend"]],
      [0.8, 1.6, 3.7], size=10)
para("The predictor is loaded and warmed up once when the server starts, so the first patient request is as fast as "
     "the rest. Repeated texts are served from an LRU cache of 256 entries.")

heading("7.3 Patient App", 2)
para("The patient app is a React single-page app. It stores the patient's name, entries and settings in the "
     "browser's local storage, so the journal stays on the device. Five pages are available from the sidebar: Home, "
     "Daily Check-in, Journal, Insights and Breathe, with a dark mode.")
figure(os.path.join(SCR, "patient_welcome.png"), "Patient app: welcome screen", 6.0)
figure(os.path.join(SCR, "patient_home.png"), "Patient app: home with wellbeing score and weekly trend", 6.0)
figure(os.path.join(SCR, "patient_result.png"), "Patient app: check-in insight with suggestions", 6.0)
figure(os.path.join(SCR, "patient_crisis.png"), "Patient app: crisis-line card shown for a high-risk check-in", 6.0)
figure(os.path.join(SCR, "patient_insights.png"), "Patient app: insights page", 6.0)

heading("7.4 Clinician Console", 2)
para("The clinician console is a single HTML page served by the API, so it needs no separate build. It has five "
     "views: Overview, Assess Text, Patient Feed, Batch Screening and Model Performance.")
figure(os.path.join(SCR, "clinician_overview.png"), "Clinician console: overview with alerts and risk trend", 6.0)
figure(os.path.join(SCR, "clinician_assess.png"), "Clinician console: assessment with word-level explanation", 6.0)
figure(os.path.join(SCR, "clinician_feed.png"), "Clinician console: patient feed", 6.0)
figure(os.path.join(SCR, "clinician_batch.png"), "Clinician console: batch CSV screening", 6.0)
figure(os.path.join(SCR, "clinician_models.png"), "Clinician console: model performance view", 6.0)

heading("7.5 Testing", 2)
table("Automated tests (all 10 pass)",
      ["Test", "What it checks"],
      [["test_api_root", "Root endpoint reports service and active model"],
       ["test_health_check", "Health endpoint returns healthy"],
       ["test_prediction_endpoint_valid", "Prediction returns class, risk score, traffic light and emotions"],
       ["test_prediction_endpoint_empty", "Empty text is rejected with HTTP 400"],
       ["test_clinician_dashboard_html", "Clinician console is served as HTML"],
       ["test_explain_and_batch_endpoints", "Explanations and batch predictions work"],
       ["test_csv_and_pdf_endpoints", "CSV screening and PDF report generation work"],
       ["test_clean_text", "URLs, emojis and special characters are removed"],
       ["test_preprocess_dataframe", "Missing values and duplicates are dropped"],
       ["test_split_dataset", "Splits have the expected sizes and no overlap"]],
      [2.4, 3.7], size=10)
para("Beyond the unit tests, we tested the full flow by hand and with a scripted browser: a patient check-in "
     "appears in the clinician feed within one polling interval, and a crisis-level check-in moves to the top of the "
     "clinician's attention list.")

heading("7.6 Deployment", 2)
para("start_servers.bat starts both servers in separate windows: the API and clinician console on port 8000 and "
     "the patient app on port 5173. A Dockerfile builds an image with all Python dependencies for running the API "
     "on a server.")

# --------------------------------------------------------------------------------------------
# Chapter 8
# --------------------------------------------------------------------------------------------
chapter("8. LIMITATIONS AND FUTURE ENHANCEMENTS", AI_NOTE)
heading("8.1 Limitations", 2)
bullets([
    "**Labels are not diagnoses.** Training labels come from the forums posts were collected from. The model learns "
    "how people in those forums write, which overlaps with, but is not the same as, clinical presentation.",
    "**Depression and Suicidal are hard to separate.** 180 of the test errors are between these two classes "
    "(Section 6.4).",
    "**Long posts versus short check-ins.** Training posts average 90 to 110 words; real check-ins are often shorter, "
    "and we have not measured accuracy on short texts separately.",
    "**The transformer was trained on a CPU** and overfitted. A GPU run on the full merged data would likely change "
    "the balance of the hybrid.",
    "**Risk scores are not calibrated probabilities.** They are useful for ordering the feed, not as a measure of "
    "actual risk.",
    "**Security.** Check-ins are stored in a local JSON file without authentication or encryption. This is "
    "acceptable for a demonstration and not acceptable for real patient data.",
    "**English only.**",
])
heading("8.2 Future Enhancements", 2)
table("Future work",
      ["Mid-term (3-6 months)", "Long-term (6+ months)"],
      [["Fine-tune RoBERTa (or MentalRoBERTa) on the full merged data on a GPU", "Clinical validation against PHQ-9 "
                                                                               "and GAD-7 scores with consenting "
                                                                               "patients"],
       ["Evaluate separately on short check-in style texts", "Multilingual models (XLM-RoBERTa) for Hindi and "
                                                             "code-mixed text"],
       ["Calibrate risk scores (temperature scaling) and add per-class thresholds", "Trend-based alerts across a "
                                                                                    "patient's history, not single "
                                                                                    "posts"],
       ["Authentication, encrypted database and audit log", "Federated training so patient text never leaves the "
                                                           "clinic"]],
      [3.05, 3.05], size=10)

# --------------------------------------------------------------------------------------------
# Chapter 9
# --------------------------------------------------------------------------------------------
chapter("9. CONCLUSION", AI_NOTE)
para("We set out to build a screening system that reads patients' free-text check-ins and shows clinicians who may "
     "need attention, with accuracy figures we could defend. Mentalysis does this end to end: a patient app for "
     "daily check-ins, a REST API with a hybrid classifier, and a clinician console with alerts, explanations, batch "
     "screening and reports, all running on one laptop.")
para(f"The most useful lesson came late in the project. The fine-tuned RoBERTa model, which we expected to be the "
     f"core of the system, scored only {pct(BENCH[0]['Accuracy'])} on a clean held-out split because it had to be "
     "trained on a CPU and overfitted. A much simpler TF-IDF model trained on four times more data beat it "
     f"comfortably, and averaging the two gave the best result: {pct(BENCH[3]['Accuracy'])} accuracy and "
     f"{float(BENCH[3]['ROC-AUC']):.3f} ROC-AUC. More data mattered more than a bigger model under our constraints.")
para("The remaining errors are mostly between Depression and Suicidal, which is also where clinicians would want the "
     "most care. Mentalysis is a screening aid that helps a clinician decide where to look first. Turning it into a "
     "clinical tool would need validation against clinical assessments, calibrated risk scores and proper security, "
     "which we describe as future work.")

# --------------------------------------------------------------------------------------------
# References
# --------------------------------------------------------------------------------------------
heading("REFERENCES", 1).paragraph_format.page_break_before = True
refs = [
    "World Health Organization (2022). World Mental Health Report: Transforming Mental Health for All. WHO, Geneva.",
    "Coppersmith, G., Dredze, M., & Harman, C. (2014). Quantifying Mental Health Signals in Twitter. Proceedings of "
    "the Workshop on Computational Linguistics and Clinical Psychology, ACL, 51\u201360.",
    "De Choudhury, M., Gamon, M., Counts, S., & Horvitz, E. (2013). Predicting Depression via Social Media. "
    "Proceedings of ICWSM 2013.",
    "Tausczik, Y. R., & Pennebaker, J. W. (2010). The Psychological Meaning of Words: LIWC and Computerized Text "
    "Analysis Methods. Journal of Language and Social Psychology, 29(1), 24\u201354.",
    "Yates, A., Cohan, A., & Goharian, N. (2017). Depression and Self-Harm Risk Assessment in Online Forums. "
    "Proceedings of EMNLP 2017.",
    "Wang, S., & Manning, C. D. (2012). Baselines and Bigrams: Simple, Good Sentiment and Topic Classification. "
    "Proceedings of ACL 2012.",
    "Joulin, A., Grave, E., Bojanowski, P., & Mikolov, T. (2017). Bag of Tricks for Efficient Text Classification. "
    "Proceedings of EACL 2017.",
    "Vaswani, A., Shazeer, N., Parmar, N., et al. (2017). Attention Is All You Need. Advances in Neural Information "
    "Processing Systems (NeurIPS 2017).",
    "Devlin, J., Chang, M.-W., Lee, K., & Toutanova, K. (2019). BERT: Pre-training of Deep Bidirectional "
    "Transformers for Language Understanding. Proceedings of NAACL-HLT 2019.",
    "Liu, Y., Ott, M., Goyal, N., et al. (2019). RoBERTa: A Robustly Optimized BERT Pretraining Approach. "
    "arXiv:1907.11692.",
    "Sanh, V., Debut, L., Chaumond, J., & Wolf, T. (2019). DistilBERT, a Distilled Version of BERT: Smaller, Faster, "
    "Cheaper and Lighter. arXiv:1910.01108.",
    "Ji, S., Zhang, T., Ansari, L., Fu, J., Tiwari, P., & Cambria, E. (2022). MentalBERT: Publicly Available "
    "Pretrained Language Models for Mental Healthcare. Proceedings of LREC 2022.",
    "Ribeiro, M. T., Singh, S., & Guestrin, C. (2016). \"Why Should I Trust You?\" Explaining the Predictions of "
    "Any Classifier. Proceedings of KDD 2016.",
    "Lundberg, S. M., & Lee, S.-I. (2017). A Unified Approach to Interpreting Model Predictions. NeurIPS 2017.",
    "Fitzpatrick, K. K., Darcy, A., & Vierhile, M. (2017). Delivering Cognitive Behavior Therapy to Young Adults "
    "with Symptoms of Depression and Anxiety Using a Fully Automated Conversational Agent (Woebot): A Randomized "
    "Controlled Trial. JMIR Mental Health, 4(2), e19.",
    "Lin, T.-Y., Goyal, P., Girshick, R., He, K., & Doll\u00e1r, P. (2017). Focal Loss for Dense Object Detection. "
    "Proceedings of ICCV 2017.",
    "Kittler, J., Hatef, M., Duin, R. P. W., & Matas, J. (1998). On Combining Classifiers. IEEE Transactions on "
    "Pattern Analysis and Machine Intelligence, 20(3), 226\u2013239.",
    "Pedregosa, F., Varoquaux, G., Gramfort, A., et al. (2011). Scikit-learn: Machine Learning in Python. Journal of "
    "Machine Learning Research, 12, 2825\u20132830.",
    "Wolf, T., Debut, L., Sanh, V., et al. (2020). Transformers: State-of-the-Art Natural Language Processing. "
    "Proceedings of EMNLP 2020 (System Demonstrations).",
    "Paszke, A., Gross, S., Massa, F., et al. (2019). PyTorch: An Imperative Style, High-Performance Deep Learning "
    "Library. NeurIPS 2019.",
    "Mukherjee, P. (2023). Mental Health Text Classification Dataset. Kaggle. https://www.kaggle.com/datasets/"
    "priyangshumukherjee/mental-health-text-classification-dataset",
    "Sarkar, S. (2024). Sentiment Analysis for Mental Health. Kaggle. https://www.kaggle.com/datasets/"
    "suchintikasarkar/sentiment-analysis-for-mental-health",
]
for i, ref in enumerate(refs, 1):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Inches(0.4)
    p.paragraph_format.first_line_indent = Inches(-0.4)
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(f"[{i}]\t{ref}")
    set_font(r, 11)

os.makedirs(os.path.dirname(OUT_DOCX), exist_ok=True)
doc.save(OUT_DOCX)
print("saved", OUT_DOCX)
