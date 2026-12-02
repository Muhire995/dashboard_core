"""Home: overview of both dashboards and the way into each one."""
import html
from datetime import date

import streamlit as st

from core import leave_data, review_data
from core.source import LEAVE_PAGE, REVIEW_PAGE, resolve
from core.theme import footer, logo_img, render_logo


def review_summary():
    cur = resolve("review", lambda: review_data.DEFAULT_FILE)
    if not cur:
        return None
    df = review_data.load(*cur)
    meas = df[[f"meas_{t}" for _, t in review_data.PILLARS.values()]].to_numpy().mean() * 100
    dups = review_data.duplicate_groups(df)
    span = df.groupby("supervisor").size()
    return dict(
        stats=[(f"{len(df)}", "staff reviewed"), (f"{meas:.0f}%", "targets measurable"),
               (f"{len(dups)}", "goals copied word for word")],
        findings=review_data.build_findings(df, dups, span)[:3],
        glance=(f"{meas:.0f}%", "development targets measurable"),
        source=cur[0],
    )


def leave_summary():
    cur = resolve("leave", leave_data.newest_export)
    if not cur:
        return None
    df = leave_data.load(*cur)
    as_of = leave_data.as_of_from_name(cur[0])
    days_left = (date(as_of.year, 12, 31) - as_of).days
    high = int((df["balance"] >= leave_data.HIGH_BALANCE).sum())
    return dict(
        stats=[(f"{len(df)}", "staff"), (f"{df['balance'].sum():,.0f}", "leave days untaken"),
               (f"{high}", f"staff with {leave_data.HIGH_BALANCE}+ days left")],
        findings=leave_data.build_findings(df, as_of, days_left)[:3],
        glance=(f"{df['balance'].sum():,.0f}", f"leave days untaken at {as_of:%d %b}"),
        staff=len(df),
        source=cur[0],
    )


def card(title, desc, summary):
    status = f"Data: {html.escape(summary['source'])}" if summary else "No data loaded"
    if summary:
        body = "".join(f'<div class="dash-stat"><div class="dash-stat-v">{v}</div>'
                       f'<div class="dash-stat-l">{lbl}</div></div>' for v, lbl in summary["stats"])
        body = f'<div class="dash-stats">{body}</div>'
    else:
        body = '<div class="dash-stats"><div class="dash-empty">Open the dashboard and upload the export.</div></div>'
    st.markdown(
        f'<div class="dash-card"><div class="dash-head"><div class="dash-title">{title}</div>'
        f'<div class="dash-status">{status}</div></div><div class="dash-desc">{desc}</div>{body}</div>',
        unsafe_allow_html=True,
    )


def main_findings(summary):
    if not summary:
        return
    items = "".join(f"<li>{html.escape(f)}</li>" for f, _, _ in summary["findings"])
    st.markdown(f'<div class="section-label">Main findings</div><ol class="plain-list">{items}</ol>',
                unsafe_allow_html=True)


review = review_summary()
leave = leave_summary()

with st.sidebar:
    render_logo()
    st.markdown('<div class="sb-eyebrow" style="margin-top:0.8rem">People &amp; Culture</div>'
                '<div class="sb-title">People Analytics</div>', unsafe_allow_html=True)
    st.markdown('<div class="sb-eyebrow sb-nav-label">Dashboards</div>', unsafe_allow_html=True)
    if st.button("Professional Review 2026", key="side_review"):
        st.switch_page(REVIEW_PAGE)
    if st.button("Annual Leave Balances", key="side_leave"):
        st.switch_page(LEAVE_PAGE)
    st.markdown('<div class="sb-foot">Data files are read in your session only and are not stored by this '
                'app.</div>', unsafe_allow_html=True)

glance = []
if leave:
    glance.append((f"{leave['staff']}", "staff"))
if review:
    glance.append(review["glance"])
if leave:
    glance.append(leave["glance"])
glance_html = "".join(f'<div class="glance"><div class="glance-v">{v}</div><div class="glance-l">{lbl}</div></div>'
                      for v, lbl in glance)
st.markdown(
    f'<div class="hero home-hero"><div class="home-hero-text"><div style="margin-bottom:1.1rem">{logo_img(120)}</div>'
    '<div class="hero-eyebrow">Inkomoko Rwanda, People &amp; Culture</div>'
    '<div class="hero-title">People Analytics</div>'
    '<div class="hero-sub">Development plan quality and annual leave, with findings and recommended actions '
    'for HR.</div></div>'
    f'<div class="home-glance">{glance_html}</div></div>',
    unsafe_allow_html=True,
)

left, right = st.columns(2, gap="large")
with left:
    card("Professional Review 2026",
         "How measurable and personal the 70-20-10 development plans are: plan quality, development themes, "
         "goals copied between plans and supervisors' coaching load.",
         review)
    if st.button("Open Professional Review", type="primary", key="open_review"):
        st.switch_page(REVIEW_PAGE)
    main_findings(review)
with right:
    card("Annual Leave Balances",
         "Who is taking leave and who is not: the year-end backlog, overdrawn balances and leave uptake by "
         "department and field office.",
         leave)
    if st.button("Open Annual Leave", type="primary", key="open_leave"):
        st.switch_page(LEAVE_PAGE)
    main_findings(leave)

st.markdown(
    '<div class="note-card">Each dashboard reads its own HR export, uploaded from the sidebar: the Professional '
    'Review report (.xls) and the time-off balances export (.csv). Use <b>All dashboards</b> in the sidebar to come '
    'back here. Measurable targets and development themes are detected from keywords, so treat them as a first '
    'screen rather than a final judgement.</div>',
    unsafe_allow_html=True,
)
footer()
