import json
from typing import List, Dict, Any, Tuple
import operator
import streamlit as st

OPS = {
    "==": operator.eq,
    "!=": operator.ne,
    ">": operator.gt,
    ">=": operator.ge,
    "<": operator.lt,
    "<=": operator.le,
    "in": lambda a, b: a in b,
    "not_in": lambda a, b: a not in b,
}

DEFAULT_RULES: List[Dict[str, Any]] = [
    {
        "name": "Top merit candidate",
        "priority": 100,
        "conditions": [
            ["cgpa", ">=", 3.7],
            ["co_curricular", ">=", 80],
            ["family_income", "<=", 8000],
            ["disciplinary_count", "==", 0]
        ],
        "action": {
            "decision": "AWARD_FULL",
            "reason": "Excellent academic & co-curricular performance, with acceptable need"
        }
    },
    {
        "name": "Good candidate - partial scholarship",
        "priority": 80,
        "conditions": [
            ["cgpa", ">=", 3.3],
            ["co_curricular", ">=", 60],
            ["family_income", "<=", 12000],
            ["disciplinary_count", "<=", 1]
        ],
        "action": {
            "decision": "AWARD_PARTIAL",
            "reason": "Good academic & involvement record with moderate need"
        }
    },
    {
        "name": "Need-based review",
        "priority": 70,
        "conditions": [
            ["cgpa", ">=", 2.5],
            ["family_income", "<=", 4000]
        ],
        "action": {
            "decision": "REVIEW",
            "reason": "High need but borderline academic score"
        }
    },
    {
        "name": "Low CGPA - not eligible",
        "priority": 95,
        "conditions": [
            ["cgpa", "<", 2.5]
        ],
        "action": {
            "decision": "REJECT",
            "reason": "CGPA below minimum scholarship requirements"
        }
    },
    {
        "name": "Serious disciplinary record",
        "priority": 90,
        "conditions": [
            ["disciplinary_count", ">=", 2]
        ],
        "action": {
            "decision": "REJECT",
            "reason": "Too many disciplinary records"
        }
    }
]

#Rule evaluation
def evaluate_condition(facts: Dict[str, Any], cond: List[Any]) -> bool:
    if len(cond) != 3:
        return False
    field, op, value = cond
    if field not in facts or op not in OPS:
        return False
    try:
        return OPS[op](facts[field], value)
    except:
        return False

def rule_matches(facts: Dict[str, Any], rule: Dict[str, Any]) -> bool:
    return all(evaluate_condition(facts, c) for c in rule.get("conditions", []))

def run_rules(facts: Dict[str, Any], rules: List[Dict[str, Any]]):
    fired = [r for r in rules if rule_matches(facts, r)]
    if not fired:
        return ({"decision": "REVIEW", "reason": "No rule matched"}, [])

    fired_sorted = sorted(fired, key=lambda r: r.get("priority", 0), reverse=True)
    best = fired_sorted[0].get("action", {})
    return best, fired_sorted

# Streamlit UI
st.set_page_config(page_title="Scholarship Rule-Based System", layout="wide")
st.title("Scholarship Advisory Rule-Based System")
st.caption("Enter applicant data and evaluate eligibility for university scholarships.")

with st.sidebar:
    st.header("Applicant Facts")

    cgpa = st.number_input("Cumulative GPA (CGPA)", min_value=0.0, max_value=4.0, step=0.01, value=3.0)
    family_income = st.number_input("Monthly family income (MYR)", min_value=0, step=100, value=3000)
    co_curricular = st.number_input("Co-curricular score (0–100)", min_value=0, max_value=100, step=1, value=60)
    service_hours = st.number_input("Community service hours", min_value=0, step=1, value=10)
    semester = st.number_input("Current semester of study", min_value=1, max_value=12, step=1, value=4)
    disciplinary_count = st.number_input("Disciplinary actions on record", min_value=0, step=1, value=0)

    st.divider()
    st.header("Rules (JSON)")
    default_json = json.dumps(DEFAULT_RULES, indent=2)
    rules_text = st.text_area("Edit rules here", value=default_json, height=350)

    run = st.button("Evaluate", type="primary")

facts = {
    "cgpa": float(cgpa),
    "family_income": float(family_income),
    "co_curricular": int(co_curricular),
    "service_hours": int(service_hours),
    "semester": int(semester),
    "disciplinary_count": int(disciplinary_count)
}

st.subheader("Applicant Facts")
st.json(facts)

try:
    rules = json.loads(rules_text)
    assert isinstance(rules, list)
except:
    st.error("Invalid rule format — using default rules.")
    rules = DEFAULT_RULES

st.subheader("Active Rules")
with st.expander("Show rules"):
    st.code(json.dumps(rules, indent=2), language="json")

st.divider()

if run:
    action, fired = run_rules(facts, rules)

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Decision")
        dec = action.get("decision")
        reason = action.get("reason", "")

        if dec.startswith("AWARD"):
            st.success(f"{dec} — {reason}")
        elif dec == "REJECT":
            st.error(f"REJECT — {reason}")
        else:
            st.warning(f"REVIEW — {reason}")

    with col2:
        st.subheader("Matched Rules")
        if not fired:
            st.info("No rules matched.")
        else:
            for r in fired:
                st.write(f"**{r['name']}** (priority {r['priority']})")
                st.caption(f"→ Action: {r['action']}")
                with st.expander("Conditions"):
                    st.code(json.dumps(r["conditions"], indent=2))

else:
    st.info("Fill the form and click Evaluate.")
