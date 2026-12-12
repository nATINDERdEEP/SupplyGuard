"""Build the two-page submission PDF. Optional authoring dependency: reportlab."""
import argparse
from pathlib import Path
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

HERE = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument("--name",default="")
args = parser.parse_args()
c = Canvas(str(HERE/"SupplyGuard-Track-A.pdf"),pagesize=letter)
c.setTitle("SupplyGuard AI | Track A technical write-up")
c.setAuthor(args.name or "Candidate name field on page one")
ink, teal = HexColor("#152936"), HexColor("#08685F")
body = ParagraphStyle("Body",fontName="Helvetica",fontSize=11.2,leading=15.5,textColor=ink,
                      alignment=TA_LEFT,spaceAfter=0)


def top(page, title):
    c.setFillColor(teal)
    c.rect(0,780,612,12,fill=1,stroke=0)
    c.setFont("Helvetica-Bold",11)
    c.drawString(48,746,"TRACK A   /   AGENTIC AI")
    c.setFillColor(ink)
    c.setFont("Helvetica-Bold",24)
    c.drawString(48,706,title)
    c.setFont("Helvetica",11)
    c.drawString(48,31,"SupplyGuard AI   /   Technical assessment")
    c.drawRightString(564,31,f"{page} / 2")


def section(y,title,text):
    c.setFillColor(teal)
    c.setFont("Helvetica-Bold",14)
    c.drawString(48,y,title)
    return para(y-11,text)-24


def para(y,text):
    block = Paragraph(text,body)
    _,height = block.wrap(516,650)
    block.drawOn(c,48,y-height)
    return y-height


top(1,"SupplyGuard AI")
c.setFont("Helvetica",11.2)
c.drawString(48,678,"Candidate")
if args.name:
    c.drawString(112,678,args.name)
else:
    c.acroForm.textfield(name="candidate_name",tooltip="Enter your candidate name before submitting",
                         x=110,y=672,width=260,height=20,fontSize=12,borderStyle="underlined",
                         fillColor=HexColor("#F1F6F5"),textColor=ink,borderWidth=1)
y = section(640,"1. Problem and domain",
    "A procurement manager must resolve a delayed inbound order, quantify the shortage and choose an affordable response. "
    "A report may omit a product or match multiple open orders. Track A lets the investigator request evidence and lets "
    "the human retain authority over a simulated action. Synthetic SQLite data supplies known purchase orders, "
    "inventory, forecasts and qualified quotes at the decision point.")
y = section(y,"2. Approach and algorithm decisions",
    "Three role-specific policies share local Qwen 3.5 9B. Risk Intelligence selects SQL lookup or clarification. "
    "Impact Analysis calculates a counterfactual or asks for a verified arrival. Mitigation Planning selects an eligible "
    "option or requests more evidence. Typed handoffs identify the order and carry verified results. LangGraph provides "
    "conditional edges, durable interrupts and restart. A custom controller would require implementing and testing replay. "
    "One generalist is cheaper to maintain and serves as a controlled baseline.")
y = para(y+8,"An interpretable day-by-day simulator receives shipments before demand and records lost demand. The delayed "
    "and original schedules share demand and horizon. Their difference attributes shortage to the disruption. Simple "
    "inventory coverage misses intermediate receipts. An unfitted classifier or a language model alone cannot establish "
    "which verified order is delayed or calculate a reliable cost.")-17
y = para(y,"The planner enumerates waiting, expediting and whole lots from a qualified alternate, subject to arrival, "
    "pack size and capacity. Each option costs its incremental spend plus its residual shortage penalty. Enumeration "
    "takes O(KH) simulation work for K schedules over H days. Greedy unit-price selection misses fixed freight and "
    "residual demand. A mixed-integer formulation becomes valuable for coupled budgets or multiple warehouses.")-17
y = para(y,"The human reviews the full option table. A validated override can select another feasible action. A unique "
    "run ID protects the simulated ledger against duplicate execution. No external procurement system is connected.")
assert y>55,y
c.showPage()
top(2,"Evidence and limitations")
y=section(665,"3. Results and error analysis",
    "In the development case, S004's 2,000 bearings move from day 5 to day 12. From 1,200 initial units at 150 per day, "
    "450 units go unmet on days 9-11. Waiting costs INR 225,000. A qualified 500-unit lot arrives on day 8 and costs "
    "INR 34,500 including freight. Expediting costs INR 45,000. The alternate produces INR 190,500 modeled net benefit "
    "over waiting, with zero residual shortage. These are synthetic scenario economics.")
y = para(y+8,"Four reserved report/decision cases were evaluated with the same data, tools, staged controller and scripted "
    "operator. A pass checks the correct outcome, simulation ledger and approval count, plus numerical impact when present. "
    "Ten total cases per mode include four earlier validation cases and two development demonstrations.")-20
for index,row in enumerate([
    ("Held-out results","Correct","Median time","Calls","Tokens"),
    ("Rules","3/4","0.01 s","0","0"),
    ("Single generalist","3/4","1.91 s","8","5,519"),
    ("Three roles","3/4","2.04 s","9","5,820")]):
    c.setFont("Helvetica-Bold" if index == 0 else "Helvetica",11.2)
    c.setFillColor(teal if index == 0 else ink)
    c.drawString(48,y,row[0])
    for x,value in zip((254,365,439,538),row[1:]):
        c.drawRightString(x,y,value)
    y-=18
y=para(y-4,"The rules parser missed the quantity expressed in pieces. Both model policies handled that report, but unnecessarily "
    "asked for IDs on a terse S004 report that already contained them. A validation trace caught an invented product before "
    "SQL ran. Equal aggregate success and a tiny synthetic set provide no evidence of superior three-agent accuracy.")-22
y=section(y,"4. Production and limitations",
    "This prototype assumes full-order shipments, a single warehouse and fixed deterministic forecasts. The comparison "
    "holds out report scenarios, not unseen suppliers. Expand evaluation with unseen catalogs, ambiguous aliases, partial "
    "receipts and real operator decisions. Measure multiple seeds and latency percentiles before choosing a model.") 
y=para(y+8,"For deployment, authenticate reviewers, encrypt traces, enforce a retention policy and bind each approval to a "
    "versioned inventory snapshot. Use a transactionally guarded ledger and a work queue for concurrent runs. Roll out "
    "versioned prompts and graph schemas against frozen traces while in-flight runs finish on compatible workers.")
assert y>55,y
c.save()
