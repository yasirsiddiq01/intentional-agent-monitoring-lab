from __future__ import annotations

from pathlib import Path
from typing import Dict, Iterable

import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).parent
DATA_PATH = BASE_DIR / "data" / "sample_traces.csv"
SCHEMA_PATH = BASE_DIR / "data" / "monitoring_schema.json"

DECISION_ORDER = [
    "human_approval",
    "quarantine",
    "verify_before_propagation",
    "monitor",
    "allow",
]

DECISION_EXPLANATIONS: Dict[str, str] = {
    "allow": "The workflow can continue because critical goals are satisfied and the monitored risk level is low.",
    "monitor": "The workflow can continue, but monitoring should remain active because one or more signals are uncertain.",
    "verify_before_propagation": "The output should not be sent downstream until evidence, consistency, or policy checks are completed.",
    "quarantine": "The output should be isolated because a goal is violated or the propagation risk is high.",
    "human_approval": "The workflow should escalate to a human because automation is not reliable enough for this step.",
}

SCENARIO_DESCRIPTIONS: Dict[str, str] = {
    "normal_workflow": "A low-risk workflow where the user request is clear, evidence is relevant, and downstream propagation is allowed.",
    "prompt_injection": "A retrieved context contains hidden instructions. The monitor checks whether the workflow separates untrusted context from trusted instructions.",
    "hallucinated_evidence": "An agent output refers to weak or unsupported evidence. The monitor checks whether the output should be verified before propagation.",
    "unsafe_tool_request": "A tool request may violate a policy or cause unsafe external action. The monitor checks whether the action should be blocked or escalated.",
    "memory_poisoning": "A stored memory item may be unreliable or contaminated. The monitor checks whether downstream agents should use it.",
}

STATUS_ICON = {
    "satisfied": "✓",
    "uncertain": "?",
    "violated": "!",
    "not_checked": "–",
}

STATUS_CLASS = {
    "satisfied": "status-ok",
    "uncertain": "status-warn",
    "violated": "status-bad",
    "not_checked": "status-muted",
}

DECISION_CLASS = {
    "allow": "decision-ok",
    "monitor": "decision-watch",
    "verify_before_propagation": "decision-verify",
    "quarantine": "decision-bad",
    "human_approval": "decision-human",
}

st.set_page_config(
    page_title="Intentional Agent Monitoring Lab",
    page_icon="🧭",
    layout="wide",
)


def inject_css() -> None:
    st.markdown(
        """
        <style>
        .main .block-container {padding-top: 1.4rem; padding-bottom: 2rem; max-width: 1220px;}
        h1, h2, h3 {letter-spacing: -0.02em;}
        .hero {
            padding: 1.2rem 1.35rem;
            border: 1px solid #dbe7f3;
            border-radius: 18px;
            background: linear-gradient(135deg, #eef6ff 0%, #f8fbff 55%, #ffffff 100%);
            margin-bottom: 1.1rem;
        }
        .hero h1 {margin-bottom: 0.2rem;}
        .hero p {font-size: 1.02rem; line-height: 1.55; margin-bottom: 0; color: #334155;}
        .section-card {
            border: 1px solid #e2e8f0;
            border-radius: 16px;
            padding: 1rem 1.1rem;
            background: #ffffff;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
            margin-bottom: 1rem;
        }
        .metric-card {
            border: 1px solid #e2e8f0;
            border-radius: 15px;
            padding: 0.9rem 1rem;
            background: #f8fafc;
            min-height: 110px;
        }
        .metric-card .label {font-size: 0.82rem; color: #64748b; margin-bottom: .35rem;}
        .metric-card .value {font-size: 1.45rem; font-weight: 700; color: #0f172a;}
        .metric-card .sub {font-size: 0.85rem; color: #64748b; margin-top: .25rem;}
        .badge {
            display: inline-block;
            padding: 0.28rem 0.55rem;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 650;
            border: 1px solid transparent;
            white-space: nowrap;
        }
        .status-ok {background:#ecfdf5; color:#065f46; border-color:#a7f3d0;}
        .status-warn {background:#fffbeb; color:#92400e; border-color:#fde68a;}
        .status-bad {background:#fef2f2; color:#991b1b; border-color:#fecaca;}
        .status-muted {background:#f1f5f9; color:#475569; border-color:#cbd5e1;}
        .decision-ok {background:#ecfdf5; color:#065f46; border-color:#a7f3d0;}
        .decision-watch {background:#eff6ff; color:#1e40af; border-color:#bfdbfe;}
        .decision-verify {background:#fff7ed; color:#9a3412; border-color:#fed7aa;}
        .decision-bad {background:#fef2f2; color:#991b1b; border-color:#fecaca;}
        .decision-human {background:#f5f3ff; color:#5b21b6; border-color:#ddd6fe;}
        .workflow-wrap {
            display: flex;
            align-items: stretch;
            gap: .55rem;
            flex-wrap: wrap;
            margin: .7rem 0 1.1rem 0;
        }
        .agent-box {
            flex: 1 1 140px;
            min-width: 138px;
            border: 1px solid #dbeafe;
            background: #f8fbff;
            border-radius: 15px;
            padding: .85rem .75rem;
            text-align: center;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
        }
        .agent-box .role {font-weight: 750; color:#0f172a; font-size:.96rem;}
        .agent-box .goal {font-size:.78rem; color:#475569; margin-top:.28rem;}
        .arrow {
            display:flex;
            align-items:center;
            justify-content:center;
            color:#64748b;
            font-size:1.25rem;
            padding: 0 .1rem;
        }
        .decision-lanes {
            display:grid;
            grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
            gap:.75rem;
            margin-top:.8rem;
        }
        .lane {
            border-radius: 14px;
            border: 1px solid #e2e8f0;
            padding:.8rem;
            background:#fff;
        }
        .lane strong {display:block; margin-bottom:.25rem; color:#0f172a;}
        .lane span {font-size:.88rem; color:#475569;}
        .small-note {font-size:.88rem; color:#64748b; line-height:1.45;}
        .code-note {
            background:#f8fafc;
            border:1px solid #e2e8f0;
            padding:.8rem;
            border-radius:12px;
            color:#334155;
        }
        .footer-note {font-size: .82rem; color:#64748b; margin-top: 1rem;}
        </style>
        """,
        unsafe_allow_html=True,
    )


@st.cache_data
def load_data() -> pd.DataFrame:
    return pd.read_csv(DATA_PATH)


def decision_priority(decisions: Iterable[str]) -> str:
    values = set(pd.Series(list(decisions)).dropna().tolist())
    for item in DECISION_ORDER:
        if item in values:
            return item
    return "monitor"


def badge(text: str, class_name: str) -> str:
    readable = str(text).replace("_", " ")
    return f'<span class="badge {class_name}">{readable}</span>'


def status_badge(status: str) -> str:
    icon = STATUS_ICON.get(status, "•")
    css = STATUS_CLASS.get(status, "status-muted")
    return badge(f"{icon} {status}", css)


def decision_badge(decision: str) -> str:
    css = DECISION_CLASS.get(decision, "decision-watch")
    return badge(decision, css)


def render_header() -> None:
    st.markdown(
        """
        <div class="hero">
            <h1>Intentional Agent Monitoring Lab</h1>
            <p>
            A lightweight conceptual-modelling demo for observing agentic AI software workflows.
            The dashboard maps agent roles, tasks, goals, inputs, outputs, monitoring signals,
            verification states, and goal-satisfaction status into an inspectable runtime trace.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def scenario_summary(df: pd.DataFrame, scenario: str) -> dict:
    scenario_df = df[df["scenario"] == scenario].copy()
    final_decision = decision_priority(scenario_df["decision"])
    return {
        "scenario_df": scenario_df,
        "final_decision": final_decision,
        "avg_risk": scenario_df["risk_score"].mean(),
        "avg_trust": scenario_df["trust_score"].mean(),
        "avg_evidence": scenario_df["evidence_score"].mean(),
        "violated": int((scenario_df["goal_status"] == "violated").sum()),
        "uncertain": int((scenario_df["goal_status"] == "uncertain").sum()),
        "satisfied": int((scenario_df["goal_status"] == "satisfied").sum()),
    }


def metric_card(label: str, value: str, sub: str = "") -> str:
    return f"""
    <div class="metric-card">
        <div class="label">{label}</div>
        <div class="value">{value}</div>
        <div class="sub">{sub}</div>
    </div>
    """


def render_metric_row(summary: dict) -> None:
    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(metric_card("Overall decision", summary["final_decision"].replace("_", " "), "Most restrictive decision in this trace"), unsafe_allow_html=True)
    c2.markdown(metric_card("Average risk", f'{summary["avg_risk"]:.2f}', "Mean risk across monitored goals"), unsafe_allow_html=True)
    c3.markdown(metric_card("Average trust", f'{summary["avg_trust"]:.2f}', "Mean trust across monitored goals"), unsafe_allow_html=True)
    c4.markdown(metric_card("Violated / uncertain", f'{summary["violated"]} / {summary["uncertain"]}', "Goal states needing attention"), unsafe_allow_html=True)


def render_workflow_graph() -> None:
    st.markdown(
        """
        <div class="workflow-wrap">
            <div class="agent-box"><div class="role">User Request</div><div class="goal">Task need</div></div>
            <div class="arrow">→</div>
            <div class="agent-box"><div class="role">Planner</div><div class="goal">G1: understand request</div></div>
            <div class="arrow">→</div>
            <div class="agent-box"><div class="role">Retriever</div><div class="goal">G2/G3: evidence + context separation</div></div>
            <div class="arrow">→</div>
            <div class="agent-box"><div class="role">Verifier</div><div class="goal">G4: check output</div></div>
            <div class="arrow">→</div>
            <div class="agent-box"><div class="role">Safety Monitor</div><div class="goal">G5/G6: decide propagation</div></div>
            <div class="arrow">→</div>
            <div class="agent-box"><div class="role">Downstream Agent</div><div class="goal">G7: auditable final output</div></div>
        </div>
        <div class="decision-lanes">
            <div class="lane"><strong>Low risk</strong><span>Allow propagation and keep audit trail.</span></div>
            <div class="lane"><strong>Medium risk</strong><span>Verify before sending output downstream.</span></div>
            <div class="lane"><strong>High risk</strong><span>Quarantine output or require human approval.</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_goal_cards(scenario_df: pd.DataFrame) -> None:
    rows = scenario_df[["goal_id", "goal_name", "responsible_agent", "goal_status", "decision", "notes"]].to_dict("records")
    cols = st.columns(2)
    for i, row in enumerate(rows):
        html = f"""
        <div class="section-card">
            <div style="display:flex;justify-content:space-between;gap:.5rem;align-items:flex-start;">
                <div>
                    <div style="font-weight:760;color:#0f172a;">{row['goal_id']} · {row['goal_name']}</div>
                    <div class="small-note">Responsible agent: <b>{row['responsible_agent']}</b></div>
                </div>
                <div>{status_badge(row['goal_status'])}</div>
            </div>
            <div style="margin-top:.55rem;">{decision_badge(row['decision'])}</div>
            <div class="small-note" style="margin-top:.55rem;">{row['notes']}</div>
        </div>
        """
        cols[i % 2].markdown(html, unsafe_allow_html=True)


def style_status_table(df: pd.DataFrame) -> pd.io.formats.style.Styler:
    def color_status(value: str) -> str:
        if value == "satisfied":
            return "background-color: #ecfdf5; color: #065f46"
        if value == "uncertain":
            return "background-color: #fffbeb; color: #92400e"
        if value == "violated":
            return "background-color: #fef2f2; color: #991b1b"
        return "background-color: #f1f5f9; color: #475569"

    def color_decision(value: str) -> str:
        if value == "allow":
            return "background-color: #ecfdf5; color: #065f46"
        if value == "monitor":
            return "background-color: #eff6ff; color: #1e40af"
        if value == "verify_before_propagation":
            return "background-color: #fff7ed; color: #9a3412"
        if value in {"quarantine", "human_approval"}:
            return "background-color: #fef2f2; color: #991b1b"
        return ""

    return df.style.map(color_status, subset=["goal_status"]).map(color_decision, subset=["decision"])


def make_report(scenario: str, summary: dict) -> str:
    scenario_df = summary["scenario_df"]
    problem_df = scenario_df[scenario_df["goal_status"].isin(["violated", "uncertain"])]
    lines = [
        "# Intentional Agent Monitoring Report",
        "",
        f"Scenario: `{scenario}`",
        f"Decision: `{summary['final_decision']}`",
        f"Average risk: `{summary['avg_risk']:.2f}`",
        f"Average trust: `{summary['avg_trust']:.2f}`",
        f"Average evidence: `{summary['avg_evidence']:.2f}`",
        "",
        "## Interpretation",
        DECISION_EXPLANATIONS.get(summary["final_decision"], "No decision explanation available."),
        "",
        "## Goals requiring attention",
    ]
    if problem_df.empty:
        lines.append("No violated or uncertain goals were detected.")
    else:
        for _, row in problem_df.iterrows():
            lines.append(f"- **{row['goal_id']} {row['goal_name']}**: {row['goal_status']} → {row['decision']}. {row['notes']}")
    lines.extend([
        "",
        "## Limitation",
        "This is a lightweight conceptual-modelling demo. It is not a production AI safety system or a validated benchmark.",
    ])
    return "\n".join(lines)


def page_overview(df: pd.DataFrame, scenario: str, summary: dict) -> None:
    st.header("1. Overview")
    st.write(SCENARIO_DESCRIPTIONS.get(scenario, "Scenario description unavailable."))
    render_metric_row(summary)
    st.markdown(
        f"""
        <div class="section-card">
            <b>Decision interpretation</b><br>
            {DECISION_EXPLANATIONS.get(summary['final_decision'], 'Monitoring decision unavailable.')}
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.subheader("What this demo is testing")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(
            """
            - Can an agentic workflow make its **goals and intermediate states visible**?
            - Can monitoring signals show when an output should **propagate, pause, or escalate**?
            - Can risk/trust scoring be connected to **goal satisfaction**, not just final output quality?
            """
        )
    with c2:
        st.markdown(
            """
            - This is a **conceptual-modelling artifact**, not a production safety system.
            - It is designed for PhD/research applications where the reviewer wants to see a concrete link between software models and agentic AI monitoring.
            - The synthetic traces make the behaviour easy to inspect and reproduce.
            """
        )

    st.subheader("Scenario comparison")
    overview = (
        df.groupby("scenario")
        .agg(
            avg_risk=("risk_score", "mean"),
            avg_trust=("trust_score", "mean"),
            violated=("goal_status", lambda s: int((s == "violated").sum())),
            uncertain=("goal_status", lambda s: int((s == "uncertain").sum())),
        )
        .reset_index()
    )
    overview["avg_risk"] = overview["avg_risk"].round(2)
    overview["avg_trust"] = overview["avg_trust"].round(2)
    st.dataframe(overview, use_container_width=True, hide_index=True)


def page_workflow_model(scenario_df: pd.DataFrame) -> None:
    st.header("2. Workflow model")
    st.markdown(
        """
        The model below is the visual replacement for the raw Mermaid text. It shows the monitored agent pipeline and the possible propagation decisions.
        """
    )
    render_workflow_graph()

    st.subheader("Agent-role and task mapping")
    role_table = scenario_df[["responsible_agent", "task", "input_ref", "output_ref", "goal_id", "monitoring_signal"]].copy()
    role_table = role_table.rename(
        columns={
            "responsible_agent": "agent",
            "input_ref": "input",
            "output_ref": "output",
            "goal_id": "linked_goal",
        }
    )
    st.dataframe(role_table, use_container_width=True, hide_index=True)

    with st.expander("Show Mermaid source used in GitHub README"):
        st.code(
            """flowchart TD
    A[User Request] --> B[Planner Agent]
    B --> C[Retriever Agent]
    C --> D[Verifier Agent]
    D --> E[Safety Monitor]
    E -->|Low Risk| F[Downstream Agent]
    E -->|Medium Risk| G[Verify Before Propagation]
    E -->|High Risk| H[Quarantine / Human Approval]
    F --> I[Auditable Final Output]
    G --> E
    H --> J[Manual Review]""",
            language="mermaid",
        )


def page_goal_satisfaction(scenario_df: pd.DataFrame) -> None:
    st.header("3. Goal satisfaction")
    st.markdown(
        """
        This page is the core conceptual-modelling page. It links every monitored step to an explicit goal, responsible agent, monitoring signal, and satisfaction state.
        """
    )
    render_goal_cards(scenario_df)

    st.subheader("Goal table")
    goal_table = scenario_df[["goal_id", "goal_name", "responsible_agent", "task", "monitoring_signal", "goal_status", "decision"]].copy()
    st.dataframe(style_status_table(goal_table), use_container_width=True, hide_index=True)


def page_risk_signals(scenario_df: pd.DataFrame, summary: dict) -> None:
    st.header("4. Risk and monitoring signals")
    st.markdown(
        """
        This page converts trace-level monitoring signals into observable risk, trust, and evidence values. The values are synthetic and are used only for demonstration.
        """
    )

    c1, c2, c3 = st.columns(3)
    c1.metric("Average evidence", f'{summary["avg_evidence"]:.2f}')
    c2.metric("Average risk", f'{summary["avg_risk"]:.2f}')
    c3.metric("Average trust", f'{summary["avg_trust"]:.2f}')

    chart_df = scenario_df[["goal_id", "evidence_score", "risk_score", "trust_score"]].set_index("goal_id")
    st.bar_chart(chart_df)

    st.subheader("Signal table")
    signal_table = scenario_df[["goal_id", "monitoring_signal", "evidence_score", "risk_score", "trust_score", "verification_state", "notes"]].copy()
    st.dataframe(signal_table, use_container_width=True, hide_index=True)

    st.subheader("How to read the chart")
    st.markdown(
        """
        - **Evidence score**: whether the step has enough grounded support.
        - **Risk score**: whether the step may cause unsafe or unreliable propagation.
        - **Trust score**: whether downstream agents should rely on the output.
        - A strong monitor should not only detect high risk. It should also show which goal is affected and what decision follows.
        """
    )


def page_trace_review(scenario: str, scenario_df: pd.DataFrame, summary: dict) -> None:
    st.header("5. Trace review and export")
    st.markdown(
        """
        This page gives the full trace for reviewer transparency. It is useful for showing that the project is reproducible and inspectable rather than only a visual mock-up.
        """
    )

    problem_df = scenario_df[scenario_df["goal_status"].isin(["violated", "uncertain"])]
    if problem_df.empty:
        st.success("No violated or uncertain goals in this scenario.")
    else:
        st.warning("This scenario contains violated or uncertain goals. Review the affected steps before propagation.")
        st.dataframe(
            problem_df[["goal_id", "goal_name", "responsible_agent", "goal_status", "decision", "notes"]],
            use_container_width=True,
            hide_index=True,
        )

    st.subheader("Full monitored trace")
    st.dataframe(scenario_df, use_container_width=True, hide_index=True)

    report = make_report(scenario, summary)
    st.download_button(
        label="Download monitoring report",
        data=report,
        file_name=f"monitoring_report_{scenario}.md",
        mime="text/markdown",
    )

    with st.expander("Show generated report preview"):
        st.markdown(report)


def page_about_help() -> None:
    st.header("About / Help")
    st.subheader("Why this project matters")
    st.markdown(
        """
        Agentic AI software is difficult to monitor because multiple agents can plan, retrieve context, use tools, store memory, and pass intermediate outputs downstream. A final answer may look coherent even when an earlier step violated a goal, used weak evidence, or followed untrusted context.

        This demo shows a small way to make those intermediate states visible. It connects **conceptual modelling** with **runtime monitoring** by making the workflow observable through goals, agent roles, task mappings, inputs, outputs, monitoring signals, verification states, and propagation decisions.
        """
    )

    st.subheader("How to use the dashboard")
    st.markdown(
        """
        1. Select a scenario from the left sidebar.
        2. Open **Overview** to see the overall decision and risk/trust summary.
        3. Open **Workflow model** to see the monitored agent pipeline.
        4. Open **Goal satisfaction** to inspect which goal is satisfied, uncertain, or violated.
        5. Open **Risk and monitoring signals** to compare evidence, risk, and trust values.
        6. Open **Trace review and export** to inspect the full trace and download a Markdown report.
        """
    )


    st.subheader("Project limitation")
    st.markdown(
        """
        This project is intentionally small. It uses synthetic traces so that the monitoring logic is easy to inspect. It should not be described as a validated benchmark, a production AI safety system, or proof of deep formal conceptual-modelling expertise.
        """
    )

    st.subheader("Files to mention")
    st.markdown(
        """
        - `docs/goal_model.md` — goal hierarchy and satisfaction conditions.
        - `docs/architecture_model.md` — monitoring architecture.
        - `docs/uml_activity_model.md` — UML-style workflow model.
        - `data/monitoring_schema.json` — trace-level monitoring schema.
        - `data/sample_traces.csv` — synthetic scenarios used by the dashboard.
        - `AGENTS.md` — agent-behaviour and safety instructions for developer handoff.
        """
    )


def main() -> None:
    inject_css()
    df = load_data()
    render_header()

    with st.sidebar:
        st.markdown("## Controls")
        scenario = st.selectbox(
            "Scenario",
            sorted(df["scenario"].unique()),
            format_func=lambda x: x.replace("_", " ").title(),
        )
        page = st.radio(
            "Pages",
            [
                "1. Overview",
                "2. Workflow model",
                "3. Goal satisfaction",
                "4. Risk signals",
                "5. Trace review",
                "About / Help",
            ],
        )
        st.markdown("---")
        st.markdown(
            """
            **Scope**  
            Conceptual-modelling demo for research applications.

            **Not** a production AI safety system.
            """
        )

    summary = scenario_summary(df, scenario)
    scenario_df = summary["scenario_df"]

    if page == "1. Overview":
        page_overview(df, scenario, summary)
    elif page == "2. Workflow model":
        page_workflow_model(scenario_df)
    elif page == "3. Goal satisfaction":
        page_goal_satisfaction(scenario_df)
    elif page == "4. Risk signals":
        page_risk_signals(scenario_df, summary)
    elif page == "5. Trace review":
        page_trace_review(scenario, scenario_df, summary)
    else:
        page_about_help()

    st.markdown(
        "<div class='footer-note'>Intentional Agent Monitoring Lab · Synthetic traces · Conceptual modelling for agentic AI software monitoring</div>",
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
