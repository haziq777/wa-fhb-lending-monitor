"""Export the dashboard as a single static HTML page (docs/index.html) for GitHub Pages."""
import html
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

from findings import write_finding

ROOT = Path(__file__).resolve().parent.parent
WA, AU, GRID = "#0B6E4F", "#8A8F98", "#E6E8EB"
LABELS = {"owner_occupier": "Owner-occupier", "investor": "Investor"}

GLOSSARY = [
    ("New loan commitments", "Loans a lender has approved and committed to provide during the quarter. This is the measure the ABS publishes. "
     "It counts approvals, not money already paid out, so it is an early signal of housing activity."),
    ("First home buyer (FHB)", "Someone buying their first home. They have no existing property to sell, so they react quickly to changes in prices, "
     "interest rates and how much a bank will lend."),
    ("Owner-occupier vs investor", "An owner-occupier buys a home to live in. An investor buys to rent it out. They face different rates and rules, "
     "so the two are shown separately."),
    ("Year-on-year (YoY)", "A comparison with the same quarter one year earlier, such as Sep 2026 against Sep 2025. Comparing like with like removes the "
     "regular seasonal pattern, for example weaker December quarters."),
    ("Original vs seasonally adjusted", "Original figures are the raw numbers as recorded. Seasonally adjusted figures have the calendar pattern "
     "statistically removed. This page uses Original data and YoY comparisons."),
    ("Percentage point (pp)", "The simple difference between two percentages. WA at -6.8% and Australia at -12.1% gives a gap of 5.3 pp. "
     "It is not the same as saying WA is 5.3% better."),
    ("Growth gap", "WA's YoY growth in loan count minus Australia's. Above zero means WA did better than the national market, "
     "which can mean it fell by less, not that it grew."),
    ("Average commitment size", "Total value of new loan commitments divided by the number of loans. It is a proxy for the typical loan, "
     "and moves with property prices and how much buyers borrow."),
    ("Share of national", "WA's loan count as a percentage of the Australian total. It shows whether WA is gaining or losing weight in the national market, "
     "whatever the national cycle is doing."),
    ("Volume vs loan size", "Total lending value equals the number of loans times the average loan. So value can rise while loan counts fall, "
     "if the average loan grows by more than the count shrinks."),
    ("Affordability", "How hard it is to buy a home relative to income. Rising prices, rising interest rates and tighter lending rules all make it harder."),
    ("Borrowing capacity", "The most a lender will let a person borrow, based on income, debts, living costs and interest rates."),
    ("Base effect", "Growth rates depend on the comparison period. If the same quarter last year was unusually strong, this year's growth looks weaker, and the reverse."),
]

CARD_HELP = [
    "Loans approved in the quarter",
    "Change vs the same quarter last year; gap is WA minus Australia",
    "Total lending value divided by number of loans",
    "WA's loan count as a share of Australia's",
]


def fig(d, cols, title, yfmt, zero=False):
    f = go.Figure()
    for col, name, colour, w in cols:
        f.add_scatter(x=d.quarter_end, y=d[col], name=name, line=dict(color=colour, width=w))
    if zero:
        f.add_hline(y=0, line_color="#555", line_width=1)
    f.update_layout(title=dict(text=title, font=dict(size=15)), height=340, margin=dict(l=10, r=10, t=60, b=10),
                    hovermode="x unified", plot_bgcolor="white", paper_bgcolor="white",
                    font=dict(family="Inter, system-ui, sans-serif", color="#1f2933"),
                    legend=dict(orientation="h", y=1.14, x=0),
                    yaxis=dict(tickformat=yfmt, gridcolor=GRID, zeroline=False), xaxis=dict(gridcolor=GRID))
    return f


def tone(delta):
    return "neg" if delta.lstrip().startswith("-") else "pos"


def section(df, seg, first):
    d = df[df.segment == seg].sort_values("quarter_end").reset_index(drop=True)
    last, prev = d.iloc[-1], d.iloc[-5]
    g = d.dropna(subset=["wa_count_yoy"])
    cards = [
        ("WA new loan commitments", f"{int(last.wa_loan_count):,}", f"{last.wa_loan_count - prev.wa_loan_count:+,.0f} vs a year ago"),
        ("WA count growth (YoY)", f"{last.wa_count_yoy:+.1%}", f"{last.wa_growth_gap_pp:+.1f} pp vs Australia"),
        ("Average WA commitment", f"${last.wa_avg_commitment_aud:,.0f}", f"{last.wa_avg_size_yoy:+.1%} YoY"),
        ("WA share of national", f"{last.wa_share_of_national:.1%}",
         f"{(last.wa_share_of_national - prev.wa_share_of_national) * 100:+.1f} pp vs a year ago"),
    ]
    cards_html = "".join(
        f'<div class="card"><div class="l">{a}</div><div class="v">{b}</div><div class="d {tone(c)}">{c}</div><div class="h">{h}</div></div>'
        for (a, b, c), h in zip(cards, CARD_HELP))
    f1 = fig(g, [("wa_count_yoy", "Western Australia", WA, 3), ("au_count_yoy", "Australia", AU, 2)],
             "Year-on-year growth in new loan commitments (count): WA vs Australia", ".0%", zero=True)
    f2 = fig(d, [("wa_avg_commitment_aud", "Western Australia", WA, 3), ("au_avg_commitment_aud", "Australia", AU, 2)],
             "Average size of new loan commitments", "$,.0f")
    lead, driver, monitor = write_finding(d)
    q = last.quarter_end.strftime("%b %Y")
    return f"""<section id="{seg}" class="seg" style="display:{'block' if first else 'none'}">
<p class="cap">{LABELS[seg]} first home buyers · new loan commitments · quarter ending {q} · Original series</p>
<div class="cards">{cards_html}</div>
<div class="panel">{f1.to_html(full_html=False, include_plotlyjs='cdn' if first else False)}
<p class="note">How to read: above zero means more lending than a year ago. Where the green line sits above the grey one, WA is doing better than the national market.</p></div>
<div class="panel">{f2.to_html(full_html=False, include_plotlyjs=False)}
<p class="note">If this line rises while the chart above falls, lending value is being held up by bigger loans, not more buyers.</p></div>
<div class="finding"><h2>Finding</h2>
<p><b>Lead or lag.</b> {html.escape(lead)}</p>
<p><b>What drove lending value.</b> {html.escape(driver)}</p>
<p class="mon"><b>{html.escape(monitor)}</b></p></div></section>"""


CSS = """
:root{--g:#0B6E4F;--g2:#0f8a63;--ink:#1f2933;--mute:#6b7280;--line:#e6e8eb;--bg:#f4f7f6}
*{box-sizing:border-box}
body{margin:0;font-family:Inter,system-ui,-apple-system,"Segoe UI",sans-serif;color:var(--ink);background:var(--bg);line-height:1.55}
header{background:linear-gradient(135deg,#08543c,var(--g2));color:#fff;padding:36px 24px 56px}
.wrap{max-width:1100px;margin:0 auto;padding:0 24px}
header .wrap{padding:0}
h1{margin:0 0 6px;font-size:clamp(24px,4vw,34px);letter-spacing:-.02em}
header p{margin:0;opacity:.88;max-width:720px}
main{margin-top:-32px;padding-bottom:24px}
.tabs{display:inline-flex;background:#fff;border-radius:999px;padding:4px;box-shadow:0 4px 14px rgba(15,60,45,.15);margin-bottom:18px}
.tabs button{padding:8px 20px;border:0;background:transparent;border-radius:999px;cursor:pointer;font:600 14px inherit;color:var(--mute)}
.tabs button.on{background:var(--g);color:#fff}
.cap{color:var(--mute);font-size:14px;margin:0 0 14px}
.cards{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-bottom:18px}
.card{background:#fff;border-radius:14px;padding:18px;box-shadow:0 1px 3px rgba(0,0,0,.06),0 8px 24px rgba(15,60,45,.06);border-top:4px solid var(--g)}
.card .l{font-size:13px;color:var(--mute);font-weight:600}
.card .v{font-size:clamp(24px,3vw,32px);font-weight:700;letter-spacing:-.02em;margin:2px 0}
.card .d{font-size:14px;font-weight:600}.d.pos{color:#0a7a4f}.d.neg{color:#c2410c}
.card .h{font-size:12px;color:var(--mute);margin-top:8px;border-top:1px dashed var(--line);padding-top:8px}
.panel{background:#fff;border-radius:14px;padding:12px 16px 8px;margin-bottom:18px;box-shadow:0 1px 3px rgba(0,0,0,.06),0 8px 24px rgba(15,60,45,.06)}
.note{font-size:13px;color:var(--mute);margin:0 4px 8px}
.finding{background:#fff;border-left:6px solid var(--g);border-radius:14px;padding:6px 24px 14px;box-shadow:0 1px 3px rgba(0,0,0,.06),0 8px 24px rgba(15,60,45,.06)}
.finding h2,.glossary h2{margin:16px 0 8px;font-size:20px}
.mon{background:#eef7f3;border-radius:10px;padding:10px 14px}
.glossary{margin-top:36px}
.glossary>p{color:var(--mute);margin:0 0 16px}
.terms{display:grid;grid-template-columns:repeat(2,1fr);gap:14px}
.term{background:#fff;border-radius:12px;padding:14px 18px;border:1px solid var(--line)}
.term dt{font-weight:700;color:var(--g);margin-bottom:4px}
.term dd{margin:0;font-size:14px;color:#3e4c59}
footer{color:var(--mute);font-size:12px;margin:32px 0 40px;border-top:1px solid var(--line);padding-top:16px}
@media(max-width:900px){.cards{grid-template-columns:repeat(2,1fr)}}
@media(max-width:640px){.terms{grid-template-columns:1fr}.wrap{padding:0 14px}}
"""


def main():
    df = pd.read_csv(ROOT / "data/processed/kpi_quarterly.csv", parse_dates=["quarter_end"])
    segs = list(LABELS)
    body = "\n".join(section(df, s, i == 0) for i, s in enumerate(segs))
    buttons = "".join(f'<button onclick="show(\'{s}\',this)" class="{"on" if i == 0 else ""}">{LABELS[s]}</button>' for i, s in enumerate(segs))
    terms = "".join(f"<div class='term'><dt>{html.escape(t)}</dt><dd>{html.escape(m)}</dd></div>" for t, m in GLOSSARY)
    page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>WA First-Home Buyer Lending Monitor</title><style>{CSS}</style></head><body>
<header><div class="wrap"><h1>WA First-Home Buyer Lending Monitor</h1>
<p>Is Western Australia's first-home-buyer lending leading or lagging the nation, and is lending value moving because of more loans or bigger loans?</p></div></header>
<main class="wrap"><div class="tabs">{buttons}</div>
{body}
<div class="glossary"><h2>What the terms mean</h2>
<p>A plain-English guide to the measures and economic terms used above.</p><dl class="terms">{terms}</dl></div>
<footer>Source: Australian Bureau of Statistics, Lending Indicators (5601.0), first home buyers, new loan commitments, Original series.
Growth rates compare each quarter with the same quarter a year earlier. Market information, not financial advice.</footer></main>
<script>function show(id,b){{document.querySelectorAll('.seg').forEach(s=>s.style.display='none');document.getElementById(id).style.display='block';
document.querySelectorAll('.tabs button').forEach(x=>x.classList.remove('on'));b.classList.add('on');window.dispatchEvent(new Event('resize'));}}</script></body></html>"""
    out = ROOT / "docs" / "index.html"
    out.write_text(page)
    print("wrote", out.relative_to(ROOT), f"{out.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
