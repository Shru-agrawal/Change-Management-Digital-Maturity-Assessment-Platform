import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import database
from maturity_model import DIMENSIONS, calculate_scores, generate_roadmap

st.set_page_config(
    page_title="Change Management Digital Maturity Platform",
    layout="wide",
)

# Initialize SQLite database and seed baseline simulated records
database.init_db()

# ---------------------------------------------------------
# SIDEBAR: POWER BI / TABLEAU DATA EXPORT
# ---------------------------------------------------------
with st.sidebar:
    st.header("BI & Reporting Export")
    st.caption("Download clean datasets for Power BI or Tableau.")

    latest_export_df = database.fetch_latest_by_department()
    history_export_df = database.fetch_all_assessments()

    if not latest_export_df.empty:
        st.download_button(
            label="Download Latest Dept Scores (CSV)",
            data=latest_export_df.to_csv(index=False).encode("utf-8"),
            file_name="latest_department_maturity.csv",
            mime="text/csv",
            use_container_width=True,
        )

    if not history_export_df.empty:
        st.download_button(
            label="Download Full Audit History (CSV)",
            data=history_export_df.to_csv(index=False).encode("utf-8"),
            file_name="full_assessment_history.csv",
            mime="text/csv",
            use_container_width=True,
        )

st.title("Change Management Digital Maturity Assessment Platform")
st.caption("Evaluate organizational readiness across People, Process, and Technology.")

tab_survey, tab_dashboard = st.tabs(
    ["1. Department Assessment Survey", "2. Heatmap, Radar & Roadmap"]
)

# ---------------------------------------------------------
# TAB 1: ASSESSMENT SURVEY
# ---------------------------------------------------------
with tab_survey:
    st.subheader("Submit a New Department Assessment")

    with st.form("maturity_survey_form"):
        col_meta1, col_meta2 = st.columns(2)
        with col_meta1:
            dept_choice = st.selectbox(
                "Department",
                [
                    "Human Resources",
                    "Finance",
                    "Operations",
                    "IT & Engineering",
                    "Sales & Marketing",
                    "Customer Support",
                    "Product Management",
                ],
            )
        with col_meta2:
            assessor_name = st.text_input(
                "Assessor Name / Role (Optional)",
                placeholder="e.g., Change Lead - Operations",
            )

        st.markdown("---")
        st.markdown(
            "**Rating Scale:** `1` = Initial / Ad-hoc | `2` = Developing | `3` = Defined | `4` = Managed | `5` = Optimizing"
        )

        responses = {}
        for dimension, meta in DIMENSIONS.items():
            st.markdown(f"### {dimension} (Weight: {int(meta['weight'] * 100)}%)")
            dim_scores = []
            for idx, question in enumerate(meta["questions"], start=1):
                score = st.slider(
                    label=f"{idx}. {question}",
                    min_value=1,
                    max_value=5,
                    value=3,
                    key=f"{dimension}_{idx}",
                )
                dim_scores.append(score)
            responses[dimension] = dim_scores

        submitted = st.form_submit_button("Calculate & Save Assessment", type="primary")

    if submitted:
        result = calculate_scores(responses)
        database.save_assessment(dept_choice, assessor_name, result)

        st.success(
            f"Saved **{dept_choice}** assessment — Overall Score: **{result['overall_score']} / 5.0** ({result['maturity_level']})"
        )

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("People Score", f"{result['people_score']} / 5.0")
        m2.metric("Process Score", f"{result['process_score']} / 5.0")
        m3.metric("Technology Score", f"{result['technology_score']} / 5.0")
        m4.metric("Maturity Stage", result["maturity_level"])

        st.markdown("#### Immediate Action Preview")
        for step in generate_roadmap(result):
            with st.expander(
                f"Priority {step['priority']}: {step['pillar']} ({step['current_score']}/5.0) — {step['horizon']}",
                expanded=(step["priority"] == 1),
            ):
                for action in step["actions"]:
                    st.markdown(f"- {action}")

# ---------------------------------------------------------
# TAB 2: HEATMAP, RADAR DASHBOARD & ROADMAP ENGINE
# ---------------------------------------------------------
with tab_dashboard:
    latest_df = database.fetch_latest_by_department()

    if latest_df.empty:
        st.warning("No assessment data found. Submit a survey in Tab 1 first.")
    else:
        # 1. Organization-Wide KPI Summary
        st.subheader("Organization-Wide Digital Maturity Overview")
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Org Overall Avg", f"{latest_df['overall_score'].mean():.2f} / 5.0")
        k2.metric("Org People Avg", f"{latest_df['people_score'].mean():.2f} / 5.0")
        k3.metric("Org Process Avg", f"{latest_df['process_score'].mean():.2f} / 5.0")
        k4.metric("Org Tech Avg", f"{latest_df['technology_score'].mean():.2f} / 5.0")

        st.markdown("---")

        # 2. Cross-Department Heatmap & Department Radar Chart
        col_left, col_right = st.columns([1.2, 1])

        with col_left:
            st.markdown("#### Cross-Department Maturity Heatmap")
            heatmap_data = latest_df.set_index("department")[
                ["people_score", "process_score", "technology_score", "overall_score"]
            ]
            heatmap_data.columns = ["People", "Process", "Technology", "Overall"]

            fig_heat = px.imshow(
                heatmap_data,
                text_auto=".2f",
                aspect="auto",
                color_continuous_scale="RdYlGn",
                zmin=1.0,
                zmax=5.0,
                labels=dict(x="Dimension", y="Department", color="Score"),
            )
            fig_heat.update_layout(height=400, margin=dict(l=10, r=10, t=30, b=10))
            st.plotly_chart(fig_heat, use_container_width=True)

        with col_right:
            st.markdown("#### Department Pillar Radar vs. Org Average")
            selected_dept = st.selectbox(
                "Inspect Department Profile",
                latest_df["department"].tolist(),
                key="radar_dept_select",
            )

            dept_row = latest_df[latest_df["department"] == selected_dept].iloc[0]
            categories = ["People", "Process", "Technology", "People"]

            dept_vals = [
                dept_row["people_score"],
                dept_row["process_score"],
                dept_row["technology_score"],
                dept_row["people_score"],
            ]
            org_vals = [
                latest_df["people_score"].mean(),
                latest_df["process_score"].mean(),
                latest_df["technology_score"].mean(),
                latest_df["people_score"].mean(),
            ]

            fig_radar = go.Figure()
            fig_radar.add_trace(
                go.Scatterpolar(
                    r=dept_vals,
                    theta=categories,
                    fill="toself",
                    name=selected_dept,
                )
            )
            fig_radar.add_trace(
                go.Scatterpolar(
                    r=org_vals,
                    theta=categories,
                    fill="toself",
                    name="Org Average",
                    opacity=0.5,
                )
            )
            fig_radar.update_layout(
                polar=dict(radialaxis=dict(visible=True, range=[0, 5])),
                showlegend=True,
                height=350,
                margin=dict(l=30, r=30, t=30, b=20),
            )
            st.plotly_chart(fig_radar, use_container_width=True)

        st.markdown("---")

        # 3. Strategic Roadmap Recommendation Engine
        st.subheader(f"Transformation Roadmap for {selected_dept}")
        st.caption(
            f"Current Maturity Stage: **{dept_row['maturity_level']}** "
            f"(Overall Score: **{dept_row['overall_score']} / 5.0**) — "
            f"Last assessed by *{dept_row['assessor_name']}* on {dept_row['submitted_at']}"
        )

        dept_scores = {
            "people_score": dept_row["people_score"],
            "process_score": dept_row["process_score"],
            "technology_score": dept_row["technology_score"],
        }
        roadmap_steps = generate_roadmap(dept_scores)

        r_cols = st.columns(3)
        for idx, step in enumerate(roadmap_steps):
            with r_cols[idx]:
                st.markdown(f"##### Priority {step['priority']}: {step['pillar']}")
                st.markdown(f"**Score:** `{step['current_score']} / 5.0` | **Timeline:** {step['horizon']}")
                for action in step["actions"]:
                    st.markdown(f"- {action}")

        st.markdown("---")

        # 4. Full Assessment History Table
        with st.expander("View All Historical Submissions"):
            all_df = database.fetch_all_assessments()
            st.dataframe(all_df, use_container_width=True)