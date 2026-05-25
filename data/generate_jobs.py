"""
generate_jobs.py — Synthetic Irish Job Market Dataset
======================================================
Generates realistic job posting data for the Irish market.
Distributions based on LinkedIn/IrishJobs salary guides 2024
and CSO employment statistics by sector.

Output: data/jobs.csv (~2,000 rows)
"""

import pandas as pd
import numpy as np
import random
from datetime import date, timedelta

np.random.seed(42)
random.seed(42)

N = 2000

SECTORS = {
    "Technology":       (0.22, 75000, 25000),   # weight, avg_salary, std
    "Finance":          (0.14, 68000, 20000),
    "Pharma/MedTech":   (0.12, 62000, 18000),
    "Data & Analytics": (0.10, 65000, 22000),
    "Marketing":        (0.08, 50000, 15000),
    "Healthcare":       (0.08, 55000, 16000),
    "Operations":       (0.07, 45000, 12000),
    "Sales":            (0.07, 48000, 18000),
    "Engineering":      (0.07, 70000, 20000),
    "HR & Recruitment": (0.05, 44000, 12000),
}

ROLES = {
    "Technology":       ["Software Engineer","Frontend Developer","Backend Developer",
                         "DevOps Engineer","Cloud Architect","QA Engineer","Product Manager"],
    "Finance":          ["Financial Analyst","Accountant","Risk Analyst",
                         "Compliance Officer","Fund Accountant","Treasury Analyst"],
    "Pharma/MedTech":   ["Regulatory Affairs Specialist","Quality Engineer",
                         "Validation Engineer","Clinical Data Manager","R&D Scientist"],
    "Data & Analytics": ["Data Analyst","BI Developer","Data Engineer","MIS Analyst",
                         "Business Analyst","Data Scientist","SQL Developer"],
    "Marketing":        ["Digital Marketing Manager","SEO Specialist","Content Strategist",
                         "Marketing Analyst","Brand Manager"],
    "Healthcare":       ["Nurse","Physiotherapist","Healthcare Assistant","Radiographer"],
    "Operations":       ["Operations Manager","Supply Chain Analyst","Logistics Coordinator",
                         "Project Manager","Process Analyst"],
    "Sales":            ["Account Executive","Sales Manager","Business Development Manager",
                         "Inside Sales Rep"],
    "Engineering":      ["Mechanical Engineer","Electrical Engineer","Civil Engineer",
                         "Structural Engineer","Systems Engineer"],
    "HR & Recruitment": ["HR Business Partner","Talent Acquisition Specialist",
                         "People Analyst","HR Generalist"],
}

COMPANIES = [
    "Google","Meta","Microsoft","Amazon","Apple","LinkedIn","Stripe","HubSpot",
    "Accenture","Deloitte","PwC","KPMG","EY","Bank of Ireland","AIB","Zurich",
    "AstraZeneca","Pfizer","MSD","Boston Scientific","Medtronic","Abbott",
    "Salesforce","Oracle","SAP","IBM","Dell","Intel","Vodafone","Ericsson",
    "Diageo","Kerry Group","CRH","Ryanair","AIB Merchant Services","Dun & Bradstreet",
    "Version 1","Workhuman","Intercom","Fexco",
]

LOCATIONS = {
    "Dublin":    0.55,
    "Cork":      0.15,
    "Galway":    0.10,
    "Limerick":  0.07,
    "Remote":    0.08,
    "Waterford": 0.05,
}

EXPERIENCE = ["0-1 years","1-3 years","3-5 years","5-8 years","8+ years"]
EXP_WEIGHTS = [0.10, 0.25, 0.30, 0.25, 0.10]

WORK_TYPE = ["On-site","Hybrid","Remote"]
WORK_WEIGHTS = [0.30, 0.50, 0.20]

CONTRACT = ["Permanent","Contract","Fixed-term"]
CONTRACT_W = [0.70, 0.20, 0.10]

SKILLS_POOL = {
    "Technology":       ["Python","JavaScript","TypeScript","React","AWS","Azure","Docker",
                         "Kubernetes","CI/CD","REST API","SQL","NoSQL","Git"],
    "Finance":          ["Excel","SQL","Power BI","Bloomberg","Financial Modelling",
                         "IFRS","SAP","Python","Tableau"],
    "Data & Analytics": ["SQL","Power BI","Python","pandas","Excel","Tableau","SSIS",
                         "ETL","Azure","DAX","R","Jupyter","Looker"],
    "Pharma/MedTech":   ["GMP","GDP","FDA","EMA","Validation","LIMS","SAP","Six Sigma"],
    "Marketing":        ["Google Analytics","SEO","HubSpot","Salesforce","Meta Ads",
                         "Excel","SQL","Tableau"],
    "Healthcare":       ["NMBI","Patient Care","EHR","Clinical Research"],
    "Operations":       ["SQL","Excel","Power BI","SAP","Lean","Six Sigma","Project Management"],
    "Sales":            ["Salesforce","HubSpot","CRM","Negotiation","SQL","Excel"],
    "Engineering":      ["AutoCAD","SolidWorks","MATLAB","Python","BIM","Revit"],
    "HR & Recruitment": ["Workday","SAP SuccessFactors","Excel","HR Analytics","HRBP"],
}

# ── Generate records ──────────────────────────────────────────────────────
sector_names  = list(SECTORS.keys())
sector_weights = [v[0] for v in SECTORS.values()]

records = []
for i in range(N):
    sector = np.random.choice(sector_names, p=sector_weights)
    _, base_sal, sal_std = SECTORS[sector]

    role     = random.choice(ROLES[sector])
    company  = random.choice(COMPANIES)
    location = np.random.choice(list(LOCATIONS.keys()), p=list(LOCATIONS.values()))
    exp      = np.random.choice(EXPERIENCE, p=EXP_WEIGHTS)

    # Salary — experience modifier
    exp_mult = {"0-1 years":0.75,"1-3 years":0.90,"3-5 years":1.0,
                "5-8 years":1.15,"8+ years":1.30}[exp]
    salary = max(25000, int(np.random.normal(base_sal * exp_mult, sal_std)))
    # Round to nearest 2500 (realistic job posting behaviour)
    salary = round(salary / 2500) * 2500

    work_type = np.random.choice(WORK_TYPE, p=WORK_WEIGHTS)
    contract  = np.random.choice(CONTRACT, p=CONTRACT_W)

    # Skills — 3-6 relevant skills for the sector
    pool  = SKILLS_POOL.get(sector, SKILLS_POOL["Technology"])
    n_skills = random.randint(3, min(6, len(pool)))
    skills = ", ".join(random.sample(pool, n_skills))

    # Posted date — last 6 months
    posted = date.today() - timedelta(days=random.randint(1, 180))

    records.append({
        "job_id":      f"JOB{i+1:04d}",
        "role":        role,
        "company":     company,
        "sector":      sector,
        "location":    location,
        "salary_eur":  salary,
        "experience":  exp,
        "work_type":   work_type,
        "contract":    contract,
        "skills":      skills,
        "posted_date": posted.isoformat(),
    })

df = pd.DataFrame(records)
df.to_csv("data/jobs.csv", index=False)
print(f"Generated {len(df)} job postings -> data/jobs.csv")
print(df.groupby("sector")["salary_eur"].mean().round(0).sort_values(ascending=False))
