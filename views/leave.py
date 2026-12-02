"""Annual Leave Balances dashboard."""
import re
from datetime import date

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from core.leave_data import (BAND_COLORS, BANDS, HIGH_BALANCE, as_of_from_name, build_findings, load,
                             newest_export, utilisation)
from core.source import REVIEW_PAGE, back_to_home, data_source
from core.theme import (BRAND_BLUE, GOLD, INK, INK_2, OK, RISK, WATCH, chip, findings_grid, footer, kpi_card,
                        page_header, paged_table, panel_title, plot, progress_bars, render_logo, style_fig, vbar)

# ---------------------------------------------------------------------------
# App shell
# ---------------------------------------------------------------------------
with st.sidebar:
    render_logo()
    back_to_home("Professional Review 2026", REVIEW_PAGE)
    st.markdown('<div class="sb-eyebrow" style="margin-top:1rem">Dashboard</div>'
                '<div class="sb-title">Annual Leave Balances</div>', unsafe_allow_html=True)
    current = data_source("leave", "Upload time-off export (.csv / .xlsx)", ["csv", "xlsx"], newest_export)
    st.markdown("<hr/>", unsafe_allow_html=True)
    st.markdown('<div class="sb-eyebrow sb-nav-label">Navigate</div>', unsafe_allow_html=True)
    page = st.radio(
        "Section",
        ["Executive Summary", "Departments", "Locations", "Balances", "Overdrawn & Unused",
         "Staff Explorer", "Findings & Recommendations"],
        label_visibility="collapsed",
        key="leave_section",
    )

if current is None:
    st.markdown('<div class="hero"><div class="hero-eyebrow">Annual leave</div>'
                '<div class="hero-title">Upload the time-off export to begin</div>'
                '<div class="hero-sub">Use the uploader in the sidebar: the "timeoff_balances_details_&lt;date&gt;.csv" '
                'export from the HR system. The file stays in this session only.</div></div>', unsafe_allow_html=True)
    st.stop()
src_name = current[0]
as_of = as_of_from_name(src_name)
days_left = (date(as_of.year, 12, 31) - as_of).days
with st.spinner("Reading export..."):
    data = load(*current)

with st.sidebar:
    st.markdown("<hr/>", unsafe_allow_html=True)
    st.markdown('<div class="sb-eyebrow sb-nav-label">Filters</div>', unsafe_allow_html=True)
    depts = st.multiselect("Department", sorted(data["dept"].dropna().unique()), key="leave_dept")
    locs = st.multiselect("Location", sorted(data["location"].dropna().unique()), key="leave_loc")
    bands = st.multiselect("Balance band", BANDS, key="leave_band")
    st.caption(f"Data as of {as_of:%d %b %Y}")

df = data
if depts:
    df = df[df["dept"].isin(depts)]
if locs:
    df = df[df["location"].isin(locs)]
if bands:
    df = df[df["band"].isin(bands)]
if df.empty:
    st.warning("No staff match these filters.")
    st.stop()

n = len(df)
total_bal = df["balance"].sum()
high_n = int((df["balance"] >= HIGH_BALANCE).sum())
neg_n = int((df["balance"] < 0).sum())
zero_n = int((df["used"] == 0).sum())
util = utilisation(df)
scope = "Rwanda" if not (depts or locs or bands) else "this selection"


def band_counts(d):
    return d["band"].value_counts().reindex(BANDS, fill_value=0)


def group_table(col):
    g = df.groupby(col).agg(staff=("emp_id", "size"), avg_used=("used", "mean"),
                            avg_balance=("balance", "mean"), days_left=("balance", "sum"),
                            high=("balance", lambda s: (s >= HIGH_BALANCE).sum()),
                            overdrawn=("balance", lambda s: (s < 0).sum()))
    g["uptake"] = df.groupby(col).apply(utilisation, include_groups=False)
    return g.sort_values("staff", ascending=False)


def avg_used_vs_balance(g):
    """Stacked bar per group: days used + days still available = days earned so far (per person)."""
    g = g.sort_values("avg_balance", ascending=False)
    fig = go.Figure()
    fig.add_bar(y=g.index, x=g["avg_used"], orientation="h", name="Days used", marker_color=INK_2,
                text=g["avg_used"].map(lambda v: f"{v:.0f}"), textposition="inside", insidetextanchor="middle",
                textfont=dict(color="#FFFFFF", size=13), hovertemplate="%{y}: %{x:.1f} days used<extra></extra>")
    fig.add_bar(y=g.index, x=g["avg_balance"].clip(lower=0), orientation="h", name="Days still available",
                marker_color=BRAND_BLUE, text=g["avg_balance"].map(lambda v: f"{v:.0f}"), textposition="inside",
                insidetextanchor="middle", textfont=dict(color=INK_2, size=13),
                hovertemplate="%{y}: %{x:.1f} days left<extra></extra>")
    style_fig(fig, height=max(300, 48 * len(g) + 80), legend=True)
    fig.update_traces(textangle=0, constraintext="none")
    fig.update_layout(barmode="stack", bargap=0.25, uniformtext=dict(minsize=13, mode="show"))
    fig.update_xaxes(showgrid=True, gridcolor="#EDF0F4", title="Days per person")
    fig.update_yaxes(showgrid=False, automargin=True, autorange="reversed")
    return fig


if page == "Executive Summary":
    st.markdown(
        f'<div class="hero"><div class="hero-eyebrow">Annual leave · as of {as_of:%d %b %Y} · '
        f'{days_left} days to year end</div>'
        f'<div class="hero-title">{total_bal:,.0f} days of leave still untaken in {scope}</div>'
        f'<div class="hero-sub">{high_n} of {n} staff ({high_n / n:.0%}) still hold {HIGH_BALANCE}+ days '
        f'with {days_left} days of the year left, while {neg_n} are already overdrawn.</div></div>',
        unsafe_allow_html=True,
    )
    high_days = df.loc[df["balance"] >= HIGH_BALANCE, "balance"].sum()
    cols = st.columns(5)
    with cols[0]:
        kpi_card("Staff", f"{n}", note=f"{df['dept'].nunique()} departments, {df['location'].nunique()} offices")
    with cols[1]:
        kpi_card("Leave taken so far", f"{util:.0f}%", progress=util,
                 note=f"Of the leave earned this year; {df['used'].mean():.1f} days per person")
    with cols[2]:
        kpi_card(f"Staff with {HIGH_BALANCE}+ days left", f"{high_n}", unit="staff", progress=high_n / n * 100,
                 note=f"{high_n / n:.0%} of staff, {high_days:,.0f} days between them",
                 flag="risk" if high_n else None, risk_text=f"Plan leave in the next {days_left} days")
    with cols[3]:
        kpi_card("Overdrawn", f"{neg_n}", unit="staff",
                 note=f"{-df.loc[df['balance'] < 0, 'balance'].sum():.1f} days below zero in total",
                 flag="risk" if neg_n else "ok", risk_text="Needs follow-up", ok_text="None")
    with cols[4]:
        kpi_card("No leave taken", f"{zero_n}", unit="staff", note="Used 0 days this cycle",
                 flag="risk" if zero_n else "ok", risk_text="Check in with them", ok_text="None")

    st.write("")
    left, right = st.columns([3, 2])
    with left:
        with st.container(border=True):
            panel_title("Staff by remaining balance",
                        f"Days still available as of {as_of:%d %b %Y}.")
            bc = band_counts(df)
            fig = vbar(bc.index, bc.values, colors=[BAND_COLORS[b] for b in bc.index], height=290)
            fig.update_traces(text=[f"{v} staff ({v / n:.0%})" for v in bc.values])
            fig.update_yaxes(title="Staff", range=[0, bc.max() * 1.22])
            plot(fig)
    with right:
        with st.container(border=True):
            panel_title("Key signals")
            g = group_table("dept")
            chip("▲ Year-end backlog",
                 f"{high_n} staff hold {df.loc[df['balance'] >= HIGH_BALANCE, 'balance'].sum():.0f} days between them.",
                 "risk" if high_n else "ok")
            chip("▲ Overdrawn",
                 f"{neg_n} staff are below zero ({df.loc[df['balance'] < 0, 'balance'].sum():.1f} days).",
                 "risk" if neg_n else "ok")
            chip("● No leave yet", f"{zero_n} staff have used 0 days this cycle.", "watch" if zero_n else "ok")
            big = g[g["staff"] >= 5]
            if not big.empty:
                lo = big["uptake"].idxmin()
                chip("● Lowest uptake", f"{lo}: {big.loc[lo, 'uptake']:.0f}% of earned days used.", "watch")
            chip("✓ Average", f"{df['used'].mean():.1f} days used and {df['balance'].mean():.1f} days left per person.",
                 "ok")

elif page in ("Departments", "Locations"):
    col = "dept" if page == "Departments" else "location"
    page_header(page, "Who is taking leave, and who is not" if col == "dept" else "Leave across the field offices")
    g = group_table(col)
    c1, c2 = st.columns(2)
    with c1:
        with st.container(border=True):
            panel_title("Leave per person: used and still available", "Average days per person; the full bar is the leave earned so far.")
            plot(avg_used_vs_balance(g))
    with c2:
        with st.container(border=True):
            panel_title("Share of earned leave already taken", "Darker bars are well below the overall rate.")
            up = g["uptake"].sort_values(ascending=False)
            plot(progress_bars(up.index, up.values, target=util, target_label=f"Overall {util:.0f}%",
                               colors={k: (OK if v >= util else WATCH if v >= util - 10 else RISK) for k, v in up.items()},
                               height=max(280, 40 * len(up) + 70)))
    with st.container(border=True):
        panel_title("Summary table")
        t = g.reset_index().rename(columns={
            col: "Department" if col == "dept" else "Location", "staff": "Staff", "avg_used": "Avg used",
            "avg_balance": "Avg left", "days_left": "Total days left", "high": f"{HIGH_BALANCE}+ days",
            "overdrawn": "Overdrawn", "uptake": "Uptake %"})
        paged_table(t.round(1), key=f"lv_sum_{col}", name_col=t.columns[0], download_name=f"leave_by_{col}")

elif page == "Balances":
    page_header("Balances", "How leave is spread across staff")
    c1, c2 = st.columns(2)
    with c1:
        with st.container(border=True):
            panel_title("Distribution of remaining balance")
            fig = go.Figure(go.Histogram(x=df["balance"], xbins=dict(size=1), marker_color=INK_2,
                                         hovertemplate="%{x} days left: %{y} staff<extra></extra>"))
            lo, hi = min(df["balance"].min(), -1), max(df["balance"].max(), HIGH_BALANCE + 1)
            fig.add_vrect(x0=lo - 0.5, x1=0, fillcolor=INK, opacity=0.08, line_width=0,
                          annotation_text="Overdrawn", annotation_position="top left")
            fig.add_vrect(x0=HIGH_BALANCE, x1=hi + 0.5, fillcolor=BRAND_BLUE, opacity=0.18, line_width=0,
                          annotation_text=f"{HIGH_BALANCE}+ days left", annotation_position="top right")
            style_fig(fig, height=340)
            fig.update_xaxes(title="Days left")
            fig.update_yaxes(title="Staff")
            plot(fig)
    with c2:
        with st.container(border=True):
            panel_title("Highest remaining balances", "The 12 people with the most days still to take.")
            top = df.nlargest(12, "balance").sort_values("balance")
            fig = go.Figure(go.Bar(
                y=top["display"] + "  (" + top["dept"] + ")", x=top["balance"], orientation="h",
                marker_color=GOLD, text=top["balance"].map(lambda v: f"{v:.1f} days"), textposition="outside",
                cliponaxis=False, hovertemplate="%{y}: %{x:.1f} days left<extra></extra>"))
            style_fig(fig, height=340)
            fig.update_layout(margin=dict(l=8, r=70, t=10, b=8))
            fig.update_xaxes(showgrid=True, gridcolor="#EDF0F4", title="Days left")
            fig.update_yaxes(showgrid=False, automargin=True, tickfont=dict(size=13))
            plot(fig)
    with st.container(border=True):
        panel_title("Balance bands by department", "Share of each department's staff in each band.")
        mix = (pd.crosstab(df["dept"], df["band"], normalize="index") * 100).reindex(columns=BANDS, fill_value=0)
        mix = mix.loc[df["dept"].value_counts().index]
        fig = go.Figure()
        for b in BANDS:
            fig.add_bar(y=mix.index, x=mix[b], orientation="h", name=b, marker_color=BAND_COLORS[b],
                        text=[f"{v:.0f}%" if v >= 8 else "" for v in mix[b]], textposition="inside",
                        insidetextanchor="middle",
                        textfont=dict(size=12, color="#FFFFFF" if BAND_COLORS[b] in (RISK, GOLD) else INK_2),
                        hovertemplate="%{y}: %{x:.0f}%<extra>" + b + "</extra>")
        style_fig(fig, height=max(320, 42 * len(mix) + 80), legend=True)
        fig.update_traces(textangle=0, constraintext="none")
        fig.update_layout(barmode="stack", bargap=0.25, uniformtext=dict(minsize=12, mode="show"))
        fig.update_yaxes(autorange="reversed", showgrid=False, automargin=True)
        plot(fig)

elif page == "Overdrawn & Unused":
    page_header("Overdrawn & unused", "People who need a conversation")
    show_cols = {"display": "Name", "emp_id": "ID", "dept": "Department", "location": "Location",
                 "used": "Used", "adjust": "Adjustments", "balance": "Days left"}
    c1, c2 = st.columns(2)
    with c1:
        with st.container(border=True):
            neg = df[df["balance"] < 0].sort_values("balance")
            panel_title(f"Overdrawn ({len(neg)})", "Took more leave than earned so far.")
            paged_table(neg[list(show_cols)].rename(columns=show_cols), key="lv_neg", name_col="Name",
                        download_name="leave_overdrawn")
    with c2:
        with st.container(border=True):
            zero = df[df["used"] == 0].sort_values("balance", ascending=False)
            panel_title(f"No leave taken ({len(zero)})", "A positive adjustment usually means a recent joiner.")
            paged_table(zero[list(show_cols)].rename(columns=show_cols), key="lv_zero", name_col="Name",
                        download_name="leave_none_taken")
    with st.container(border=True):
        high = df[df["balance"] >= HIGH_BALANCE].sort_values("balance", ascending=False)
        panel_title(f"Holding {HIGH_BALANCE}+ days ({len(high)})",
                    f"{days_left} days left in {as_of.year}: plan these leave dates now.")
        paged_table(high[list(show_cols)].rename(columns=show_cols), key="lv_high", name_col="Name",
                    download_name="leave_high_balances")

elif page == "Staff Explorer":
    page_header("Staff explorer", "Look up anyone's balance")
    q = st.text_input("Search name or ID")
    view = df
    if q:
        view = df[df["display"].str.contains(re.escape(q), case=False) | df["name"].str.contains(re.escape(q), case=False)
                  | df["emp_id"].astype(str).str.contains(re.escape(q))]
    with st.container(border=True):
        panel_title(f"{len(view)} staff")
        paged_table(
            view[["display", "emp_id", "dept", "location", "earned", "used", "adjust", "balance", "band"]].rename(
                columns={"display": "Name", "emp_id": "ID", "dept": "Department", "location": "Location",
                         "earned": "Earned so far", "used": "Used", "adjust": "Adjustments",
                         "balance": "Days left", "band": "Band"}).sort_values("Name"),
            key="lv_staff", name_col="Name", download_name="leave_balances")

elif page == "Findings & Recommendations":
    page_header("Findings & recommendations", "What HR should act on before year end")
    findings_grid(build_findings(df, as_of, days_left))
    st.caption(f"\"High\" means {HIGH_BALANCE}+ days left; change HIGH_BALANCE in core/leave_data.py "
               "to match the carry-over policy.")

footer(f"{src_name} · as of {as_of:%d %b %Y}")
