"""Run with ReportLab installed. Uses only checked-in screenshots and metrics."""
import json
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "output/pdf/FinSight-AI.pdf"
REPORT.parent.mkdir(exist_ok=True, parents=True)
metrics = json.loads((ROOT / "backend/ml/evaluation/metrics.json").read_text())
w, h = A4
c = Canvas(str(REPORT), pagesize=A4)
c.setTitle("FinSight AI | Intelligent Personal Finance Analytics and Predictive Intelligence")
c.setAuthor("FinSight AI project")
ink, blue, teal, gray, pale = "#132245", "#354EDB", "#007969", "#485B74", "#EFF3FF"


def box(x, y, width, height, color=pale):
    c.setFillColor(HexColor(color))
    c.roundRect(x, h-y-height, width, height, 7, fill=1, stroke=0)


def text(x, y, value, size=11, color=ink, bold=False, center=False):
    c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
    c.setFillColor(HexColor(color))
    (c.drawCentredString if center else c.drawString)(x, h-y, value)


def para(y, value, x=46, width=503, size=11):
    style = ParagraphStyle("body", fontName="Helvetica", fontSize=size,
                           leading=size*1.46, textColor=HexColor(gray))
    p = Paragraph(escape(value), style)
    _, height = p.wrap(width, 720)
    p.drawOn(c, x, h-y-height)
    return y + height


def page(section, title):
    text(46, 45, "FinSight AI", 13, blue, True)
    text(395, 45, "B.TECH   /   PROJECT REPORT", 9, gray, True)
    box(46, 59, 503, 1, "#DCE3F0")
    text(46, 94, section.upper(), 10, teal, True)
    text(46, 129, title, 24, ink, True)
    box(46, 788, 503, 1, "#DCE3F0")
    text(46, 810, "PERSONAL FINANCE ANALYTICS     /     DECEMBER 2026", 8, gray, True)
    text(523, 810, f"{c.getPageNumber():02}", 10, blue, True)


def heading(y, title):
    text(46, y, title, 15, ink, True)


def table(y, rows, widths):
    for i, row in enumerate(rows):
        box(46, y, sum(widths), 29, ink if i == 0 else ("#F2F5FB" if i % 2 else "#E9EFFA"))
        x = 46
        for col, size in zip(row, widths):
            text(x+8, y+18, str(col), 10, "#ffffff" if not i else ink, i == 0)
            x += size
        y += 31
    return y


def shot(name, y, width=503, x=46):
    img = ImageReader(str(ROOT / f"docs/screenshots/{name}.png"))
    iw, ih = img.getSize()
    height = width * ih / iw
    c.drawImage(img, x, h-y-height, width=width, height=height)
    return y + height


def line(x1, y1, x2, y2):
    c.setStrokeColor(HexColor("#859AC4"))
    c.setLineWidth(1.3)
    c.line(x1, h-y1, x2, h-y2)


def arrow(x1, y1, x2, y2):
    line(x1, y1, x2, y2)
    for side in (-1, 1):
        if x1 == x2:
            line(x2, y2, x2+side*4, y2-6)
        else:
            line(x2, y2, x2-6, y2+side*4)


def node(x, y, width, name, body):
    box(x, y, width, 58)
    text(x+width/2, y+23, name, 11, blue, True, True)
    text(x+width/2, y+41, body, 9, gray, False, True)


box(0, -7, w, 286, ink)
text(46, 56, "B.TECH    /    FINAL-YEAR PROJECT                                        DECEMBER 2026", 11, "#AFBFFF", True)
text(44, 137, "FinSight AI", 54, "#ffffff", True)
text(46, 185, "Intelligent Personal Finance Analytics", 23, "#ffffff", True)
text(46, 215, "and Predictive Intelligence System", 23, "#ffffff", True)
text(46, 328, "PROJECT REPORT", 11, teal, True)
para(351, "How can a personal ledger explain monthly spending and show where machine learning is useful? FinSight AI combines a user-controlled transaction history with a classifier, an unusual spending detector and an expense forecast.", size=13)
for i, (n, title) in enumerate([
    ("02", "Abstract, problem and objectives"),
    ("03", "System architecture and data flow"),
    ("04", "Use cases and database relationships"),
    ("05", "Datasets and experimental design"),
    ("06", "Algorithms and measured results"),
    ("07", "Dashboard walkthrough"),
    ("08", "Expense review and budget limits"),
    ("09", "Forecasting and verification"),
    ("10", "Limitations, conclusion and references"),
]):
    text(46, 485+i*30, n, 11, blue, True)
    text(85, 485+i*30, title, 12, ink)
text(46, 801, "React     /     Django REST Framework     /     PostgreSQL     /     scikit-learn", 10, gray)
c.showPage()

page("01   /   Introduction", "From transactions to monthly decisions")
heading(169, "Abstract")
para(184, "FinSight AI is an INR ledger that combines authenticated transaction entry, CSV import, category budgets and monthly reporting. Three scikit-learn models suggest categories, identify unusual amounts and estimate future spending. Users can override categories and inspect supporting statistics. A held-out evaluation correctly classified 30 of 43 public expense records. The small sample and uneven category distribution limit generalization.")
heading(311, "Problem statement")
para(327, "People who record purchases across multiple payment methods need a consistent view of spending. A high transaction amount alone does not explain whether an expense is unusual for its category. A forecast also needs enough completed periods to support a meaningful comparison.")
heading(424, "Existing workflow and proposed system")
para(440, "A spreadsheet can total a ledger and compare planned spending with actual spending. In a manual workflow, users maintain formulas, assign categories and decide what counts as an exception. FinSight centralizes these steps in one account. It preserves the ability to review individual records and correct machine suggestions.")
heading(550, "Objectives and acceptance criteria")
table(569, [("Objective", "Observable result"),
    ("Private records", "A different account cannot view or edit the owner's entries."),
    ("Consistent entry", "Manual and imported transactions use shared validation."),
    ("Explainable alerts", "A flagged expense includes a median and reference source."),
    ("Forecast discipline", "Gaps or fewer than 24 months produce a warning."),
    ("Reproducibility", "Fixed seeds, source digests and held-out reports are available.")], [141, 362])
c.showPage()

page("02   /   System design", "Architecture and data flow")
heading(168, "Deployment architecture")
node(46, 188, 136, "Browser", "React and Recharts")
node(226, 188, 142, "Nginx", "Static files and API")
node(412, 188, 137, "Django REST", "Gunicorn worker")
arrow(182, 217, 226, 217)
arrow(368, 217, 412, 217)
node(226, 285, 142, "PostgreSQL", "Account records")
node(412, 285, 137, "ML service", "Joblib and sklearn")
arrow(480, 246, 480, 285)
line(437, 246, 437, 262)
line(437, 262, 297, 262)
arrow(297, 262, 297, 285)
para(365, "The browser requests JSON using a short-lived access token. Django authenticates the caller, validates the request and filters queries by the account. The ORM stores exact decimal amounts. The model service loads locally trained artifacts and records successful predictions.")
heading(474, "Data flow diagram")
for i, (src, process, dest) in enumerate([
    ("User or CSV", "Validate each entry", "Ledger"),
    ("Ledger", "Group by month", "Dashboard"),
    ("Description", "Classify expense", "Suggested category"),
    ("Past expenses", "Fit personal model", "Alert or estimate"),
]):
    y = 495+i*53
    for x, width, value in [(46,130,src),(207,178,process),(416,133,dest)]:
        box(x, y, width, 37, "#E8F6F3" if x == 207 else pale)
        text(x+width/2, y+23, value, 10, ink, True, True)
    arrow(176, y+19, 207, y+19)
    arrow(385, y+19, 416, y+19)
para(720, "The diagrams show the primary request and data paths. Predictions are stored separately from user edits so that the original model output remains available.", size=10)
c.showPage()

page("03   /   Data design", "Use cases and entity relationships")
heading(166, "Use case diagram")
for i, role in enumerate(["Visitor", "Account holder", "Developer"]):
    y = 190+i*62
    text(46, y+21, role, 11, ink, True)
    arrow(142, y+17, 177, y+17)
    box(178, y, 371, 38)
    text(194, y+23, ["Register or sign in", "Manage ledger and budgets, check expenses, view forecasts", "Prepare data, train models, verify reports"][i], 11, blue, True)
heading(399, "Entity relationship diagram")
for i, name in enumerate(["Transactions", "Budgets", "Prediction history", "Monthly analytics"]):
    y = 430+i*56
    box(212, y, 171, 36)
    text(297, y+22, name, 11, blue, True, True)
    line(155, y+18, 212, y+18)
    text(162, y+13, "1 : many", 8, gray)
line(155, 448, 155, 616)
line(135, 529, 155, 529)
box(46, 508, 89, 41, "#E8F6F3")
text(90, 533, "Users", 11, teal, True, True)
box(452, 456, 97, 41, "#E8F6F3")
text(500, 481, "Categories", 11, teal, True, True)
for y in [448, 504]:
    line(383, y, 436, y)
    text(391, y-5, "many : 1", 8, gray)
line(436,448,436,504)
line(436,476,452,476)
para(659, "Every financial row has an owner. A transaction references one category. A budget may omit the category for an overall limit. A prediction can reference a transaction through a nullable foreign key. Deleting that transaction retains the prediction snapshot. Monthly analytics is an optional cache table. The dashboard currently reads live aggregates.")
c.showPage()

page("04   /   Methodology", "Data provenance and split design")
table(162,[("Source", "Volume", "Role"),
    ("Kaggle personal log", "230 INR expenses", "Classification and anomaly checks"),
    ("Generated ledger", "5,568 expenses", "Nine categories across 96 months"),
    ("US PCE series", "574 months", "Separate macroeconomic benchmark")],[150,122,231])
heading(323, "Preparing the ledger")
para(339, "The public log spans November 2021 to March 2022. The pipeline removes income and one USD expense. Mapping source categories to the project taxonomy introduces ambiguity, especially for household items. Notes are lowercased and reduced to English letter sequences. Rows without usable descriptions are excluded from text training.")
heading(457, "Preventing leakage")
para(475, "A grouped split keeps identical cleaned descriptions together across both sources. The model fits word and character TF-IDF features on 4,549 training rows. The 1,245 test rows contain 43 public descriptions and 1,202 synthetic examples. The same merchants and words can still recur. This experiment does not measure performance on wholly new users.")
heading(591, "Time and baseline controls")
para(608, "Anomaly detection uses earlier records for reference medians. Forecasting orders months chronologically, fits on the first 80% of eligible observations and uses only past values for each one-step estimate. The comparison baseline repeats the previous month. Fixed seed 42 and source checksums support replication.")
box(46,710,503,53)
text(60,732,"The public INR history is too short for monthly forecasting.",11,blue,True)
text(60,750,"US national expenditure is never substituted for personal INR data.",10,ink)
c.showPage()

page("05   /   Evaluation", "What the models learned")
heading(165,"Random Forest classification")
rows=[("Test set","Accuracy","Precision","Recall","F1")]
for key, title in [("public_inr","Public INR"),("synthetic","Synthetic")]:
    item=metrics["classification"][key]
    macro=item["report"]["macro avg"]
    rows.append([title]+[f"{x:.2%}" for x in (item["accuracy"],macro["precision"],macro["recall"],macro["f1-score"])])
table(181,rows,[117,100,100,93,93])
para(289,"Precision, recall and F1 use macro averages. Food alone accounts for 25 of the 43 public test rows. A classifier always choosing Food would get 58.14% correct. The trained classifier reached 69.77%, but its low macro F1 shows uneven class performance. The many repeated synthetic templates make that evaluation easier.")
heading(397,"Isolation Forest anomaly detection")
para(414,"The features are log amount and the log ratio to a historical median. Two of 46 public test expenses were flagged. There are no verified anomaly labels for those records. In the synthetic experiment 24 of 25 injected spikes were identified among 37 alerts, giving 64.86% precision and 96% recall. Unusual spending alone does not establish fraud.")
heading(529,"Random Forest monthly regression")
table(548,[("Synthetic INR, 19 test months","MAE","RMSE"),
    ("Previous-month baseline","7,274.05","8,405.23"),
    ("Random Forest change model","6,280.53","8,116.69")],[263,120,120])
para(659,"Mean absolute error fell by about 13.7%. RMSE gives larger misses more weight. The model uses a time index, month, three lagged totals and their average. The live workflow also estimates the incomplete current month. Its two-step accuracy remains unverified.")
c.showPage()
page("06   /   Interface", "A month in the demonstration ledger")
shot("dashboard",151)
para(660,"Figure 1. Real application screen with fictional entries. Recorded income of INR 85,858 minus expenses of INR 34,030 leaves monthly net savings of INR 51,828. The ledger balance also includes earlier months. Rent leads spending, while the transport budget is exceeded by INR 215.")
c.showPage()

page("07   /   Interface", "Reviewing suggestions and limits")
shot("insights",148,401,97)
para(423,"Figure 2. A description produces a classification suggestion. A separate check compares a saved expense with earlier spending. The lower panels show historical evaluation.",size=10)
shot("budgets",469,401,97)
para(744,"Figure 3. Overall and category limits are independent. The transport overrun remains visible even while total spending is within the monthly limit.",size=10)
c.showPage()

page("08   /   Verification", "Forecasting and release tests")
shot("prediction",151,460,67)
para(464,"Figure 4. The fictional account has enough months for a personal estimate. The benchmark chart uses synthetic test data. A personal comparison appears only when a saved target month has ended and contains recorded transactions.",size=10)
table(540,[("Check","Observed result"),
    ("Django and PostgreSQL","28 tests passed locally and inside Docker."),
    ("Data and models","Five pipeline tests passed. Clean downloads verified."),
    ("Browser","Chrome tested desktop and mobile routes on a test DB."),
    ("Packaging","Nginx served a deep link and proxied the health request."),
    ("Dependency checks","pip check passed. npm reported no production findings.")],[160,343])
para(742,"The test suite covers ownership, validation, refresh, imports, corrections, insufficient history, month boundaries and budget thresholds. These tests cannot guarantee production security.",size=10)
c.showPage()

page("09   /   Discussion", "Limitations and next steps")
heading(163,"Operational limits")
para(182,"The application stores a personal ledger, not a verified bank balance. A missing month may reflect incomplete entry. Personal forecasts require at least 24 consecutive completed months and use at most 60. Isolation Forest uses a labelled public reference until 30 earlier expenses exist. It then uses up to 1,000 earlier records for the signed-in account.")
para(278,"The client loads paginated records before rendering the workspace. User models are fitted synchronously. A larger deployment should measure response time and memory, move expensive work off the request path and review the retention of prediction inputs.")
heading(379,"Conclusion and future work")
para(399,"FinSight connects spending records to auditable calculations and measurable model outputs. The strongest evidence is the reproducible integration of authenticated records, model inference and reporting. A larger, consented multilingual dataset would support user-level testing, calibration and better evaluation of rare categories. Forecast validation should reproduce the live two-step horizon before reliability claims are made.")
heading(541,"References and reproducibility")
refs=[
    ("tharunprabu. My expenses data. Kaggle, CC0.","https://www.kaggle.com/datasets/tharunprabu/my-expenses-data"),
    ("US Bureau of Economic Analysis. Personal consumption expenditures via FRED.","https://fred.stlouisfed.org/series/PCE"),
    ("Rdatasets. ggplot2 economics snapshot, accessed via GitHub.","https://github.com/vincentarelbundock/Rdatasets/blob/master/csv/ggplot2/economics.csv"),
    ("scikit-learn. Ensemble methods and feature extraction.","https://scikit-learn.org/stable/user_guide.html"),
    ("Django REST Framework. API development and authentication.","https://www.django-rest-framework.org/"),
    ("Recharts. React chart components.","https://recharts.org/")]
for i,(title,url) in enumerate(refs):
    y=571+i*25
    text(46,y,str(i+1).zfill(2),10,teal,True)
    text(75,y,title,10.3,blue)
    c.linkURL(url,(74,h-y-3,547,h-y+12),relative=0)
para(730,"The README describes installation. The repository includes exact API payloads, model scripts, held-out predictions, test commands and deployment notes. Click a reference to open it.",size=10)
c.showPage()
c.save()
