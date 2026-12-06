"""Generate the written finding from kpi_quarterly so every number traces to the data."""
import pandas as pd


def latest_quarter_label(d):
    return pd.Timestamp(d).strftime("%b %Y")


def write_finding(df):
    """df: kpi_quarterly rows for one segment, sorted by quarter_end."""
    df = df.sort_values("quarter_end").reset_index(drop=True)
    last = df.iloc[-1]
    recent = df.tail(8)
    led = int((recent.wa_growth_gap_pp > 0).sum())
    avg_gap = recent.wa_growth_gap_pp.mean()
    q = latest_quarter_label(last.quarter_end)

    streak = 0
    for g in df.wa_growth_gap_pp.iloc[::-1].iloc[1:]:
        if g < 0:
            streak += 1
        else:
            break

    if last.wa_growth_gap_pp > 0:
        lead = (f"In {q} WA led: new loan commitments changed {last.wa_count_yoy:+.1%} year on year "
                f"against {last.au_count_yoy:+.1%} nationally (gap {last.wa_growth_gap_pp:+.1f} pp)")
        if streak:
            lead += f", after lagging for the previous {streak} quarters"
        lead += "."
    else:
        lead = (f"In {q} WA lagged: new loan commitments changed {last.wa_count_yoy:+.1%} year on year "
                f"against {last.au_count_yoy:+.1%} nationally (gap {last.wa_growth_gap_pp:+.1f} pp).")
    lead += f" Over the last 8 quarters WA led in {led} and the average gap was {avg_gap:+.1f} pp."

    if last.wa_count_yoy < 0 < last.wa_value_yoy:
        driver = (f"Lending value rose {last.wa_value_yoy:+.1%} even though loan counts fell: the average commitment "
                  f"grew {last.wa_avg_size_yoy:+.1%} to ${last.wa_avg_commitment_aud:,.0f}, more than offsetting lower volume.")
    elif abs(last.wa_avg_size_yoy) > abs(last.wa_count_yoy):
        driver = (f"Lending value moved {last.wa_value_yoy:+.1%}, driven mainly by average commitment size "
                  f"({last.wa_avg_size_yoy:+.1%}) rather than loan counts ({last.wa_count_yoy:+.1%}).")
    else:
        driver = (f"Lending value moved {last.wa_value_yoy:+.1%}, driven mainly by loan counts "
                  f"({last.wa_count_yoy:+.1%}) rather than average size ({last.wa_avg_size_yoy:+.1%}).")

    monitor = (f"Monitor next: whether WA's national share ({last.wa_share_of_national:.1%}) holds, and whether "
               f"average commitment growth keeps outpacing counts, a sign of price and borrowing-capacity "
               f"pressure on affordability.")
    return lead, driver, monitor
