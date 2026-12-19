"""Captures dashboard screenshots for the report (servers must be running on 8000 and 5173)."""
import os

from playwright.sync_api import sync_playwright

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "screens")
os.makedirs(OUT, exist_ok=True)
VIEW = {"width": 1440, "height": 900}


def shot(page, name, full=False):
    page.wait_for_timeout(1400)
    page.screenshot(path=os.path.join(OUT, name), full_page=full)


with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport=VIEW, device_scale_factor=1.5)
    page = ctx.new_page()

    # Patient app
    page.goto("http://localhost:5173")
    page.evaluate("localStorage.clear()")
    page.reload()
    shot(page, "patient_welcome.png")
    page.fill("input[placeholder='What should we call you?']", "Sarah")
    page.click("button[type=submit]")
    shot(page, "patient_home.png")
    page.click("text=Daily Check-in")
    page.click("text=Low")
    page.fill("textarea", "Exams are next week and I can't stop worrying. My heart races at night and I barely sleep.")
    shot(page, "patient_checkin.png")
    page.click("text=Analyze & save")
    page.wait_for_selector("text=Try this next", timeout=30000)
    shot(page, "patient_result.png")
    page.click("aside >> text=Journal")
    shot(page, "patient_journal.png")
    page.click("aside >> text=Insights")
    shot(page, "patient_insights.png")
    page.click("aside >> text=Breathe")
    page.click("text=Start")
    page.wait_for_timeout(2500)
    shot(page, "patient_breathe.png")

    # Crisis example (shows safety card)
    page.click("aside >> text=Daily Check-in")
    page.fill("textarea", "I don't see a way out anymore. Everyone would be better off without me.")
    page.click("text=Analyze & save")
    page.wait_for_selector("text=Try this next", timeout=30000)
    shot(page, "patient_crisis.png")

    # Clinician console
    page.goto("http://localhost:8000/clinician")
    shot(page, "clinician_overview.png")
    page.click("button.nav[data-tab=assess]")
    page.click("text=Low mood")
    page.click("#analyzeBtn")
    page.wait_for_selector("#explainCard:not([hidden])", timeout=60000)
    shot(page, "clinician_assess.png")
    page.click("button.nav[data-tab=feed]")
    shot(page, "clinician_feed.png")
    page.click("button.nav[data-tab=batch]")
    csv = os.path.join(OUT, "sample_batch.csv")
    with open(csv, "w", encoding="utf-8") as f:
        f.write("text\n")
        for t in ["Had a relaxing weekend with my family, feeling good.",
                  "I keep panicking before every meeting and my hands shake.",
                  "Nothing interests me anymore and I sleep all day.",
                  "I have been thinking about ending my life lately.",
                  "Work was busy but manageable, going to the gym later.",
                  "Constant worry about money is keeping me awake at night."]:
            f.write(f'"{t}"\n')
    page.set_input_files("#csvFile", csv)
    page.click("#csvBtn")
    page.wait_for_selector("#batchOut table", timeout=60000)
    shot(page, "clinician_batch.png")
    page.click("button.nav[data-tab=models]")
    shot(page, "clinician_models.png")
    b.close()
print("saved to", OUT)
