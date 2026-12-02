"""Professional Review 2026: data loading and analysis (no UI)."""
import io
import re
from pathlib import Path

import pandas as pd
import streamlit as st

from core.theme import OK, RISK, WATCH

DEFAULT_FILE = Path.home() / "Downloads" / "Inkomoko Professional Review Report (1).xls"

COLS = ["name", "title", "dept", "company", "supervisor", "joined",
        "obj70", "tgt70", "obj20", "tgt20", "obj10", "tgt10"]
PILLARS = {
    "On the job (70%)": ("obj70", "tgt70"),
    "Coaching (20%)": ("obj20", "tgt20"),
    "Formal learning (10%)": ("obj10", "tgt10"),
}
# A target counts as measurable if it has a number, a percentage, a frequency or a deadline.
MEASURABLE = re.compile(
    r"\d|%|\b(?:daily|weekly|bi-?weekly|monthly|quarterly|annually|yearly|every|each|per "
    r"(?:day|week|month|quarter|year)|at least|by (?:the )?end|by (?:jan|feb|mar|apr|may|jun|jul|aug|"
    r"sep|oct|nov|dec)|deadline|q[1-4])\b", re.I)
THEMES = {
    "Leadership & people management": r"lead|manag(?:e|ing|ement) (?:the |my )?team|people manage|supervis|delegat|mentor",
    "Communication": r"communicat|public speaking|present|writ(?:e|ing|ten)|report(?:ing)? skill",
    "Client focus": r"client|customer",
    "Data & digital tools": r"data|digital|technolog|survey ?cto|odoo|dashboard|system|software|power ?bi|computer",
    "Excel & financial skills": r"excel|financ|budget|account|tax|model",
    "Project management": r"project",
    "Planning & priorities": r"priorit|plan(?:ning)?|time manage|deadline|schedul|to.?do",
    "Training & facilitation": r"train(?:ing|er)|facilitat|deliver(?:y)? (?:of )?session",
    "Feedback & check-ins": r"feedback|check.?in|1:1|one.on.one",
    "Procurement & compliance": r"procure|compliance|contract|bid|vendor",
    "Strategy & innovation": r"strateg|innovat",
    "Language": r"english|french|language|icyongereza",
    "Certification & courses": r"certif|course|online|acca|cpa|cfa|degree|master|diploma|workshop|webinar",
}
MEAS_TARGET = 80  # % of targets that should be measurable; used for on/off-target flags
SPAN_LIMIT = 8    # supervisors reviewing more plans than this are flagged


def risk_color(pct):
    return OK if pct >= MEAS_TARGET else (WATCH if pct >= 50 else RISK)



# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def load(name: str, raw: bytes) -> pd.DataFrame:
    df = pd.read_excel(io.BytesIO(raw), header=None, skiprows=3).iloc[:, :12]
    df.columns = COLS
    df = df.dropna(subset=["name"]).copy()
    for c in COLS:
        df[c] = df[c].astype("string").str.strip()
    df["joined"] = pd.to_datetime(df["joined"], format="%d-%m-%Y", errors="coerce")
    today = pd.Timestamp.today().normalize()
    df["tenure_yrs"] = ((today - df["joined"]).dt.days / 365.25).round(1)
    df["tenure_band"] = pd.cut(df["tenure_yrs"], [-1, 1, 3, 5, 10, 100],
                               labels=["< 1 yr", "1-3 yrs", "3-5 yrs", "5-10 yrs", "10+ yrs"])
    for label, (o, t) in PILLARS.items():
        df[f"meas_{t}"] = df[t].fillna("").str.contains(MEASURABLE)
    df["meas_count"] = df[[f"meas_{t}" for _, t in PILLARS.values()]].sum(axis=1)
    text = df[["obj70", "tgt70", "obj20", "tgt20", "obj10", "tgt10"]].fillna("").agg(" ".join, axis=1)
    for theme, pat in THEMES.items():
        df[theme] = text.str.contains(pat, case=False, regex=True)
    return df


def duplicate_groups(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for label, (o, t) in PILLARS.items():
        for field, kind in ((o, "Objective"), (t, "Target")):
            s = df[[field, "name", "supervisor"]].dropna()
            s = s[s[field].str.len() > 20]
            for text, g in s.groupby(field):
                if len(g) > 1:
                    rows.append({"Pillar": label, "Field": kind, "Copies": len(g),
                                 "Shared text": text[:160] + ("…" if len(text) > 160 else ""),
                                 "Staff": ", ".join(g["name"]),
                                 "Supervisors": ", ".join(sorted(g["supervisor"].unique()))})
    return pd.DataFrame(rows).sort_values("Copies", ascending=False) if rows else pd.DataFrame()


def build_findings(df, dups, span):
    """Plain-language (finding, recommendation, severity) tuples from the filtered data."""
    items = []
    meas_cols = [f"meas_{t}" for _, t in PILLARS.values()]
    pct = df[meas_cols].to_numpy().mean() * 100
    none_n = int((df["meas_count"] == 0).sum())
    if pct < MEAS_TARGET:
        by_pillar = {lbl: df[f"meas_{t}"].mean() * 100 for lbl, (o, t) in PILLARS.items()}
        weakest = min(by_pillar, key=by_pillar.get)
        items.append((
            f"Only {pct:.0f}% of targets are measurable (target {MEAS_TARGET}%); {none_n} staff have no "
            f"measurable target at all. The weakest pillar is {weakest} at {by_pillar[weakest]:.0f}%.",
            "Return plans with no measurable target for a quick revision: every target should name a number, "
            "a frequency or a deadline so it can be assessed at year end.",
            "risk" if pct < 60 else "watch"))
    dept_q = (df.groupby("dept")[meas_cols].mean().mean(axis=1) * 100)
    dept_n = df["dept"].value_counts()
    weak_depts = dept_q[(dept_q < 50) & (dept_n.reindex(dept_q.index) >= 5)].sort_values()
    if len(weak_depts):
        names = ", ".join(f"{d} ({v:.0f}%)" for d, v in weak_depts.items())
        items.append((
            f"Plan quality is lowest in {names}.",
            "Run a short goal-writing session with these teams and their supervisors before the next review.",
            "risk"))
    if not dups.empty:
        items.append((
            f"{len(dups)} objectives or targets are shared word-for-word across {int(dups['Copies'].sum())} plan entries.",
            "Ask the supervisors concerned to personalise templated goals so each plan reflects the person's own needs.",
            "watch"))
    heavy = span[span > SPAN_LIMIT].sort_values(ascending=False)
    if len(heavy):
        names = ", ".join(f"{s} ({n})" for s, n in heavy.items())
        items.append((
            f"{len(heavy)} supervisor(s) review more than {SPAN_LIMIT} plans: {names}.",
            "Spread the coaching load or use group coaching so the 20% coaching commitments can be delivered.",
            "watch"))
    theme_share = df[list(THEMES)].mean() * 100
    lead = theme_share.get("Leadership & people management", 0)
    if lead >= 40:
        items.append((
            f"{lead:.0f}% of staff want to grow leadership and people-management skills.",
            "Turn this demand into a structured team-lead or emerging-leaders track with clear criteria.",
            "ok"))
    missing = int(df["joined"].isna().sum())
    if missing:
        items.append((f"{missing} record(s) have no joining date.",
                      "Complete the joining dates in the HR system so tenure analysis is accurate.", "watch"))
    if not items:
        items.append(("No significant issues in this selection.", "Continue monitoring at the next review.", "ok"))
    return items
