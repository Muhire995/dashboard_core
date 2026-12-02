"""Annual leave balances: data loading and analysis (no UI)."""
import io
import re
from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st

from core.theme import GOLD, OK, RISK, WATCH

DOWNLOADS = Path.home() / "Downloads"
HIGH_BALANCE = 10   # days still untaken that count as "high" late in the year
LOW_BALANCE = 3
BANDS = ["Overdrawn (< 0)", f"Low (0-{LOW_BALANCE})", f"Healthy ({LOW_BALANCE}-{HIGH_BALANCE})",
         f"High ({HIGH_BALANCE}+)"]
BAND_COLORS = dict(zip(BANDS, [RISK, WATCH, OK, GOLD]))


def newest_export():
    files = sorted(DOWNLOADS.glob("timeoff_balances_details_*.csv"), key=lambda p: p.stat().st_mtime)
    return files[-1] if files else None


def as_of_from_name(name: str) -> date:
    m = re.search(r"(\d{4}-\d{2}-\d{2})", name or "")
    return date.fromisoformat(m.group(1)) if m else date.today()


@st.cache_data(show_spinner=False)
def load(name: str, raw: bytes) -> pd.DataFrame:
    df = pd.read_csv(io.BytesIO(raw)) if name.lower().endswith(".csv") else pd.read_excel(io.BytesIO(raw))
    df = df.rename(columns={
        "Employee name": "name", "Employee ID": "emp_id", "Status": "status", "Time-off type": "type",
        "Time-off policy": "policy", "Current balance": "balance", "From cycle": "from_cycle",
        "Carried over": "carried", "Adjustments": "adjust", "Used": "used", "Time-off unit": "unit",
        "Department": "dept", "Entity": "entity"})
    df = df[df["type"].eq("Annual Leave")].copy()
    for c in ("balance", "from_cycle", "carried", "adjust", "used"):
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)
    # "Last, First" -> "First Last"
    df["display"] = df["name"].str.split(",", n=1).map(
        lambda p: f"{p[1].strip()} {p[0].strip()}" if len(p) == 2 else p[0]).str.title()
    df["location"] = df["entity"].str.split("|").str[1].str.split(",").str[0].str.strip()
    df["earned"] = df["used"] + df["balance"]          # days available so far this cycle
    df["band"] = pd.cut(df["balance"], [-1000, -0.001, LOW_BALANCE, HIGH_BALANCE - 0.001, 1000],
                        labels=BANDS)
    return df


def utilisation(d: pd.DataFrame) -> float:
    earned = d["earned"].clip(lower=0).sum()
    return d["used"].sum() / earned * 100 if earned else 0.0


def build_findings(df, as_of, days_left):
    items = []
    high = df[df["balance"] >= HIGH_BALANCE]
    if len(high):
        top = high.groupby("dept").size().sort_values(ascending=False)
        items.append((
            f"{len(high)} staff ({len(high) / len(df):.0%}) still hold {HIGH_BALANCE}+ days "
            f"({high['balance'].sum():.0f} days in total) with {days_left} days left in {as_of.year}. "
            f"Most are in {top.index[0]} ({top.iloc[0]}).",
            "Ask supervisors to agree leave dates with these staff now, and confirm the carry-over rule "
            "so nobody loses days or takes them all in the same December weeks.",
            "risk" if len(high) / len(df) >= 0.25 else "watch"))
    neg = df[df["balance"] < 0]
    if len(neg):
        top = neg.groupby("dept").size().sort_values(ascending=False)
        items.append((
            f"{len(neg)} staff are overdrawn by {-neg['balance'].sum():.1f} days in total "
            f"(largest: {neg.loc[neg['balance'].idxmin(), 'display']} at {neg['balance'].min():.2f}). "
            f"{top.index[0]} has the most ({top.iloc[0]}).",
            "Confirm each case was approved; agree how the negative days are recovered "
            "(next cycle, unpaid leave or adjustment) and block further requests until settled.",
            "risk"))
    zero = df[df["used"] == 0]
    if len(zero):
        new_ = int((zero["adjust"] > 0).sum())
        items.append((
            f"{len(zero)} staff have not taken any leave this cycle"
            + (f" ({new_} of them have balance adjustments, likely recent joiners)." if new_ else "."),
            "Check in with the others: no leave in a full year is a wellbeing and control risk "
            "(segregation of duties in finance and investment roles).",
            "watch"))
    dept_u = df.groupby("dept").apply(utilisation, include_groups=False)
    dept_n = df["dept"].value_counts()
    low_u = dept_u[(dept_n.reindex(dept_u.index) >= 5) & (dept_u < utilisation(df) - 10)].sort_values()
    if len(low_u):
        items.append((
            "Leave uptake is lowest in " + ", ".join(f"{d} ({v:.0f}%)" for d, v in low_u.items())
            + f" against {utilisation(df):.0f}% overall.",
            "Review workload and cover arrangements in these teams so people can actually take leave.",
            "watch"))
    if int((df["carried"] != 0).sum()) == 0:
        items.append((
            "No carried-over days appear in this export.",
            "Confirm the carry-over policy for year end and communicate the deadline to all staff.",
            "ok"))
    if not items:
        items.append(("No significant issues in this selection.", "Continue monitoring monthly.", "ok"))
    return items
