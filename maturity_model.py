DIMENSIONS = {
    "People": {
        "weight": 0.35,
        "questions": [
            "Leaders actively champion digital change and communicate a clear vision.",
            "Employees receive regular upskilling and change-readiness support.",
            "Cross-functional teams collaborate openly without resistance to new tools.",
        ],
    },
    "Process": {
        "weight": 0.35,
        "questions": [
            "Change management workflows and impact assessments are standardized.",
            "Feedback loops measure adoption and workflow bottlenecks after rollouts.",
            "Governance and risk controls adapt smoothly to iterative changes.",
        ],
    },
    "Technology": {
        "weight": 0.30,
        "questions": [
            "Core platforms integrate cleanly with minimal manual data re-entry.",
            "Automation and analytics track real-time operational performance.",
            "Security, access, and cloud tooling scale reliably during transitions.",
        ],
    },
}

MATURITY_BANDS = [
    (1.0, 1.8, "Initial"),
    (1.8, 2.6, "Ad-hoc"),
    (2.6, 3.4, "Developing"),
    (3.4, 4.2, "Defined"),
    (4.2, 5.1, "Optimizing"),
]

RECOMMENDATIONS = {
    "People": [
        "Run change-champion networks and sponsor alignment workshops before rollouts.",
        "Pair new tool launches with role-specific micro-training and office hours.",
        "Track adoption sentiment early so resistance is addressed before go-live.",
    ],
    "Process": [
        "Standardize a lightweight change-impact checklist for every initiative.",
        "Define clear handoffs, owners, and post-launch review gates.",
        "Retire redundant manual approvals that slow down adoption.",
    ],
    "Technology": [
        "Prioritize API/data integration to remove duplicate spreadsheets and exports.",
        "Automate repetitive status and reporting tasks with clear telemetry.",
        "Standardize permissions, sandbox testing, and rollout rollback plans.",
    ],
}


def get_maturity_label(score: float) -> str:
    for low, high, label in MATURITY_BANDS:
        if low <= score < high:
            return label
    return "Optimizing" if score >= 4.2 else "Initial"


def calculate_scores(responses: dict[str, list[int]]) -> dict:
    """
    responses: mapping of dimension name -> list of 1..5 ratings
    """
    pillar_averages = {}
    weighted_sum = 0.0
    total_weight = 0.0

    for dim, meta in DIMENSIONS.items():
        scores = responses.get(dim, [])
        avg = round(sum(scores) / len(scores), 2) if scores else 1.0
        pillar_averages[dim] = avg
        weighted_sum += avg * meta["weight"]
        total_weight += meta["weight"]

    overall_score = round(weighted_sum / total_weight, 2) if total_weight else 1.0
    maturity_level = get_maturity_label(overall_score)

    return {
        "people_score": pillar_averages["People"],
        "process_score": pillar_averages["Process"],
        "technology_score": pillar_averages["Technology"],
        "overall_score": overall_score,
        "maturity_level": maturity_level,
    }


def generate_roadmap(scores: dict) -> list[dict]:
    """
    Returns prioritized roadmap actions sorted from lowest-scoring pillar upward.
    """
    ranked = sorted(
        [
            ("People", scores["people_score"]),
            ("Process", scores["process_score"]),
            ("Technology", scores["technology_score"]),
        ],
        key=lambda item: item[1],
    )

    roadmap = []
    for priority, (pillar, val) in enumerate(ranked, start=1):
        if val < 2.5:
            horizon = "Immediate (0–30 Days)"
        elif val < 3.5:
            horizon = "Near-Term (30–90 Days)"
        else:
            horizon = "Continuous Improvement (90–180 Days)"

        roadmap.append(
            {
                "priority": priority,
                "pillar": pillar,
                "current_score": val,
                "horizon": horizon,
                "actions": RECOMMENDATIONS[pillar],
            }
        )
    return roadmap