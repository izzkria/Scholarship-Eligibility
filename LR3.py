# app.py
import json
from typing import List, Dict, Any, Tuple
import operator
import streamlit as st

# ============================================================
# 1) Minimal Rule Engine — Scholarship Eligibility
# ============================================================

OPS = {
    "==": operator.eq,
    "!=": operator.ne,
    ">": operator.gt,
    ">=": operator.ge,
    "<": operator.lt,
    "<=": operator.le,
}

# ============================================================
# Default Rules (Your EXACT scholarship rules)
# ============================================================

DEFAULT_RULES: List[Dict[str, Any]] = [
    {
        "name": "Top merit candidate",
        "priority": 100,
        "conditions": [
            ["cgpa", ">=", 3.7],
            ["co_curricular_score", ">=", 80],
            ["family_income", "<=", 8000],
            ["disciplinary_actions", "==", 0],
        ],
        "action": {
            "decision": "AWARD_FULL",
            "reason": "Excellent academic & co-curricular performance, low income, clean record",
        },
    },
    {
        "name": "Good candidate - partial scholarship",
        "priority": 80,
        "conditions": [
            ["cgpa", ">=", 3.3],
            ["co_curricular_score", ">=", 60],
            ["family_income", "<=", 12000],
            ["disciplinary_actions", "<=", 1],
        ],
        "action": {
            "decision": "AWARD_PARTIAL",
            "reason": "Good academic performance, involvement, and acceptable income level",
        },
    },
    {
        "name": "Need-based review",
        "priority": 70,
        "conditions": [
            ["cgpa", ">=", 2.5],
            ["family_income", "<=", 4000],
        ],
        "action": {
            "decision": "REVIEW",
            "reason": "High financial need; borderline academic standing",
        },
    },
    {
        "name": "Low CGPA – not eligible",
        "priority": 95,
        "conditions": [
            ["cgpa", "<", 2.5],
        ],
        "action": {
            "decision": "REJECT",
            "reason": "CGPA below minimum scholarship requirement",
        },
    },
    {
        "name": "Serious disciplinary record",
        "priority": 90,
        "conditions": [
            ["disciplinary_actions", ">=", 2],
        ],
        "action": {
            "decision": "REJECT",
            "reason": "Too many disciplinary actions",
        },
    },
]

# ============================================================
# Rule Evaluation Functions
# ============================================================

def evaluate_condition(facts: Dict[str, Any], cond: List[Any]) -> bool:
    """Evaluate a single condition: [field, operator, value]."""
    if len(cond) != 3:
        return False
    
    field, op, value = cond
    if field not in facts or op not in OPS:
        return False

    try:
        return OPS[op](facts[field], value)
    except Exception:
        return False


def rule_matches(facts: Dict[str, Any], rule: Dict[str, Any]) -> bool:
    """Return True only if ALL conditions in the rule match (AND logic)."""
    return all(evaluate_condition(facts, c) for c in rule.get("conditions", []))


def run_rules(facts: Dict[str, Any], rules: List[Dict[str, Any]]):
    """
    Returns:
      - best action (decision + reason)
      - list of matched rules sorted by priority
    """
    matched = [r for r in rules if rule_matches(facts, r)]
    
    if not matched:
        return (
            {"decision": "REVIEW", "reason": "No rule matched. Requires manual evaluation."},
            []
        )

    best = sorted(matched, key=lambda r: r.get("priority", 0), reverse=True)[0]
    return best["action"], matched


# ============================================================
# 2) Streamlit User Interface
# ============================================================

st.set_page_config(page_title="Scholarship Rule-Based System", layout="wide")
st.title("Scholarship Eligibility — Rule-Based Decision System")
st.caption("A transparent decision-support tool using rules for scholarship evaluation.")

# ------------------------------------------------------------
# Sidebar Inputs
# ------------------------------------------------------------
with st.sidebar:
    st.header("Applicant Information")

    cgpa = st.number_input("CGPA", 0.0, 4.0, 3.0, 0.01)
    family_income = st.number_input("Monthly Family Income (RM)", 0, 20000, 5000)
    co_curricular_score = st.number_input("Co-curricular Score (0–100)", 0, 100, 70)
    community_service = st.number_input("Community Service Hours", 0, 500, 20)
    semester = st.number_input("Current Semester", 1, 12, 3)
    disciplinary_actions = st.number_input("Number of Disciplinary Actions", 0, 10, 0)

    st.divider()
    st.subheader("Rules (JSON)")
    rules_text = st.text_area(
        "Modify rules (optional):",
        json.dumps(DEFAULT_RULES, indent=2),
        height=300,
    )

    run_btn = st.button("Evaluate Applicant", type="primary")

# ------------------------------------------------------------
# Facts Dictionary
# ------------------------------------------------------------
facts = {
    "cgpa": float(cgpa),
    "family_income": float(family_income),
    "co_curricular_score": int(co_curricular_score),
    "community_service_hours": int(community_service),
    "current_semester": int(semester),
    "disciplinary_actions": int(disciplinary_actions),
}

st.subheader("Applicant Facts")
st.json(facts)

# ------------------------------------------------------------
# Evaluate rules
# ------------------------------------------------------------
try:
    rules = json.loads(rules_text)
    assert isinstance(rules, list)
except Exception as e:
    st.error(f"Invalid JSON. Using default rules. Error: {e}")
    rules = DEFAULT_RULES

st.divider()

if run_btn:
    action, matched_rules = run_rules(facts, rules)

    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("Final Decision")

        decision = action["decision"]
        reason = action["reason"]

        if decision == "AWARD_FULL":
            st.success(f"FULL SCHOLARSHIP — {reason}")
        elif decision == "AWARD_PARTIAL":
            st.info(f"PARTIAL SCHOLARSHIP — {reason}")
        elif decision == "REJECT":
            st.error(f"REJECTED — {reason}")
        else:
            st.warning(f"REVIEW — {reason}")

    with col2:
        st.subheader("Matched Rules")
        if not matched_rules:
            st.info("No rule matched.")
        else:
            for rule in sorted(matched_rules, key=lambda r: r["priority"], reverse=True):
                st.markdown(f"### {rule['name']} (Priority: {rule['priority']})")
                st.caption(f"Action: {rule['action']}")
                with st.expander("Conditions"):
                    for cond in rule["conditions"]:
                        st.code(str(cond))

else:
    st.info("Enter applicant data and click **Evaluate Applicant**.")
