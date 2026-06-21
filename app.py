import pandas as pd
import streamlit as st
import plotly.express as px

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------

st.set_page_config(
    page_title="Company Funnel Dashboard",
    layout="wide"
)

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

@st.cache_data
def load_data():

    companies = pd.read_csv(
        "data/companies.csv"
    )

    postings = pd.read_csv(
        "data/postings.csv",
        low_memory=False
    )

    skills = pd.read_csv(
        "data/job_skills.csv"
    )

    return companies, postings, skills

companies, postings, skills = load_data()

# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.header("Search & Discovery Filters")

company_filter = st.sidebar.selectbox(
    "Company",
    ["All"] +
    sorted(
        postings["company_name"]
        .dropna()
        .unique()
        .tolist()
    )
)

work_filter = st.sidebar.selectbox(
    "Work Type",
    ["All"] +
    sorted(
        postings["work_type"]
        .dropna()
        .unique()
        .tolist()
    )
)

experience_filter = st.sidebar.selectbox(
    "Experience Level",
    ["All"] +
    sorted(
        postings["formatted_experience_level"]
        .dropna()
        .unique()
        .tolist()
    )
)

# --------------------------------------------------
# APPLY FILTERS
# --------------------------------------------------

filtered_df = postings.copy()

if company_filter != "All":
    filtered_df = filtered_df[
        filtered_df["company_name"] == company_filter
    ]

if work_filter != "All":
    filtered_df = filtered_df[
        filtered_df["work_type"] == work_filter
    ]

if experience_filter != "All":
    filtered_df = filtered_df[
        filtered_df["formatted_experience_level"]
        == experience_filter
    ]

# --------------------------------------------------
# KPI METRICS
# --------------------------------------------------

total_companies = filtered_df["company_id"].nunique()

total_jobs = len(filtered_df)

total_views = (
    filtered_df["views"]
    .fillna(0)
    .sum()
)

total_applications = (
    filtered_df["applies"]
    .fillna(0)
    .sum()
)

qualified_candidates = int(
    total_applications * 0.40
)

shortlisted_candidates = int(
    qualified_candidates * 0.25
)

# --------------------------------------------------
# TITLE
# --------------------------------------------------

st.title("📊 Company Funnel Dashboard")

st.markdown(
    "Real-time analytics built using LinkedIn Job Postings Dataset"
)

# --------------------------------------------------
# KPI CARDS
# --------------------------------------------------

c1, c2, c3 = st.columns(3)

c1.metric(
    "Companies",
    f"{total_companies:,}"
)

c2.metric(
    "Jobs Posted",
    f"{total_jobs:,}"
)

c3.metric(
    "Job Views",
    f"{int(total_views):,}"
)

c4, c5, c6 = st.columns(3)

c4.metric(
    "Applications",
    f"{int(total_applications):,}"
)

c5.metric(
    "Qualified Candidates",
    f"{qualified_candidates:,}"
)

c6.metric(
    "Shortlisted Candidates",
    f"{shortlisted_candidates:,}"
)

# --------------------------------------------------
# RECRUITMENT FUNNEL
# --------------------------------------------------

st.subheader("Recruitment Funnel")

funnel_df = pd.DataFrame({
    "Stage": [
        "Applications",
        "Qualified",
        "Shortlisted"
    ],
    "Count": [
        total_applications,
        qualified_candidates,
        shortlisted_candidates
    ]
})

fig_funnel = px.funnel(
    funnel_df,
    x="Count",
    y="Stage"
)

st.plotly_chart(
    fig_funnel,
    use_container_width=True
)

# --------------------------------------------------
# TOP COMPANIES TABLE
# --------------------------------------------------

st.subheader("Top Companies by Jobs Posted")

top_companies = (
    filtered_df
    .groupby("company_name")
    .size()
    .reset_index(name="Jobs Posted")
    .sort_values(
        "Jobs Posted",
        ascending=False
    )
    .head(10)
)

st.dataframe(
    top_companies,
    use_container_width=True
)

# --------------------------------------------------
# TOP COMPANIES CHART
# --------------------------------------------------

st.subheader("Top Hiring Companies")

fig_company = px.bar(
    top_companies,
    x="company_name",
    y="Jobs Posted"
)

st.plotly_chart(
    fig_company,
    use_container_width=True
)

# --------------------------------------------------
# SALARY ANALYSIS
# --------------------------------------------------

st.subheader("Salary Distribution")

salary_df = filtered_df[
    (filtered_df["max_salary"].notna()) &
    (filtered_df["max_salary"] > 1000) &
    (filtered_df["max_salary"] < 500000)
]


if len(salary_df) > 0:

    fig_salary = px.histogram(
    salary_df,
    x="max_salary",
    nbins=40,
    title="Salary Distribution (Filtered)"
)

    st.plotly_chart(
        fig_salary,
        use_container_width=True
    )

# --------------------------------------------------
# SKILLS ANALYSIS
# --------------------------------------------------

st.subheader("Most Requested Skills")

if "skill_abr" in skills.columns:

    top_skills = (
        skills["skill_abr"]
        .value_counts()
        .head(10)
        .reset_index()
    )

    top_skills.columns = [
        "Skill",
        "Count"
    ]

    fig_skills = px.bar(
        top_skills,
        x="Skill",
        y="Count"
    )

    st.plotly_chart(
        fig_skills,
        use_container_width=True
    )

# --------------------------------------------------
# DATA QUALITY CHECKS
# --------------------------------------------------

st.subheader("Data Quality Checks")

null_values = postings.isnull().sum().sum()

duplicate_rows = postings.duplicated().sum()

dq_df = pd.DataFrame({
    "Metric": [
        "Null Values",
        "Duplicate Rows",
        "Total Records"
    ],
    "Value": [
        int(null_values),
        int(duplicate_rows),
        len(postings)
    ]
})

st.dataframe(
    dq_df,
    use_container_width=True
)

# --------------------------------------------------
# BUSINESS INSIGHTS
# --------------------------------------------------

st.subheader("Business Insights")

avg_applications = round(
    total_applications / total_jobs,
    2
) if total_jobs > 0 else 0

st.write(
    f"• Active Companies: {total_companies:,}"
)

st.write(
    f"• Total Job Postings: {total_jobs:,}"
)

st.write(
    f"• Average Applications per Job: {avg_applications}"
)

st.write(
    f"• Qualification Rate Assumption: 40%"
)

st.write(
    f"• Shortlisting Rate Assumption: 25%"
)

st.write(
    f"• Total Job Views Recorded: {int(total_views):,}"
)