"""Professional Review 2026 dashboard (70-20-10 development plans)."""
import html
import re

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from core.review_data import (DEFAULT_FILE, MEAS_TARGET, PILLARS, SPAN_LIMIT, THEMES, build_findings,
                              duplicate_groups, load, risk_color)
from core.source import LEAVE_PAGE, back_to_home, data_source
from core.theme import (BRAND_BLUE, GOLD, INK, INK_2, OK, RISK, WATCH, chip, findings_grid, footer, hbar, kpi_card,
                        page_header, paged_table, panel_title, plot, progress_bars, render_logo, style_fig, vbar)

# ---------------------------------------------------------------------------
# App shell
# ---------------------------------------------------------------------------
with st.sidebar:
    render_logo()
    back_to_home("Annual Leave Balances", LEAVE_PAGE)
    st.markdown('<div class="sb-eyebrow" style="margin-top:1rem">Dashboard</div>'
                '<div class="sb-title">Professional Review 2026</div>', unsafe_allow_html=True)
    current = data_source("review", "Upload report (.xls / .xlsx)", ["xls", "xlsx"],
                          lambda: DEFAULT_FILE)
    st.markdown("<hr/>", unsafe_allow_html=True)
    st.markdown('<div class="sb-eyebrow sb-nav-label">Navigate</div>', unsafe_allow_html=True)
    page = st.radio(
        "Section",
        ["Executive Summary", "Workforce", "Plan Quality", "Development Themes",
         "Copy-paste Check", "Staff Explorer", "Findings & Recommendations"],
        label_visibility="collapsed",
        key="review_section",
    )

if current is None:
    st.markdown('<div class="hero"><div class="hero-eyebrow">Professional Review 2026</div>'
                '<div class="hero-title">Upload the report to begin</div>'
                '<div class="hero-sub">Use the uploader in the sidebar: the "Inkomoko Professional Review Report" '
                'export (.xls or .xlsx). The file stays in this session only.</div></div>', unsafe_allow_html=True)
    st.stop()
with st.spinner("Reading report..."):
    data = load(*current)

with st.sidebar:
    st.markdown("<hr/>", unsafe_allow_html=True)
    st.markdown('<div class="sb-eyebrow sb-nav-label">Filters</div>', unsafe_allow_html=True)
    depts = st.multiselect("Department", sorted(data["dept"].dropna().unique()), key="review_dept")
    sups = st.multiselect("Supervisor", sorted(data["supervisor"].dropna().unique()), key="review_sup")
    bands = st.multiselect("Tenure", list(data["tenure_band"].cat.categories), key="review_band")

df = data
if depts:
    df = df[df["dept"].isin(depts)]
if sups:
    df = df[df["supervisor"].isin(sups)]
if bands:
    df = df[df["tenure_band"].isin(bands)]
if df.empty:
    st.warning("No staff match these filters.")
    st.stop()

n = len(df)
meas_cols = [f"meas_{t}" for _, t in PILLARS.values()]
pct_measurable = df[meas_cols].to_numpy().mean() * 100
fully_measurable = (df["meas_count"] == 3).mean() * 100
by_pillar = {lbl: df[f"meas_{t}"].mean() * 100 for lbl, (o, t) in PILLARS.items()}
span = df.groupby("supervisor").size()
dups = duplicate_groups(df)
theme_share = (df[list(THEMES)].mean() * 100).sort_values(ascending=False)
scope = "Rwanda" if not (depts or sups or bands) else "this selection"


if page == "Executive Summary":
    none_n = int((df["meas_count"] == 0).sum())
    st.markdown(
        '<div class="hero"><div class="hero-eyebrow">2026 · Professional Review · 70-20-10</div>'
        f'<div class="hero-title">How measurable are {scope}\'s development plans?</div>'
        f'<div class="hero-sub">{pct_measurable:.0f}% of targets can be measured, {MEAS_TARGET - pct_measurable:.0f} '
        f'points below the {MEAS_TARGET}% goal; {none_n} of {n} staff have no measurable target at all.</div></div>',
        unsafe_allow_html=True,
    )
    cols = st.columns(5)
    with cols[0]:
        kpi_card("Staff reviewed", f"{n}", note=f"Across {df['dept'].nunique()} departments")
    with cols[1]:
        kpi_card("Measurable targets", f"{pct_measurable:.0f}%", target=f"{MEAS_TARGET}%",
                 progress=pct_measurable, target_pct=MEAS_TARGET,
                 flag="ok" if pct_measurable >= MEAS_TARGET else "risk")
    with cols[2]:
        kpi_card("Plans fully measurable", f"{fully_measurable:.0f}%", target=f"{MEAS_TARGET}%",
                 progress=fully_measurable, target_pct=MEAS_TARGET,
                 flag="ok" if fully_measurable >= MEAS_TARGET else "risk",
                 note=f"{(df['meas_count'] == 3).sum()} of {n} staff have all three targets measurable")
    with cols[3]:
        kpi_card("Supervisors", f"{df['supervisor'].nunique()}",
                 note=f"Largest team: {span.max()} plans", flag="risk" if span.max() > SPAN_LIMIT else None,
                 risk_text=f"{int((span > SPAN_LIMIT).sum())} above {SPAN_LIMIT} plans")
    with cols[4]:
        kpi_card("Median tenure", f"{df['tenure_yrs'].median():.1f}", unit="years",
                 note=f"{int((df['tenure_yrs'] < 1).sum())} joined in the last 12 months")

    st.write("")
    left, right = st.columns([3, 2])
    with left:
        with st.container(border=True):
            panel_title("Measurable targets by pillar",
                        "A target is measurable when it names a number, a frequency or a deadline.")
            plot(progress_bars(list(by_pillar), list(by_pillar.values()), target=MEAS_TARGET,
                               colors={k: risk_color(v) for k, v in by_pillar.items()}, height=250))
            st.markdown('<div class="panel-note">Darker bars are further below the target.</div>',
                        unsafe_allow_html=True)
    with right:
        with st.container(border=True):
            panel_title("Key signals")
            dept_top = df["dept"].value_counts()
            chip("▲ Plan quality",
                 f"{none_n} staff ({none_n / n:.0%}) have no measurable target.", "risk" if none_n else "ok")
            if not dups.empty:
                chip("● Templated goals",
                     f"{len(dups)} texts are copied word-for-word into {int(dups['Copies'].sum())} plan entries.", "watch")
            chip("● Coaching load",
                 f"Largest team: {span.idxmax()} reviews {span.max()} plans.",
                 "watch" if span.max() > SPAN_LIMIT else "ok")
            chip("✓ Top development theme",
                 f"{theme_share.index[0]} ({theme_share.iloc[0]:.0f}% of staff), then "
                 f"{theme_share.index[1].lower()} ({theme_share.iloc[1]:.0f}%).", "ok")
            chip("✓ Workforce",
                 f"{dept_top.index[0]} holds {dept_top.iloc[0]} of {n} staff ({dept_top.iloc[0] / n:.0%}).", "ok")

elif page == "Workforce":
    page_header("Workforce", "Who is in this review")
    c1, c2 = st.columns(2)
    with c1:
        with st.container(border=True):
            panel_title("Headcount by department")
            d = df["dept"].value_counts()
            plot(hbar(d.index, d.values))
    with c2:
        with st.container(border=True):
            panel_title("Tenure distribution")
            t = df["tenure_band"].value_counts().reindex(df["tenure_band"].cat.categories)
            plot(vbar([str(x) for x in t.index], t.values))
    c3, c4 = st.columns(2)
    with c3:
        with st.container(border=True):
            panel_title("Hiring by year")
            j = df.dropna(subset=["joined"]).groupby(df["joined"].dt.year).size()
            plot(vbar([str(int(y)) for y in j.index], j.values, color=BRAND_BLUE))
    with c4:
        with st.container(border=True):
            panel_title("Plans per supervisor (top 15)", f"Dotted line: {SPAN_LIMIT} plans.")
            s = span.sort_values(ascending=False).head(15)
            plot(hbar(s.index, s.values, colors={k: (RISK if v > SPAN_LIMIT else BRAND_BLUE) for k, v in s.items()},
                      ref=SPAN_LIMIT))
    with st.container(border=True):
        panel_title("Most common job titles")
        tt = df["title"].value_counts().head(12)
        plot(hbar(tt.index, tt.values))

elif page == "Plan Quality":
    page_header("Plan quality", "Can these targets be measured at year end?")
    c1, c2 = st.columns(2)
    with c1:
        with st.container(border=True):
            panel_title("Measurable targets by pillar")
            plot(progress_bars(list(by_pillar), list(by_pillar.values()), target=MEAS_TARGET,
                               colors={k: risk_color(v) for k, v in by_pillar.items()}, height=250))
    with c2:
        with st.container(border=True):
            panel_title("How many of each person's 3 targets are measurable")
            m = df["meas_count"].value_counts().reindex([0, 1, 2, 3], fill_value=0)
            fig = vbar(["None", "1 of 3", "2 of 3", "All 3"], m.values, colors=[RISK, WATCH, BRAND_BLUE, OK], height=270)
            fig.update_traces(text=[f"{v} staff ({v / n:.0%})" for v in m.values])
            fig.update_yaxes(title="Staff", range=[0, m.max() * 1.25])
            plot(fig)
    with st.container(border=True):
        panel_title("Measurable targets by department", f"Dotted line: {MEAS_TARGET}% target.")
        dq = (df.groupby("dept")[meas_cols].mean().mean(axis=1) * 100).sort_values(ascending=False)
        plot(progress_bars(dq.index, dq.values, target=MEAS_TARGET, colors={k: risk_color(v) for k, v in dq.items()},
                           height=max(260, 40 * len(dq) + 60)))
    weak = df[df["meas_count"] == 0][["name", "title", "dept", "supervisor", "tgt70", "tgt20", "tgt10"]]
    with st.container(border=True):
        panel_title(f"Plans with no measurable target ({len(weak)})", "Candidates for a follow-up conversation.")
        paged_table(weak.rename(columns={"name": "Name", "title": "Job title", "dept": "Department",
                                         "supervisor": "Supervisor", "tgt70": "Target 70%",
                                         "tgt20": "Target 20%", "tgt10": "Target 10%"}),
                    key="rv_weak", long_cols=("Target 70%", "Target 20%", "Target 10%"), name_col="Name",
                    download_name="plans_without_measurable_target")

elif page == "Development Themes":
    page_header("Development themes", "What people want to grow")
    with st.container(border=True):
        panel_title("Share of staff mentioning each theme",
                    "Detected from keywords across all six objective and target fields; one plan can cover several themes.")
        plot(hbar(theme_share.index, theme_share.values, suffix="%", color=GOLD, x_range=[0, 105]))
    with st.container(border=True):
        panel_title("Top three themes in each department", "Share of the department's staff mentioning the theme.")
        share = df.groupby("dept")[list(THEMES)].mean() * 100
        counts = df["dept"].value_counts()
        rows = []
        for d in counts.index:
            top3 = share.loc[d].sort_values(ascending=False).head(3)
            rows.append({"Department": d, "Staff": int(counts[d]),
                         **{f"Theme {i}": f"{t} ({v:.0f}%)" for i, (t, v) in enumerate(top3.items(), 1)}})
        paged_table(pd.DataFrame(rows), key="rv_themes", page_size=10, name_col="Department",
                    download_name="top_themes_by_department")

elif page == "Copy-paste Check":
    page_header("Copy-paste check", "Goals shared word for word")
    if dups.empty:
        chip("✓ No duplicates", "No identical objectives or targets in this selection.", "ok")
    else:
        cols = st.columns(3)
        with cols[0]:
            kpi_card("Shared texts", f"{len(dups)}")
        with cols[1]:
            kpi_card("Plan entries affected", f"{int(dups['Copies'].sum())}")
        with cols[2]:
            kpi_card("Most copied text", f"{int(dups['Copies'].max())} plans")
        st.write("")
        with st.container(border=True):
            panel_title("Identical objectives and targets",
                        "Shared team goals can be fine, but a personal development plan should reflect the person.")
            paged_table(dups, key="rv_dups", long_cols=("Shared text", "Staff", "Supervisors"),
                        download_name="copied_goals")

elif page == "Staff Explorer":
    page_header("Staff explorer", "Look up any plan")
    q = st.text_input("Search name, job title or keyword")
    view = df
    if q:
        hay = df[["name", "title", "obj70", "tgt70", "obj20", "tgt20", "obj10", "tgt10"]].fillna("").agg(" ".join, axis=1)
        view = df[hay.str.contains(re.escape(q), case=False)]
    with st.container(border=True):
        panel_title(f"{len(view)} staff")
        paged_table(
            view[["name", "title", "dept", "supervisor", "joined", "tenure_yrs", "meas_count"]].rename(columns={
                "name": "Name", "title": "Job title", "dept": "Department", "supervisor": "Supervisor",
                "joined": "Joined", "tenure_yrs": "Tenure (yrs)", "meas_count": "Measurable targets /3"}),
            key="rv_staff", name_col="Name", download_name="professional_review_staff")
    pick = st.selectbox("Open a plan", [""] + view["name"].tolist())
    if pick:
        r = view[view["name"] == pick].iloc[0]
        st.markdown(f'<div class="page-eyebrow">{html.escape(str(r["dept"]))}</div>'
                    f'<div class="page-title">{html.escape(str(r["name"]))}</div>', unsafe_allow_html=True)
        st.caption(f"{r['title']} · supervisor: {r['supervisor']}")
        for label, (o, t) in PILLARS.items():
            ok = bool(r[f"meas_{t}"])
            badge = ('<span class="badge badge-ok">Measurable</span>' if ok
                     else '<span class="badge badge-low">Not measurable</span>')
            with st.container(border=True):
                st.markdown(f'<div class="panel-title">{label} &nbsp; {badge}</div>'
                            f'<div class="plan-text"><b>Objective:</b> {html.escape(str(r[o]))}<br><br>'
                            f'<b>Target:</b> {html.escape(str(r[t]))}</div>', unsafe_allow_html=True)

elif page == "Findings & Recommendations":
    page_header("Findings & recommendations", "What HR should act on")
    findings_grid(build_findings(df, dups, span))
    st.caption("Measurability and themes are detected from keywords: a first screen, not a final judgement.")

footer(current[0])
