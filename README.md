# Inkomoko People Analytics

Streamlit app with two People & Culture dashboards behind one home screen:

| Dashboard | Input file | What it shows |
|---|---|---|
| **Professional Review 2026** | `Inkomoko Professional Review Report.xls` (HR export) | Quality of 70-20-10 development plans: measurable targets, themes, copy-pasted goals, coaching load |
| **Annual Leave Balances** | `timeoff_balances_details_<date>.csv` (HR system export) | Year-end leave backlog, overdrawn balances, uptake by department and office |

Open a dashboard from the home screen; use **← All dashboards** or **⇄** in the sidebar to switch.

## Data and privacy

The exports contain named staff data, so **no data file is stored in this repository** (`.gitignore`
blocks `.xls`, `.xlsx`, `.csv`). On Streamlit Cloud, upload the export in each dashboard's sidebar;
it stays in your browser session only. Running locally, the app also picks the files up from your
Downloads folder automatically.

Keep the GitHub repository **private** and share the deployed app only with invited viewers.

## Run locally

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Deploy on Streamlit Community Cloud

1. Push this folder to a **private** GitHub repository.
2. On https://share.streamlit.io choose **Create app → Deploy a public app from GitHub**, pick the
   repository and branch, and set **Main file path** to `streamlit_app.py`.
3. In the app's **Settings → Sharing**, keep it private and invite the HR viewers by email.

## Project layout

```
streamlit_app.py        entry point (navigation)
views/home.py           dashboard picker
views/review.py         Professional Review dashboard
views/leave.py          Annual Leave dashboard
core/theme.py           shared design system (colours, fonts, cards, charts)
core/review_data.py     review data loading and analysis
core/leave_data.py      leave data loading and analysis
core/source.py          upload / local file handling, navigation helpers
assets/                 Inkomoko logo
.streamlit/config.toml  theme and settings
```

Thresholds you may want to adjust: `MEAS_TARGET` and `SPAN_LIMIT` in `core/review_data.py`,
`HIGH_BALANCE` in `core/leave_data.py`.
