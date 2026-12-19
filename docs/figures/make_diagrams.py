"""Draws the report / presentation diagrams (UML and pipelines) into docs/figures/."""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyArrowPatch, FancyBboxPatch, Rectangle

OUT = os.path.dirname(os.path.abspath(__file__))
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 12})

INK = "#1f2937"
BLUE = "#dbeafe"
BLUE_E = "#2563eb"
TEAL = "#ccfbf1"
TEAL_E = "#0f766e"
AMBER = "#fef3c7"
AMBER_E = "#b45309"
VIOLET = "#ede9fe"
VIOLET_E = "#6d28d9"
GREY = "#f3f4f6"


def canvas(w, h):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, text, fc=BLUE, ec=BLUE_E, fs=11, bold=False, r=0.08):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=1.3))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=INK,
            fontweight="bold" if bold else "normal", wrap=True)


def arrow(ax, x1, y1, x2, y2, text=None, style="-|>", ls="-", color=INK, fs=9.5, off=(0, 0.12)):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=13, color=color, lw=1.2,
                                 linestyle=ls, shrinkA=0, shrinkB=0))
    if text:
        ax.text((x1 + x2) / 2 + off[0], (y1 + y2) / 2 + off[1], text, ha="center", va="bottom", fontsize=fs,
                color=color, style="italic")


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def actor(ax, x, y, name):
    ax.add_patch(plt.Circle((x, y + 0.62), 0.16, fc="white", ec=INK, lw=1.4))
    ax.plot([x, x], [y + 0.46, y + 0.02], color=INK, lw=1.4)
    ax.plot([x - 0.28, x + 0.28], [y + 0.32, y + 0.32], color=INK, lw=1.4)
    ax.plot([x, x - 0.22], [y + 0.02, y - 0.32], color=INK, lw=1.4)
    ax.plot([x, x + 0.22], [y + 0.02, y - 0.32], color=INK, lw=1.4)
    ax.text(x, y - 0.55, name, ha="center", va="top", fontsize=12, fontweight="bold")


def usecase(ax, x, y, text, w=2.9, h=0.62, fc="white"):
    ax.add_patch(Ellipse((x, y), w, h, fc=fc, ec=INK, lw=1.2, zorder=2))
    ax.text(x, y, text, ha="center", va="center", fontsize=10.5, zorder=3)
    return (x, y, w, h)


def use_case_diagram():
    fig, ax = canvas(13, 10.4)
    ax.add_patch(Rectangle((2.3, 0.3), 8.4, 9.8, fc="#fbfdff", ec=INK, lw=1.4, zorder=-1))
    ax.text(6.5, 9.8, "Mentalysis: AI-assisted Mental Health Monitoring System", ha="center", fontsize=13,
            fontweight="bold")

    patient = [
        (4.6, 9.0, "Register / enter display name"),
        (4.6, 8.15, "Browse and search journal"),
        (4.6, 7.3, "View wellbeing insights\n(charts)"),
        (4.6, 6.45, "Do guided breathing exercise"),
        (4.6, 5.6, "Receive crisis-line guidance"),
        (4.6, 4.75, "View AI insight and\nrecommendations"),
        (4.6, 3.9, "Submit daily check-in\n(mood, sleep, energy, text)"),
    ]
    clin = [
        (8.4, 9.0, "Monitor overview and\nrisk trend"),
        (8.4, 8.15, "Review patient feed\n(search, filter by risk)"),
        (8.4, 7.3, "Switch active model and\nview benchmarks"),
        (8.4, 6.45, "Run batch CSV screening"),
        (8.4, 5.6, "View word-level explanation"),
        (8.4, 4.75, "Download PDF screening report"),
        (8.4, 3.9, "Assess a statement"),
    ]
    shared = [(6.5, 2.65, "Classify text and compute\nrisk score (hybrid model)", VIOLET),
              (6.5, 1.6, "Log submission", GREY),
              (6.5, 0.8, "Retrain / evaluate models", GREY)]

    pts = {}
    for x, y, t in patient + clin:
        pts[t] = usecase(ax, x, y, t)
    for x, y, t, fc in shared:
        pts[t] = usecase(ax, x, y, t, w=3.3, fc=fc)

    actor(ax, 0.9, 6.4, "Patient")
    actor(ax, 12.1, 6.4, "Clinician")
    actor(ax, 12.1, 1.2, "Data Scientist /\nAdmin")
    actor(ax, 0.9, 1.6, "AI Model\n(system actor)")

    for x, y, t in patient:
        ax.plot([1.25, x - 1.45], [6.75, y], color="#6b7280", lw=0.9, zorder=0)
    for x, y, t in clin:
        ax.plot([11.75, x + 1.45], [6.75, y], color="#6b7280", lw=0.9, zorder=0)
    ax.plot([11.75, 8.15], [1.4, 0.8], color="#6b7280", lw=0.9, zorder=0)
    ax.plot([1.25, 4.85], [1.9, 2.65], color="#6b7280", lw=0.9, zorder=0)

    def dashed(x1, y1, x2, y2, label, lx, ly):
        arrow(ax, x1, y1, x2, y2, None, ls="--", color="#4b5563")
        ax.text(lx, ly, label, fontsize=9, style="italic", color="#4b5563")

    dashed(4.6, 3.59, 5.55, 2.97, "«include»", 4.2, 3.18)
    dashed(8.4, 3.59, 7.45, 2.97, "«include»", 8.05, 3.18)
    dashed(6.5, 2.34, 6.5, 1.91, "«include»", 6.6, 2.05)
    dashed(4.6, 5.29, 4.6, 5.06, "«extend»", 4.75, 5.11)
    save(fig, "use_case_diagram.png")


def architecture():
    fig, ax = canvas(13, 7.2)
    ax.add_patch(FancyBboxPatch((0.2, 4.15), 12.6, 2.85, boxstyle="round,pad=0,rounding_size=0.12", fc="#f8fafc",
                                ec="#94a3b8", lw=1, ls="--"))
    ax.text(0.4, 6.7, "Offline: training and evaluation (done once on a laptop CPU)", fontsize=12, fontweight="bold",
            color="#334155")
    box(ax, 0.5, 4.5, 2.2, 1.7, "Original dataset\n12,000 posts\n(4 balanced classes)", GREY, "#64748b", 10.5)
    box(ax, 3.1, 5.35, 2.3, 1.15, "Kaggle corpus\n~53,000 posts", GREY, "#64748b", 10.5)
    box(ax, 3.1, 4.4, 2.3, 0.8, "Clean, dedupe,\nmap labels", BLUE, BLUE_E, 10.5)
    box(ax, 5.8, 4.5, 2.2, 1.7, "Leakage-free split\n15% of original\nheld out (test)", BLUE, BLUE_E, 10.5)
    box(ax, 8.4, 5.4, 2.0, 0.95, "RoBERTa-base\n(fine-tuned)", VIOLET, VIOLET_E, 10.5)
    box(ax, 8.4, 4.4, 2.0, 0.85, "TF-IDF LR\n(46,805 posts)", TEAL, TEAL_E, 10.5)
    box(ax, 10.75, 4.5, 1.9, 1.7, "Tune blend weight\non validation\nw = 0.35", AMBER, AMBER_E, 10.5)
    arrow(ax, 2.7, 5.35, 3.1, 4.8)
    arrow(ax, 4.25, 5.35, 4.25, 5.2)
    arrow(ax, 5.4, 4.8, 5.8, 5.2)
    arrow(ax, 8.0, 5.6, 8.4, 5.85)
    arrow(ax, 8.0, 5.0, 8.4, 4.85)
    arrow(ax, 10.4, 5.85, 10.75, 5.6)
    arrow(ax, 10.4, 4.85, 10.75, 5.0)

    ax.add_patch(FancyBboxPatch((0.2, 0.2), 12.6, 3.6, boxstyle="round,pad=0,rounding_size=0.12", fc="#fefefe",
                                ec="#94a3b8", lw=1, ls="--"))
    ax.text(0.4, 3.5, "Online: every check-in, live", fontsize=12, fontweight="bold", color="#334155")
    box(ax, 0.5, 1.6, 2.2, 1.5, "Patient app\n(React + Vite)\nlocalhost:5173", BLUE, BLUE_E, 10.5)
    box(ax, 3.3, 1.6, 2.4, 1.5, "FastAPI service\n/predict  /explain\n/logs  /predict/csv", GREY, "#475569", 10.5)
    box(ax, 6.3, 1.6, 2.7, 1.5, "Hybrid predictor\n0.35 x RoBERTa\n+ 0.65 x TF-IDF", VIOLET, VIOLET_E, 10.5)
    box(ax, 9.6, 2.25, 3.0, 0.95, "Risk score, sentiment,\nemotions, advice", AMBER, AMBER_E, 10.5)
    box(ax, 9.6, 0.45, 3.0, 1.2, "Clinician console\n(HTML, served at /clinician)", TEAL, TEAL_E, 10.5)
    box(ax, 3.3, 0.45, 2.4, 0.8, "patient_logs.json", GREY, "#475569", 10.5)
    arrow(ax, 2.7, 2.5, 3.3, 2.5, "text, mood", fs=9)
    arrow(ax, 3.3, 2.0, 2.7, 2.0, "insight", fs=9, off=(0, -0.32))
    arrow(ax, 5.7, 2.35, 6.3, 2.35)
    arrow(ax, 9.0, 2.6, 9.6, 2.7)
    arrow(ax, 4.5, 1.6, 4.5, 1.25, None)
    arrow(ax, 5.7, 0.85, 9.6, 0.95, "GET /logs (every 15 s)", fs=9)
    arrow(ax, 11.7, 4.5, 11.7, 3.25 + 0.0, None, ls="--", color="#b45309")
    ax.text(11.8, 3.85, "saved models", fontsize=9, style="italic", color="#b45309")
    save(fig, "system_architecture.png")


def data_pipeline():
    fig, ax = canvas(13, 2.6)
    steps = [("Raw text", GREY, "#64748b"), ("Lower-case", BLUE, BLUE_E), ("Strip URLs\nand emojis", BLUE, BLUE_E),
             ("Keep letters, digits,\n. , ! ? '", BLUE, BLUE_E), ("Collapse\nwhitespace", BLUE, BLUE_E),
             ("Drop empty and\nduplicate rows", TEAL, TEAL_E), ("Clean text", VIOLET, VIOLET_E)]
    w, gap = 1.55, 0.3
    for i, (t, fc, ec) in enumerate(steps):
        x = 0.2 + i * (w + gap)
        box(ax, x, 0.7, w, 1.2, t, fc, ec, 10.5)
        if i:
            arrow(ax, x - gap, 1.3, x, 1.3)
    save(fig, "preprocessing_pipeline.png")


def activity():
    fig, ax = canvas(8.5, 12.5)
    cx = 4.25

    def node(y, t, fc=BLUE, ec=BLUE_E, w=4.2, h=0.75):
        box(ax, cx - w / 2, y, w, h, t, fc, ec, 10.5, r=0.3)
        return y

    ax.add_patch(plt.Circle((cx, 12.1), 0.18, color=INK))
    ys = [11.0, 9.9, 8.8, 7.7]
    texts = ["Open patient app and enter name", "Choose mood, sleep hours and energy",
             "Write free-text journal entry", "Press 'Analyze & save'"]
    arrow(ax, cx, 11.92, cx, 11.75)
    for i, (y, t) in enumerate(zip(ys, texts)):
        node(y, t)
        if i:
            arrow(ax, cx, ys[i - 1], cx, y + 0.75)
    # decision: API reachable
    dy = 6.55
    ax.add_patch(plt.Polygon([[cx, dy + 0.5], [cx + 1.3, dy], [cx, dy - 0.5], [cx - 1.3, dy]], fc=AMBER, ec=AMBER_E))
    ax.text(cx, dy, "API online?", ha="center", va="center", fontsize=10.5)
    arrow(ax, cx, 7.7, cx, dy + 0.5)
    box(ax, 6.0, dy - 0.35, 2.3, 0.7, "Show error,\nkeep draft", GREY, "#64748b", 10, r=0.3)
    arrow(ax, cx + 1.3, dy, 6.0, dy, "no", fs=9.5)
    node(5.0, "Hybrid model classifies text;\nrisk score, emotions computed", VIOLET, VIOLET_E, h=0.85)
    arrow(ax, cx, dy - 0.5, cx, 5.85, "yes", fs=9.5, off=(0.3, -0.1))
    node(3.95, "Log entry for clinician (background task)", GREY, "#64748b")
    arrow(ax, cx, 5.0, cx, 4.7)
    dy2 = 2.95
    ax.add_patch(plt.Polygon([[cx, dy2 + 0.5], [cx + 1.5, dy2], [cx, dy2 - 0.5], [cx - 1.5, dy2]], fc=AMBER, ec=AMBER_E))
    ax.text(cx, dy2, "Crisis predicted?", ha="center", va="center", fontsize=10.5)
    arrow(ax, cx, 3.95, cx, dy2 + 0.5)
    box(ax, 6.05, dy2 - 0.4, 2.3, 0.8, "Show crisis-line\ncard (988 / local)", "#fee2e2", "#b91c1c", 10, r=0.3)
    arrow(ax, cx + 1.5, dy2, 6.05, dy2, "yes", fs=9.5)
    node(1.25, "Show insight, probabilities and\nsuggestions; save to journal", TEAL, TEAL_E, h=0.85)
    arrow(ax, cx, dy2 - 0.5, cx, 2.1, "no", fs=9.5, off=(0.3, -0.1))
    arrow(ax, 7.2, dy2 - 0.4, cx + 1.2, 2.1)
    ax.add_patch(plt.Circle((cx, 0.45), 0.2, fc="white", ec=INK, lw=1.5))
    ax.add_patch(plt.Circle((cx, 0.45), 0.12, color=INK))
    arrow(ax, cx, 1.25, cx, 0.66)
    save(fig, "activity_diagram.png")


def sequence():
    fig, ax = canvas(13, 8.2)
    lanes = [("Patient", 1.0), ("Patient app\n(React)", 3.3), ("FastAPI", 5.8), ("Hybrid\npredictor", 8.2),
             ("Log store", 10.2), ("Clinician\nconsole", 12.1)]
    for name, x in lanes:
        box(ax, x - 0.8, 7.2, 1.6, 0.75, name, BLUE if "app" in name or "console" in name else GREY,
            BLUE_E if "app" in name or "console" in name else "#64748b", 10.5)
        ax.plot([x, x], [0.3, 7.2], ls="--", color="#9ca3af", lw=1)
    X = dict((n.split("\n")[0], x) for n, x in lanes)
    msgs = [
        ("Patient", "Patient app", 6.7, "mood, sleep, energy, text"),
        ("Patient app", "FastAPI", 6.1, "POST /predict {text, patient}"),
        ("FastAPI", "Hybrid", 5.5, "predict(text)"),
        ("Hybrid", "Hybrid", 4.95, "clean_text, RoBERTa + TF-IDF, blend"),
        ("Hybrid", "FastAPI", 4.2, "class, probabilities, risk"),
        ("FastAPI", "Patient app", 3.6, "JSON insight"),
        ("FastAPI", "Log store", 3.0, "save_patient_log (background)"),
        ("Patient app", "Patient", 2.4, "insight card + suggestions"),
        ("Clinician", "FastAPI", 1.7, "GET /logs (poll every 15 s)"),
        ("FastAPI", "Clinician", 1.0, "check-ins with risk scores"),
    ]
    for a, b, y, t in msgs:
        xa, xb = X[a], X[b]
        dashed = t.startswith(("class", "JSON", "insight", "check-ins"))
        if a == b:
            ax.plot([xa, xa + 0.6, xa + 0.6, xa + 0.05], [y + 0.2, y + 0.2, y - 0.2, y - 0.2], color=INK, lw=1.1)
            ax.text(xa + 0.7, y, t, va="center", fontsize=9.5, style="italic")
        else:
            arrow(ax, xa, y, xb, y, t, ls="--" if dashed else "-", fs=9.5, off=(0, 0.04))
    for x, y0, y1 in [(5.8, 1.0, 6.1), (8.2, 4.2, 5.5)]:
        ax.add_patch(Rectangle((x - 0.08, y0), 0.16, y1 - y0, fc="white", ec=INK, lw=1))
    save(fig, "sequence_diagram.png")


def class_diagram():
    fig, ax = canvas(13, 8.6)

    def cls(x, y, w, name, attrs, methods, fc=BLUE, ec=BLUE_E):
        lh = 0.27
        h = 0.45 + lh * (len(attrs) + len(methods)) + 0.25
        ax.add_patch(Rectangle((x, y - h), w, h, fc="white", ec=ec, lw=1.3))
        ax.add_patch(Rectangle((x, y - 0.45), w, 0.45, fc=fc, ec=ec, lw=1.3))
        ax.text(x + w / 2, y - 0.225, name, ha="center", va="center", fontweight="bold", fontsize=11)
        yy = y - 0.45 - 0.2
        for a in attrs:
            ax.text(x + 0.1, yy, a, fontsize=9.5, va="center")
            yy -= lh
        ax.plot([x, x + w], [yy + 0.12, yy + 0.12], color=ec, lw=1)
        yy -= 0.08
        for m in methods:
            ax.text(x + 0.1, yy, m, fontsize=9.5, va="center")
            yy -= lh
        return (x, y - h, w, h)

    api = cls(0.3, 8.3, 3.6, "FastAPI app (src/api.py)",
              ["- predictor: MentalHealthPredictor", "- explainer: TextExplainer", "- _LOG_PATH: str"],
              ["+ POST /predict", "+ POST /predict/batch", "+ POST /predict/csv", "+ POST /explain",
               "+ GET /logs, /benchmarks", "+ POST /model/switch", "+ POST /report/pdf", "+ GET /clinician"],
              GREY, "#475569")
    pred = cls(4.7, 8.3, 4.1, "MentalHealthPredictor",
               ["- model_type: str", "- backend: str", "- model, tokenizer", "- tfidf_model: TfidfEnsemble",
                "- hybrid_weight: float", "- _cache: LRUCache"],
               ["+ load_model()", "+ warmup()", "+ predict(text): dict", "+ predict_batch(texts): list",
                "- _infer_probabilities_batch()", "- _core_probabilities()", "+ get_risk_details()",
                "+ detect_emotions()", "+ analyze_sentiment()"], VIOLET, VIOLET_E)
    tf = cls(9.6, 8.3, 3.1, "TfidfEnsemble",
             ["- word: TfidfVectorizer", "- char: TfidfVectorizer", "- clf: LogisticRegression"],
             ["+ fit(texts, y)", "+ predict_proba(texts)"], TEAL, TEAL_E)
    exp = cls(0.3, 3.6, 3.6, "TextExplainer", ["- predictor", "- batch_size: int"],
              ["+ explain_text(text): list"], AMBER, AMBER_E)
    ds = cls(9.6, 5.3, 3.1, "MentalHealthDataset", ["- texts, labels", "- tokenizer, max_len"],
             ["+ __getitem__(i)", "+ __len__()"], GREY, "#64748b")
    fl = cls(9.6, 2.9, 3.1, "FocalLoss", ["- gamma: float = 2.0"], ["+ forward(logits, y)"], GREY, "#64748b")
    pre = cls(4.7, 2.6, 4.1, "preprocessing (module)", [], ["+ clean_text(text): str", "+ preprocess_dataframe(df)",
                                                             "+ split_dataset(df)"], GREY, "#64748b")

    def link(p, q, label, head="-|>", ls="-"):
        arrow(ax, p[0], p[1], q[0], q[1], label, style=head, ls=ls, fs=9)

    link((3.9, 7.0), (4.7, 7.0), "uses 1")
    link((2.1, 4.1), (2.1, 3.6), "", head="-|>")
    ax.text(2.2, 3.8, "created by", fontsize=9, style="italic")
    link((3.9, 3.0), (4.7, 5.0), "explains with")
    link((8.8, 6.9), (9.6, 6.9), "hybrid 0..1")
    link((6.75, 3.45), (6.75, 2.6), "")
    ax.text(6.85, 3.0, "uses", fontsize=9, style="italic")
    link((11.15, 3.52), (11.15, 2.9), "", ls="--")
    ax.text(11.25, 3.15, "trained with", fontsize=9, style="italic")
    save(fig, "class_diagram.png")


def gantt():
    import datetime as dt
    tasks = [
        ("Literature review and dataset study", "2026-07-01", "2026-07-20"),
        ("Pre-processing and EDA", "2026-07-10", "2026-07-28"),
        ("Baseline and transformer training", "2026-07-20", "2026-08-15"),
        ("Explainability and risk scoring", "2026-08-05", "2026-08-25"),
        ("FastAPI service and Streamlit tool", "2026-08-15", "2026-09-10"),
        ("Patient app (React)", "2026-09-01", "2026-10-15"),
        ("Clinician console", "2026-10-01", "2026-11-10"),
        ("Second dataset and hybrid model", "2026-11-10", "2026-12-10"),
        ("Testing, report and presentation", "2026-11-25", "2026-12-20"),
    ]
    fig, ax = plt.subplots(figsize=(11, 4.6))
    base = dt.date(2026, 7, 1)
    pal = ["#2563eb", "#2563eb", "#6d28d9", "#6d28d9", "#0f766e", "#0f766e", "#0f766e", "#b45309", "#475569"]
    for i, (t, s, e) in enumerate(tasks):
        s, e = dt.date.fromisoformat(s), dt.date.fromisoformat(e)
        ax.barh(i, (e - s).days, left=(s - base).days, color=pal[i], height=0.55)
    ax.set_yticks(range(len(tasks)), [t[0] for t in tasks])
    ax.invert_yaxis()
    months = [dt.date(2026, m, 1) for m in range(7, 13)] + [dt.date(2027, 1, 1)]
    ax.set_xticks([(m - base).days for m in months], [m.strftime("%b %Y") for m in months])
    ax.grid(axis="x", color="#e5e7eb")
    ax.set_axisbelow(True)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "project_timeline.png"), dpi=220, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    use_case_diagram()
    architecture()
    data_pipeline()
    activity()
    sequence()
    class_diagram()
    gantt()
    print("done")
