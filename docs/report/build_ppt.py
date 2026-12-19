"""
Builds the end-semester presentation from the department template (Endsem_PPT_major_G4.pptx):
keeps its master (border, UPES logo), title slide, content slide and Thank You slide, and replaces
the content slides with Mentalysis slides in the same Times New Roman styling.

Run from the repo root:  python docs/report/build_ppt.py
"""
import csv
import json
import os
import sys

from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
TEMPLATE = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/Desktop/Endsem_PPT_major_G4.pptx")
OUT = os.path.join(ROOT, "docs", "report", "Mentalysis_Endsem_Presentation.pptx")
FIG = os.path.join(ROOT, "docs", "figures")
SCR = os.path.join(FIG, "screens")
OUTP = os.path.join(ROOT, "outputs")

BENCH = list(csv.DictReader(open(os.path.join(OUTP, "model_comparison.csv"), encoding="utf-8")))
PCR = json.load(open(os.path.join(OUTP, "per_class_report.json"), encoding="utf-8"))
FONT = "Times New Roman"
BLUE = RGBColor(0x46, 0xB0, 0xFA)


def pct(x):
    return f"{float(x) * 100:.1f}%"


prs = Presentation(TEMPLATE)
LAYOUT = next(l for l in prs.slide_layouts if l.name == "Title and Content")

# ---- keep slides 1, 2 and the last one; drop the template's content slides -----------------
sld_ids = prs.slides._sldIdLst
ids = list(sld_ids)
title_slide, content_slide, thanks_slide = prs.slides[0], prs.slides[1], prs.slides[len(ids) - 1]
for sid in ids[2:-1]:
    prs.part.drop_rel(sid.get(qn("r:id")))
    sld_ids.remove(sid)
# move the kept last slide out of the way of the part names new slides will take
from pptx.opc.packuri import PackURI
thanks_slide.part.partname = PackURI("/ppt/slides/slide999.xml")


# ---- helpers --------------------------------------------------------------------------------
def style_run(r, size=18, bold=False, italic=False, color=None):
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    if color is not None:
        r.font.color.rgb = color


def add_runs(p, text, size, bold=False, italic=False, color=None):
    for i, part in enumerate(text.split("**")):
        if part:
            style_run(p.add_run(), size, bold or i % 2 == 1, italic, color)
            p.runs[-1].text = part


def set_bullet(p, level):
    pPr = p._p.get_or_add_pPr()
    mar = [285750, 685800, 1028700][level]
    pPr.set("marL", str(mar))
    pPr.set("indent", str(-285750 if level == 0 else -228600))
    for tag in ("a:buNone", "a:buChar", "a:buAutoNum", "a:buFont"):
        for e in pPr.findall(qn(tag)):
            pPr.remove(e)
    bf = etree.SubElement(pPr, qn("a:buFont"))
    bf.set("typeface", "Arial")
    bc = etree.SubElement(pPr, qn("a:buChar"))
    bc.set("char", "\u2022" if level == 0 else "\u2013")


def set_number(p, start=1):
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", "342900")
    pPr.set("indent", "-342900")
    bf = etree.SubElement(pPr, qn("a:buFont"))
    bf.set("typeface", "+mj-lt")
    an = etree.SubElement(pPr, qn("a:buAutoNum"))
    an.set("type", "arabicPeriod")
    if start != 1:
        an.set("startAt", str(start))


def textbox(slide, x, y, w, h, items, size=18, space=6, anchor=MSO_ANCHOR.TOP, numbered=False):
    """items: list of str (bullet level 0), ("2", text) for level 1, ("p", text) for plain, ("h", text) header."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    first = True
    for it in items:
        kind, text = ("1", it) if isinstance(it, str) else it
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.space_after = Pt(space)
        if kind == "h":
            add_runs(p, text, size, bold=True)
        elif kind == "p":
            add_runs(p, text, size)
        elif kind == "i":
            add_runs(p, text, size - 2, italic=True)
        elif numbered and kind == "1":
            set_number(p)
            add_runs(p, text, size)
        else:
            set_bullet(p, 0 if kind == "1" else 1)
            add_runs(p, text, size if kind == "1" else size - 2)
    return tb


def new_slide(title):
    s = prs.slides.add_slide(LAYOUT)
    tb = s.shapes.add_textbox(Inches(0.36), Inches(0.33), Inches(10.72), Inches(0.66))
    tb.text_frame.word_wrap = True
    p = tb.text_frame.paragraphs[0]
    style_run(p.add_run(), 32, bold=True)
    p.runs[0].text = title
    return s


def picture(slide, path, x, y, w, h, align="center"):
    iw, ih = Image.open(path).size
    scale = min(w / iw, h / ih)
    pw, ph = iw * scale, ih * scale
    px = x + (w - pw) / 2 if align == "center" else x
    py = y + (h - ph) / 2
    pic = slide.shapes.add_picture(path, Inches(px), Inches(py), Inches(pw), Inches(ph))
    return pic, (px, py, pw, ph)


def caption(slide, text, x, y, w, size=12):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(0.4))
    tb.text_frame.word_wrap = True
    p = tb.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    add_runs(p, text, size, italic=True)


def table(slide, x, y, w, rows, widths, size=12, row_h=0.36, bold_last=False):
    shape = slide.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w),
                                   Inches(row_h * len(rows)))
    tbl = shape.table
    tblPr = tbl._tbl.tblPr
    sid = tblPr.find(qn("a:tableStyleId"))
    if sid is None:
        sid = etree.SubElement(tblPr, qn("a:tableStyleId"))
    sid.text = "{5940675A-B579-460E-94D1-54222C63F5DA}"  # No Style, Table Grid
    tot = sum(widths)
    for i, cw in enumerate(widths):
        tbl.columns[i].width = Inches(w * cw / tot)
    for ri, row in enumerate(rows):
        tbl.rows[ri].height = Inches(row_h)
        for ci, val in enumerate(row):
            cell = tbl.cell(ri, ci)
            cell.margin_left = cell.margin_right = Inches(0.06)
            cell.margin_top = cell.margin_bottom = Inches(0.03)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor(0xD9, 0xD9, 0xD9) if ri == 0 else RGBColor(0xFF, 0xFF, 0xFF)
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if ci == 0 else PP_ALIGN.CENTER
            add_runs(p, str(val), size, bold=(ri == 0 or (bold_last and ri == len(rows) - 1)),
                     color=RGBColor(0, 0, 0))
    return shape


def set_text_keep_format(shape, lines):
    """Replace a template text box's paragraphs, keeping the first paragraph's formatting."""
    tf = shape.text_frame
    paras = tf.paragraphs
    for i, line in enumerate(lines):
        if i < len(paras):
            p = paras[i]
        else:
            new = etree.fromstring(etree.tostring(paras[-1]._p))
            tf._txBody.append(new)
            p = tf.paragraphs[-1]
        runs = p.runs
        if runs:
            runs[0].text = line
            for r in runs[1:]:
                r._r.getparent().remove(r._r)
        else:
            p.add_run().text = line
    for p in list(tf.paragraphs)[len(lines):]:
        p._p.getparent().remove(p._p)


# ---- slide 1: title ----------------------------------------------------------------------------
for sh in title_slide.shapes:
    if not sh.has_text_frame:
        continue
    t = sh.text_frame.text
    if t.startswith("Cost-Aware") or "Router" in t:
        set_text_keep_format(sh, ["Mentalysis: An AI-Assisted Mental Health Monitoring System "
                                  "using Hybrid Text Classification"])
    elif t.startswith("Presented by"):
        p0 = sh.text_frame.paragraphs[0]
        # template: first paragraph "Presented by:" + names joined with line breaks; rebuild as paragraphs
        names = ["Huwaid Siddiqui", "Jahanvi Sengar", "Prastuti Mundra", "Aagman Sharma"]
        for p in list(sh.text_frame.paragraphs)[1:]:
            p._p.getparent().remove(p._p)
        for br in p0._p.findall(qn("a:br")):
            p0._p.remove(br)
        for r in p0.runs[1:]:
            r._r.getparent().remove(r._r)
        p0.runs[0].text = "Presented by:"
        for n in names:
            p = sh.text_frame.add_paragraph()
            add_runs(p, n, 18, color=RGBColor(0, 0, 0))
    elif t.startswith("Guided by"):
        set_text_keep_format(sh, ["Guided by:", "Ms. Shahina Anwarul"])

# ---- slide 2: contents ------------------------------------------------------------------------
SECTIONS = ["Introduction", "Problem Statement", "Objectives", "Literature Review", "Methodology",
            "System Architecture", "Use Case Diagram", "Dataset", "Models and Hybrid Fusion",
            "Risk Scoring and Explainability", "Results", "Output Curves", "Live Demo", "Challenges Faced",
            "Future Work", "Conclusion", "References"]
boxes = [sh for sh in content_slide.shapes if sh.has_text_frame and sh.text_frame.text != "Content"]
boxes.sort(key=lambda s: s.left)
set_text_keep_format(boxes[0], SECTIONS[:12])
set_text_keep_format(boxes[1], SECTIONS[12:])
# the right-hand list continues the numbering at 13
for p in boxes[1].text_frame.paragraphs:
    an = p._p.find(qn("a:pPr") + "/" + qn("a:buAutoNum"))
    if an is not None:
        an.set("startAt", "13")

# ---- content slides ---------------------------------------------------------------------------
H = BENCH[3]
R = BENCH[0]

s = new_slide("1. Introduction")
textbox(s, 0.58, 1.26, 12.14, 5.6, [
    "Close to one in eight people worldwide live with a mental disorder (WHO, 2022); anxiety and depression are "
    "the most common, and most people go weeks between appointments.",
    "People write about how they feel every day: journals, chats, forum posts. That text carries measurable "
    "signals of their mental state.",
    "Clinicians cannot read all of it, and questionnaires such as **PHQ-9** are filled in only occasionally.",
    "**Mentalysis** reads a patient's short daily check-in, classifies it as **Normal, Anxiety, Depression or "
    "Suicidal**, and shows the result to the patient and to their clinician.",
    ("p", "What we built:"),
    ("2", "A patient app for daily check-ins, journaling, insights and guided breathing"),
    ("2", "A clinician console with risk alerts, word-level explanations, batch screening and PDF reports"),
    ("2", f"A hybrid RoBERTa + TF-IDF model trained on two public datasets: **{pct(H['Accuracy'])} accuracy** "
          f"on held-out posts"),
], size=18)

s = new_slide("2. Problem Statement")
textbox(s, 0.58, 1.4, 12.14, 5.4, [
    ("p", "Clinicians need early warning of deterioration between visits, but they cannot read every message a "
          "patient writes, and screening questionnaires are filled in only now and then. Keyword tools that count "
          "words like \"sad\" miss context and negation. Deep learning classifiers do better, but they are usually "
          "reported as one accuracy number on data close to their training set, give the clinician no reason for "
          "a decision, and stop at the notebook stage."),
    ("p", ""),
    ("p", "There is a need for a screening system that sorts free text into clinically meaningful categories, "
          "reports accuracy on posts it has never seen, explains every decision at the word level, and reaches "
          "both the patient and the clinician through a working interface, all on an ordinary laptop."),
], size=18, space=10)

s = new_slide("3. Objectives")
textbox(s, 0.58, 1.3, 12.14, 5.6, [
    ("p", "The main goals of this project are:"),
    "To screen patients' free-text check-ins for signs of anxiety, depression and suicidal thinking.",
    "To extend the 12,000-post training set with a second public corpus that a laptop CPU can train on.",
    "To compare TF-IDF, DistilBERT and RoBERTa, and blend the best transformer with a multi-dataset TF-IDF model.",
    "To test every model on the same held-out split, removed from all training data.",
    "To turn probabilities into a 0-100 risk score with suggestions, and crisis-line details for the highest risk.",
    "To explain each prediction by how much each word moves the model.",
    "To deliver it as a FastAPI service, a React patient app and a clinician console, with automated tests.",
], size=18)

s = new_slide("4. Literature Review")
table(s, 0.61, 1.2, 12.11, [
    ["Study and Year", "Data", "Approach", "Explains decisions", "Usable interface"],
    ["Tausczik & Pennebaker (2010) LIWC", "Any text", "Psychological word lexicon", "Yes (word counts)", "No"],
    ["De Choudhury et al. (2013)", "Twitter users", "SVM on behaviour and language", "Partly", "No"],
    ["Coppersmith et al. (2014)", "Twitter users", "Character n-gram language models", "No", "No"],
    ["Yates et al. (2017) RSDD", "Reddit", "CNN over posts", "No", "No"],
    ["Liu et al. (2019) RoBERTa", "General text", "Robustly pre-trained transformer", "No", "No"],
    ["Ribeiro et al. (2016) LIME", "Any model", "Local surrogate explanations", "Yes", "No"],
    ["Fitzpatrick et al. (2017) Woebot", "Chats with students", "Scripted CBT chatbot", "N/A", "Patient only"],
    ["Ji et al. (2022) MentalBERT", "Reddit", "Domain-adapted BERT / RoBERTa", "No", "No"],
    ["This work (2026)", "Two datasets, 46,805 posts", "RoBERTa + TF-IDF hybrid", "Yes (word-level)",
     "Patient and clinician"],
], [2.8, 2.1, 2.8, 1.8, 1.9], size=13, row_h=0.52, bold_last=True)

s = new_slide("5. Methodology")
textbox(s, 0.58, 1.26, 12.14, 5.7, [
    "**Data:** 12,000 balanced posts (4 classes) plus 53,043 posts from a second Kaggle corpus; Stress mapped to "
    "Anxiety, Bipolar and Personality disorder dropped.",
    "**Cleaning:** lower-case, strip URLs and emojis, keep letters and basic punctuation, drop empties and "
    "duplicates. The same function runs at serving time.",
    "**Leakage control:** 70 / 15 / 15 split of the original data; 2,867 second-corpus posts matching validation "
    "or test text removed.",
    "**Transformer:** RoBERTa-base fine-tuned with focal loss (gamma 2), AdamW 2e-5, early stopping.",
    "**TF-IDF model:** word 1-2-grams + character 3-5-grams, logistic regression, trained on 46,805 posts.",
    "**Hybrid:** p = 0.35 x RoBERTa + 0.65 x TF-IDF, weight picked on the validation split.",
    "**Risk and explanation:** class bands give a 0-100 risk score; leave-one-out word attribution.",
    "**Deployment:** FastAPI service, React patient app, HTML clinician console, one-click start script.",
], size=17, numbered=True)

s = new_slide("6. System Architecture")
pic, _ = picture(s, os.path.join(FIG, "system_architecture.png"), 0.6, 1.15, 12.1, 6.0)

s = new_slide("7. Use Case Diagram")
pic, (px, py, pw, ph) = picture(s, os.path.join(FIG, "use_case_diagram.png"), 0.45, 1.05, 7.9, 6.25)
textbox(s, 8.45, 1.3, 4.45, 5.6, [
    ("h", "Actors"),
    "**Patient:** check-in, insight, journal, insights, breathing",
    "**Clinician:** overview, feed, assess, explain, PDF, batch CSV, switch model",
    "**AI model:** classifies text and computes risk",
    "**Data scientist:** retrains and evaluates models",
    ("h", "Relationships"),
    "Check-in and Assess both **include** \"Classify text and compute risk\"",
    "Crisis-line guidance **extends** View AI insight when the class is Suicidal",
], size=15, space=5)

s = new_slide("8. Dataset")
textbox(s, 0.5, 1.2, 5.3, 5.8, [
    ("h", "Datasets used"),
    "Mental Health Text Classification (Kaggle): 12,000 posts, 3,000 per class",
    "Sentiment Analysis for Mental Health (Kaggle): 53,043 posts, 7 labels",
    ("h", "Audit findings"),
    "90 empty or duplicate posts dropped from the original data",
    "9,278 second-corpus posts also appear in the original set",
    "2,867 of them matched our validation or test posts and were removed",
    ("h", "Merged training set"),
    "46,805 posts (8,337 original); test set: 1,787 original posts, never trained on",
], size=15, space=4)
table(s, 6.1, 1.35, 6.7, [
    ["Second-corpus label", "Posts", "Used as"],
    ["Normal", "16,351", "Normal"],
    ["Depression", "15,404", "Depression"],
    ["Suicidal", "10,653", "Suicidal"],
    ["Anxiety", "3,888", "Anxiety"],
    ["Stress", "2,669", "Anxiety"],
    ["Bipolar", "2,877", "Dropped"],
    ["Personality disorder", "1,201", "Dropped"],
    ["Merged train (Normal / Dep / Anx / Sui)", "46,805", "15,465 / 14,659 / 6,305 / 10,376"],
], [2.6, 1.0, 2.6], size=13, row_h=0.46, bold_last=True)

s = new_slide("9. Models and Hybrid Fusion")
table(s, 0.6, 1.25, 6.4, [
    ["Component", "Setting"],
    ["RoBERTa-base", "125 M parameters, fine-tuned on a laptop CPU"],
    ["Loss / optimiser", "Focal loss (gamma 2), AdamW lr 2e-5"],
    ["Batch / length", "8 / 256 tokens, early stopping (patience 4)"],
    ["Word TF-IDF", "1-2-grams, 250k features, sub-linear tf"],
    ["Char TF-IDF", "3-5-grams in word boundaries, 300k features"],
    ["Classifier", "Logistic regression, C = 6, balanced weights"],
    ["TF-IDF training time", "About 150 s on a laptop CPU"],
], [2.2, 4.2], size=13, row_h=0.5)
textbox(s, 7.3, 1.25, 5.5, 5.7, [
    ("h", "Why two models?"),
    "RoBERTa reads context but overfitted on CPU: by epoch 8 training accuracy was 99.9% while validation "
    "loss rose from 0.61 to 0.92.",
    "TF-IDF can use all 46,805 posts and catches informal spelling (\"cant sleep\", \"sooo tired\").",
    ("h", "Fusion rule"),
    ("p", "p = w x p_RoBERTa + (1 - w) x p_TF-IDF"),
    "w searched from 0 to 1 in steps of 0.05 on validation macro F1",
    "Best w = **0.35** (validation macro F1 0.824)",
], size=16, space=5)

s = new_slide("10. Risk Scoring and Explainability")
table(s, 0.6, 1.25, 6.3, [
    ["Class", "Risk score", "Level"],
    ["Normal", "25 x confidence", "Low (green)"],
    ["Anxiety", "25 + 25 x confidence", "Moderate (yellow)"],
    ["Depression", "50 + 25 x confidence", "High (orange)"],
    ["Suicidal", "75 + 25 x confidence", "Critical (red) + crisis line"],
], [1.5, 2.3, 2.5], size=13, row_h=0.48)
textbox(s, 0.6, 3.85, 6.3, 3.2, [
    "Risk score orders the clinician's feed; it is not a calibrated probability",
    "**Explanation:** remove one word at a time and measure the drop in the predicted class probability",
    "All copies are scored in one batch, so it works with every model the API can load",
], size=15, space=5)
pic, (px, py, pw, ph) = picture(s, os.path.join(SCR, "clinician_assess.png"), 7.15, 1.25, 5.6, 5.2)
caption(s, "Word-level explanation in the clinician console", 7.15, py + ph + 0.05, 5.6)

s = new_slide("11. Results")
caption_txt = "Held-out test set: 1,787 posts from the original dataset, never used for training or tuning"
tb = textbox(s, 0.6, 1.1, 12.1, 0.4, [("p", caption_txt)], size=15)
table(s, 0.6, 1.6, 12.1, [["Model", "Accuracy", "Precision", "Recall", "Macro F1", "ROC-AUC"]] +
      [[r["Model"], pct(r["Accuracy"]), pct(r["Precision"]), pct(r["Recall"]), pct(r["F1-Score"]),
        f"{float(r['ROC-AUC']):.3f}"] for r in BENCH], [4.0, 1.5, 1.5, 1.5, 1.5, 1.5], size=15, row_h=0.5,
      bold_last=True)
textbox(s, 0.6, 4.4, 12.1, 2.6, [
    f"Adding the second dataset lifts TF-IDF from {pct(BENCH[1]['F1-Score'])} to {pct(BENCH[2]['F1-Score'])} "
    f"macro F1; blending in RoBERTa adds another "
    f"{float(H['F1-Score']) * 100 - float(BENCH[2]['F1-Score']) * 100:.1f} points.",
    f"RoBERTa alone is the weakest model ({pct(R['Accuracy'])}): CPU training limited the data it saw.",
    f"The hybrid raises **Suicidal recall from 70.2% to 74.9%** over TF-IDF alone, the error we care most about.",
    "An earlier 86% claim for RoBERTa could not be reproduced; these figures are regenerated from the code.",
], size=17, space=6)

s = new_slide("12. Output Curves")
pic, (px, py, pw, ph) = picture(s, os.path.join(OUTP, "f1_comparison.png"), 0.4, 1.2, 6.6, 5.3)
caption(s, "Macro F1 of each model on the held-out test set", 0.4, py + ph + 0.05, 6.6)
pic, (px2, py2, pw2, ph2) = picture(s, os.path.join(OUTP, "hybrid_test_cm.png"), 7.2, 1.15, 5.7, 5.4)
caption(s, "Hybrid confusion matrix (rows: true class)", 7.2, py2 + ph2 + 0.05, 5.7)

s = new_slide("Output Curves")
pic, (px, py, pw, ph) = picture(s, os.path.join(OUTP, "hybrid_roc.png"), 0.4, 1.15, 6.4, 5.5)
caption(s, f"One-vs-rest ROC curves, macro AUC {float(H['ROC-AUC']):.3f}", 0.4, py + ph + 0.05, 6.4)
rows = [["Class", "RoBERTa F1", "TF-IDF F1", "Hybrid F1"]]
for c in ["Normal", "Anxiety", "Suicidal", "Depression"]:
    rows.append([c] + [f"{PCR[m][c]['f1-score'] * 100:.1f}%" for m in ["roberta", "tfidf", "hybrid"]])
table(s, 7.1, 1.4, 5.7, rows, [1.6, 1.4, 1.4, 1.4], size=14, row_h=0.46)
textbox(s, 7.1, 4.0, 5.7, 3.0, [
    "Normal and Anxiety are easy; Depression is the hardest class",
    "**180 of 391 errors** are Depression and Suicidal mixed up: the source forums overlap",
    "Only 19 of 450 Suicidal posts (4.2%) were called Normal",
], size=15, space=6)

s = new_slide("13. Live Demo")
for i, (f, cap) in enumerate([("patient_result.png", "Patient app: check-in insight (anxiety, 99%)"),
                              ("patient_crisis.png", "Crisis check-in: helpline card shown first")]):
    x = 0.45 + i * 6.3
    pic, (px, py, pw, ph) = picture(s, os.path.join(SCR, f), x, 1.2, 6.15, 4.6)
    caption(s, cap, x, py + ph + 0.05, 6.15)
textbox(s, 0.6, 6.2, 12.1, 0.9, [
    "React + Vite app on port 5173; journal kept in the browser; results in about a second on a laptop CPU",
], size=15)

s = new_slide("Live Demo")
for i, (f, cap) in enumerate([("clinician_overview.png", "Clinician overview: alerts, risk trend, distribution"),
                              ("clinician_batch.png", "Batch screening of an uploaded CSV")]):
    x = 0.45 + i * 6.3
    pic, (px, py, pw, ph) = picture(s, os.path.join(SCR, f), x, 1.2, 6.15, 4.6)
    caption(s, cap, x, py + ph + 0.05, 6.15)
textbox(s, 0.6, 6.2, 12.1, 0.9, [
    "Console served by FastAPI at /clinician; polls patient check-ins every 15 s; PDF report per assessment",
], size=15)

s = new_slide("14. Challenges Faced")
textbox(s, 0.58, 1.26, 12.14, 5.7, [
    ("h", "1. No GPU: RoBERTa overfitted on a laptop CPU (67.0% on clean test data)"),
    ("2", "Added a fast TF-IDF model trained on 4x more data and blended the two (79.1%)"),
    ("h", "2. Leakage: 9,278 posts shared between the two datasets"),
    ("2", "Split the original data first, then removed 2,867 matching posts from the second corpus"),
    ("h", "3. Label mismatch: the second corpus has 7 labels, we have 4"),
    ("2", "Mapped Stress to Anxiety, dropped Bipolar and Personality disorder"),
    ("h", "4. Earlier 86% accuracy claim could not be reproduced"),
    ("2", "Rebuilt the evaluation from scratch; every number now comes from a script"),
    ("h", "5. Depression vs Suicidal confusion"),
    ("2", "Clinician view shows all four probabilities, so a high Suicidal score is visible either way"),
], size=17, space=4)

s = new_slide("15. Future Work")
table(s, 0.6, 1.3, 12.1, [
    ["Mid-Term (3-6 months)", "Long-Term (6+ months)"],
    ["Fine-tune RoBERTa or MentalRoBERTa on all merged data on a GPU",
     "Clinical validation against PHQ-9 / GAD-7 scores"],
    ["Measure accuracy on short, check-in style texts", "Hindi and code-mixed text (XLM-RoBERTa)"],
    ["Calibrate risk scores, add per-class thresholds", "Alerts based on a patient's trend, not single posts"],
    ["Login, encrypted database and audit log", "Federated training so text never leaves the clinic"],
], [6.05, 6.05], size=15, row_h=0.62)
textbox(s, 0.6, 4.7, 12.1, 2.2, [
    ("h", "Research Progress"),
    ("p", "Write up the multi-dataset hybrid results and the leakage audit as a short paper, and run a small "
          "pilot with consenting users to collect real check-in text."),
], size=16)

s = new_slide("16. Conclusion")
textbox(s, 0.58, 1.26, 12.14, 5.7, [
    "Built **Mentalysis**, an end-to-end mental health screening system that runs on one laptop",
    ("p", "Successfully combined:"),
    ("2", "A patient app for daily check-ins, journal, insights and breathing"),
    ("2", "A REST API with a RoBERTa + TF-IDF hybrid classifier"),
    ("2", "A clinician console with alerts, explanations, batch screening and PDF reports"),
    ("p", "Achieved, on 1,787 held-out posts:"),
    ("2", f"**{pct(H['Accuracy'])} accuracy**, {pct(H['F1-Score'])} macro F1, ROC-AUC "
          f"{float(H['ROC-AUC']):.3f} (RoBERTa alone: {pct(R['Accuracy'])})"),
    ("p", "Learned that:"),
    ("2", "Under our hardware limits, more data helped more than a bigger model"),
    ("2", "It is a screening aid, not a diagnosis; clinical use needs validation and proper security"),
], size=18, space=5)

s = new_slide("17. References")
refs = [
    "[1] World Health Organization (2022). World Mental Health Report: Transforming Mental Health for All.",
    "[2] Tausczik, Y. R., & Pennebaker, J. W. (2010). The Psychological Meaning of Words: LIWC. J. Lang. Soc. Psych.",
    "[3] De Choudhury, M., Gamon, M., Counts, S., & Horvitz, E. (2013). Predicting Depression via Social Media. ICWSM.",
    "[4] Coppersmith, G., Dredze, M., & Harman, C. (2014). Quantifying Mental Health Signals in Twitter. CLPsych, ACL.",
    "[5] Yates, A., Cohan, A., & Goharian, N. (2017). Depression and Self-Harm Risk Assessment in Online Forums. EMNLP.",
    "[6] Devlin, J., et al. (2019). BERT: Pre-training of Deep Bidirectional Transformers. NAACL-HLT.",
    "[7] Liu, Y., et al. (2019). RoBERTa: A Robustly Optimized BERT Pretraining Approach. arXiv:1907.11692.",
    "[8] Sanh, V., et al. (2019). DistilBERT, a Distilled Version of BERT. arXiv:1910.01108.",
    "[9] Ji, S., et al. (2022). MentalBERT: Publicly Available Pretrained Language Models for Mental Healthcare. LREC.",
    "[10] Ribeiro, M. T., Singh, S., & Guestrin, C. (2016). \"Why Should I Trust You?\" Explaining Classifiers. KDD.",
    "[11] Lundberg, S. M., & Lee, S.-I. (2017). A Unified Approach to Interpreting Model Predictions. NeurIPS.",
    "[12] Fitzpatrick, K. K., Darcy, A., & Vierhile, M. (2017). Woebot: A Randomized Controlled Trial. JMIR Ment. Health.",
    "[13] Lin, T.-Y., et al. (2017). Focal Loss for Dense Object Detection. ICCV.",
    "[14] Kittler, J., Hatef, M., Duin, R. P. W., & Matas, J. (1998). On Combining Classifiers. IEEE TPAMI.",
    "[15] Wang, S., & Manning, C. D. (2012). Baselines and Bigrams: Simple, Good Sentiment Classification. ACL.",
    "[16] Mukherjee, P. (2023). Mental Health Text Classification Dataset. Kaggle.",
    "[17] Sarkar, S. (2024). Sentiment Analysis for Mental Health. Kaggle.",
]
textbox(s, 0.5, 1.15, 12.3, 6.0, [("p", r) for r in refs], size=12, space=2)

# ---- move Thank You slide to the end ---------------------------------------------------------
lst = prs.slides._sldIdLst
thanks_id = [sid for sid in lst if prs.part.related_part(sid.get(qn("r:id"))) is thanks_slide.part][0]
lst.remove(thanks_id)
lst.append(thanks_id)

prs.part.rename_slide_parts([sid.get(qn("r:id")) for sid in lst])
prs.save(OUT)
print("saved", OUT, "slides:", len(prs.slides))
