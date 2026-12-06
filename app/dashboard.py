"""One-page dashboard: WA first-home buyer new loan commitments vs Australia."""
import sys
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "etl"))
from findings import write_finding  # noqa: E402

WA, AU, GRID = "#0B6E4F", "#8A8F98", "#E6E8EB"

st.set_page_config(page_title="WA First-Home Buyer Lending Monitor", layout="wide")


@st.cache_data
def load():
    return pd.read_csv(ROOT / "data/processed/kpi_quarterly.csv", parse_dates=["quarter_end"])


df = load()
labels = {"owner_occupier": "Owner-occupier", "investor": "Investor"}
seg = st.sidebar.radio("First home buyer segment", list(labels), format_func=labels.get)
d = df[df.segment == seg].sort_values("quarter_end").reset_index(drop=True)
last, prev = d.iloc[-1], d.iloc[-5]
q = last.quarter_end.strftime("%b %Y")

st.title("WA First-Home Buyer Lending Monitor")
st.caption(f"{labels[seg]} first home buyers · new loan commitments · quarter ending {q} · Original series")

c1, c2, c3, c4 = st.columns(4)
c1.metric("WA new loan commitments", f"{int(last.wa_loan_count):,}", f"{last.wa_loan_count - prev.wa_loan_count:+,.0f} vs a year ago")
c2.metric("WA count growth (YoY)", f"{last.wa_count_yoy:+.1%}", f"{last.wa_growth_gap_pp:+.1f} pp vs Australia")
c3.metric("Average WA commitment", f"${last.wa_avg_commitment_aud:,.0f}", f"{last.wa_avg_size_yoy:+.1%} YoY")
c4.metric("WA share of national", f"{last.wa_share_of_national:.1%}", f"{(last.wa_share_of_national - prev.wa_share_of_national) * 100:+.1f} pp vs a year ago")

def layout(fig, title, yfmt):
    fig.update_layout(title=title, height=340, margin=dict(l=10, r=10, t=50, b=10), hovermode="x unified",
                      plot_bgcolor="white", legend=dict(orientation="h", y=1.12, x=0),
                      yaxis=dict(tickformat=yfmt, gridcolor=GRID, zeroline=False), xaxis=dict(gridcolor=GRID))
    return fig

g = d.dropna(subset=["wa_count_yoy"])
f1 = go.Figure()
f1.add_scatter(x=g.quarter_end, y=g.wa_count_yoy, name="Western Australia", line=dict(color=WA, width=3))
f1.add_scatter(x=g.quarter_end, y=g.au_count_yoy, name="Australia", line=dict(color=AU, width=2))
f1.add_hline(y=0, line_color="#555", line_width=1)
st.plotly_chart(layout(f1, "Year-on-year growth in new loan commitments (count): WA vs Australia", ".0%"), width="stretch")

f2 = go.Figure()
f2.add_scatter(x=d.quarter_end, y=d.wa_avg_commitment_aud, name="Western Australia", line=dict(color=WA, width=3))
f2.add_scatter(x=d.quarter_end, y=d.au_avg_commitment_aud, name="Australia", line=dict(color=AU, width=2))
st.plotly_chart(layout(f2, "Average size of new loan commitments", "$,.0f"), width="stretch")

lead, driver, monitor = write_finding(d)
st.subheader("Finding")
st.markdown(f"**Lead or lag.** {lead}\n\n**What drove lending value.** {driver}\n\n**{monitor}**")
st.caption("Source: ABS Lending Indicators (cat. 5601.0), first home buyers, new loan commitments, Original series. "
           "Growth rates compare each quarter with the same quarter a year earlier.")
