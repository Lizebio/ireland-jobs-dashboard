# Ireland Jobs Market Dashboard 🇮🇪

An interactive Streamlit dashboard analysing the Irish job market — salary distributions by sector, most in-demand skills, location breakdown and posting trends. Built as a data analyst living and working in Dublin.

**[→ Live Demo](https://ireland-jobs-dashboard.streamlit.app)** · **Stack:** Python · Streamlit · Plotly

---

## Why I built this

I'm job-hunting in Dublin and wanted to understand the market data properly — not just read articles about it. What are the top sectors? What skills appear most in job postings? Does location still matter now that hybrid is everywhere? I built this to answer those questions with actual data, and to demonstrate that I can deliver a complete data product quickly.

---

## Features

- **KPI strip** — total postings, median salary, average salary, top sector, top location
- **Salary by sector** — horizontal bar chart, hover shows mean and count
- **Location breakdown** — donut chart with city split
- **Salary distribution** — histogram split by work type (on-site / hybrid / remote)
- **Work type & contract** — sunburst showing the mix
- **Top 20 skills** — ranked by frequency across all job postings
- **Salary by experience** — box plot showing range per experience level
- **Posting volume over time** — weekly area chart
- **Full data table** — sortable, filterable inline

All charts update live when you change the sidebar filters (sector, location, experience, work type, salary range).

---

## Run Locally

```bash
git clone https://github.com/Lizebio/ireland-jobs-dashboard
cd ireland-jobs-dashboard

pip install -r requirements.txt

# Generate the dataset (already included, but run to refresh)
python data/generate_jobs.py

# Launch the app
streamlit run app/dashboard.py
```

Opens at `http://localhost:8501`

---

## Deploy to Streamlit Cloud (Free)

1. Fork this repo to your GitHub account
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Click **New app** → select this repo → set **Main file path** to `app/dashboard.py`
4. Click **Deploy** — live in ~2 minutes

---

## Data

Synthetic dataset of 2,000 job postings modelled on:
- Irish salary benchmarks (LinkedIn Salary Insights 2024, IrishJobs Salary Guide)
- CSO employment statistics by sector
- Typical skill requirements per sector

Fields: role, company, sector, location, salary, experience level, work type, contract type, skills, posted date.

---

## Key Findings

- **Technology and Finance** pay the highest median salaries in Ireland (€75k+)
- **Dublin accounts for ~55% of postings** — but Remote/Hybrid options are growing (58% combined)
- **SQL, Python and Excel** appear most frequently across all sectors — true generalist skills
- **Hybrid is now the default** — 50% of postings, up from <20% pre-2021
- **5-8 years experience** commands a significant premium over 3-5 years — the mid-senior jump

---

## Design Decision

**Why Streamlit over a static Chart.js dashboard?**  
Streamlit gives true interactivity with Python — the filters actually re-aggregate data on the fly, not just show/hide pre-rendered charts. It also lets me use Plotly (richer than Chart.js for multi-dimensional data like box plots and sunbursts). The trade-off is it requires a server — which Streamlit Cloud provides for free from GitHub.

---

*Built by [Lizebio Junior](https://lizebio.github.io/Portfolio-Lizebio/) · Dublin, Ireland*
