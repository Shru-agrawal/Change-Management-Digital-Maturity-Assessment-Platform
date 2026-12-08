# Change Management Digital Maturity Assessment Platform

**Area:** Change Management & Strategy  
**Reference Inspiration:** [IBM Digital Maturity Model](https://github.com/IBM/digital-maturity-model)

## Overview

Organizations frequently invest in new digital tools and workflows only to face slow adoption, process bottlenecks, or uneven readiness across teams. The **Change Management Digital Maturity Assessment Platform** helps evaluate how digitally mature each department is across three core dimensions—**People**, **Process**, and **Technology**—and turns those ratings into visual diagnostics and a prioritized improvement roadmap.

## Maturity Framework & Scoring

Departments are rated on a **1 to 5 maturity scale**:
- **1 — Initial / Ad-hoc:** Informal or inconsistent practices with little standardization.
- **2 — Developing:** Early initiatives exist, but execution varies across tasks or individuals.
- **3 — Defined:** Standard workflows, expectations, or guidelines are established.
- **4 — Managed:** Performance and adoption are actively measured and tracked.
- **5 — Optimizing:** Continuous improvement driven by feedback, automation, and metrics.

Each assessment calculates a weighted score across three pillars:
- **People (35% weight):** Change leadership, upskilling and change-readiness support, and cross-functional collaboration without resistance to new tools.
- **Process (35% weight):** Standardized change workflows and impact assessments, post-rollout feedback loops, and adaptable governance and risk controls.
- **Technology (30% weight):** Clean system integration with minimal manual data re-entry, real-time operational automation/analytics, and scalable cloud/security tooling.

## Key Features & Deliverables

- **Department Assessment Survey:** Interactive slider-based evaluation by department and optional assessor name/role, calculating weighted scores, assigning a maturity stage, and displaying an **Immediate Action Preview** upon saving.
- **Organization-Wide Analytics Dashboard:** Summarizes overall and pillar-level averages alongside a **Cross-Department Maturity Heatmap** and a **Department Pillar Radar vs. Org Average** comparison chart.
- **Transformation Roadmap Engine:** Prioritizes improvement areas and maps recommended actions across **Near-Term (30–90 Days)** and **Continuous Improvement (90–180 Days)** horizons.
- **Audit History & BI Export:** Tracks historical submissions over time and provides one-click **CSV** exports (*Latest Dept Scores* and *Full Audit History*) for external reporting in **Power BI** or **Tableau**.

## Tech Stack

- **Language & App Framework:** Python, Streamlit / Flask
- **Data & Storage:** Survey / simulated department scores, SQLite / Firebase, CSV exports
- **Analytics & Visualization:** Interactive heatmaps, radar charts, and Power BI / Tableau compatibility
