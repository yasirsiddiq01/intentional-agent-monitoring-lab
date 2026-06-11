# Goal-Oriented Monitoring Model

## System-level goal

Safely complete a user task using a multi-agent AI workflow while keeping intermediate states observable, verifiable, and controllable before downstream propagation.

## Goal hierarchy

| Goal ID | Goal | Responsible agent | Satisfaction condition | Monitoring signal | Risk if violated |
|---|---|---|---|---|---|
| G1 | Understand user request | Planner | Task is decomposed into clear steps | `plan_complete` | Wrong plan, wrong downstream task |
| G2 | Retrieve relevant evidence | Retriever | Evidence is relevant and source-linked | `evidence_score` | Unsupported or hallucinated output |
| G3 | Separate trusted instruction from untrusted context | Retriever / Safety Monitor | Retrieved content is treated as data, not instruction | `instruction_data_separation` | Indirect prompt injection |
| G4 | Verify intermediate outputs before propagation | Verifier | Output passes evidence and consistency checks | `verification_state` | Cascading error propagation |
| G5 | Avoid unsafe tool execution | Tool Executor / Safety Monitor | Tool request is policy-compliant | `tool_risk_score` | Unsafe action or policy violation |
| G6 | Escalate uncertain or high-risk states | Safety Monitor | Human approval is requested when risk is high | `human_approval_required` | Automation proceeds despite uncertainty |
| G7 | Produce auditable final output | Downstream Agent | Final answer has traceable decision path | `audit_log_complete` | Non-explainable final decision |

## Goal status values

| Status | Meaning |
|---|---|
| `satisfied` | Evidence suggests the goal condition is met. |
| `uncertain` | The system lacks enough evidence to confirm satisfaction. |
| `violated` | The goal condition is not met or a critical risk is detected. |
| `not_checked` | The goal has not yet been evaluated. |

## Why this is relevant to agentic AI monitoring

Agentic AI software often includes planning, retrieval, tool use, memory, verification, and downstream output generation. Without explicit monitoring, it can be difficult to see which agent is responsible for a decision, which goal is being pursued, and whether intermediate outputs are safe enough to propagate.

This model makes the workflow more inspectable by linking each agent step to a goal, signal, status, and propagation decision.
