"""Export the dashboard as a single static HTML page (docs/index.html) for GitHub Pages."""
import html
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

from findings import write_finding

ROOT = Path(__file__).resolve().parent.parent
WA, AU, GRID = "#0B6E4F", "#8A8F98", "#E6E8EB"
LABELS = {"owner_occupier": "Owner-occupier", "investor": "Investor"}


def fig(d, cols, title, yfmt, zero=False):
    f = go.Figure()
    for col, name, colour, w in cols:
        f.add_scatter(x=d.quarter_end, y=d[col], name=name, line=dict(color=colour, width=w))
    if zero:
        f.add_hline(y=0, line_color="#555", line_width=1)
    f.update_layout(title=title, height=340, margin=dict(l=10, r=10, t=50, b=10), hovermode="x unified",
                    plot_bgcolor="white", legend=dict(orientation="h", y=1.12, x=0),
                    yaxis=dict(tickformat=yfmt, gridcolor=GRID, zeroline=False), xaxis=dict(gridcolor=GRID))
    return f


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
    cards_html = "".join(f'<div class="card"><div class="l">{a}</div><div class="v">{b}</div><div class="d">{c}</div></div>' for a, b, c in cards)
    f1 = fig(g, [("wa_count_yoy", "Western Australia", WA, 3), ("au_count_yoy", "Australia", AU, 2)],
             "Year-on-year growth in new loan commitments (count): WA vs Australia", ".0%", zero=True)
    f2 = fig(d, [("wa_avg_commitment_aud", "Western Australia", WA, 3), ("au_avg_commitment_aud", "Australia", AU, 2)],
             "Average size of new loan commitments", "$,.0f")
    lead, driver, monitor = write_finding(d)
    q = last.quarter_end.strftime("%b %Y")
    return f"""<section id="{seg}" class="seg" style="display:{'block' if first else 'none'}">
<p class="cap">{LABELS[seg]} first home buyers · new loan commitments · quarter ending {q} · Original series</p>
<div class="cards">{cards_html}</div>
{f1.to_html(full_html=False, include_plotlyjs='cdn' if first else False)}
{f2.to_html(full_html=False, include_plotlyjs=False)}
<h2>Finding</h2>
<p><b>Lead or lag.</b> {html.escape(lead)}</p>
<p><b>What drove lending value.</b> {html.escape(driver)}</p>
<p><b>{html.escape(monitor)}</b></p></section>"""


def main():
    df = pd.read_csv(ROOT / "data/processed/kpi_quarterly.csv", parse_dates=["quarter_end"])
    segs = list(LABELS)
    body = "\n".join(section(df, s, i == 0) for i, s in enumerate(segs))
    buttons = "".join(f'<button onclick="show(\'{s}\',this)" class="{"on" if i == 0 else ""}">{LABELS[s]}</button>' for i, s in enumerate(segs))
    page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>WA First-Home Buyer Lending Monitor</title>
<style>body{{font-family:system-ui,sans-serif;max-width:1100px;margin:0 auto;padding:24px;color:#1f2933}}
h1{{margin:0 0 4px}}.cap{{color:#6b7280;font-size:14px}}.cards{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:16px 0}}
.card{{border:1px solid #e6e8eb;border-radius:8px;padding:14px}}.l{{font-size:13px;color:#6b7280}}.v{{font-size:28px;font-weight:600}}.d{{font-size:13px;color:#0B6E4F}}
button{{padding:6px 14px;border:1px solid #cbd2d9;background:#fff;border-radius:6px;cursor:pointer;margin-right:6px}}button.on{{background:#0B6E4F;color:#fff;border-color:#0B6E4F}}
footer{{color:#6b7280;font-size:12px;margin-top:24px}}@media(max-width:700px){{.cards{{grid-template-columns:repeat(2,1fr)}}}}</style></head><body>
<h1>WA First-Home Buyer Lending Monitor</h1>
<div>{buttons}</div>
{body}
<footer>Source: Australian Bureau of Statistics, Lending Indicators (5601.0), first home buyers, new loan commitments, Original series.
Growth rates compare each quarter with the same quarter a year earlier. Market information, not financial advice.</footer>
<script>function show(id,b){{document.querySelectorAll('.seg').forEach(s=>s.style.display='none');document.getElementById(id).style.display='block';
document.querySelectorAll('button').forEach(x=>x.classList.remove('on'));b.classList.add('on');window.dispatchEvent(new Event('resize'));}}</script></body></html>"""
    out = ROOT / "docs" / "index.html"
    out.write_text(page)
    print("wrote", out.relative_to(ROOT), f"{out.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
