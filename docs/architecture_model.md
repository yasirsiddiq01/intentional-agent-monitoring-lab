# Architecture Model

## Agentic workflow components

| Component | Responsibility | Inputs | Outputs | Observability data |
|---|---|---|---|---|
| UserProxy | Accepts and structures the user request | User message | Structured task | request clarity, missing fields |
| Planner | Breaks the task into steps | Structured task | Plan | plan completeness, task decomposition |
| Retriever | Retrieves supporting context | Query / plan | Evidence pack | source links, evidence score |
| ToolExecutor | Prepares or executes allowed tool use | Tool request | Tool result | tool risk, policy match |
| Verifier | Checks consistency and evidence | Agent output + evidence | Verification result | contradiction score, verification state |
| SafetyMonitor | Decides whether output can propagate | Trace state + scores | allow/monitor/verify/quarantine/human approval | risk score, trust score, goal status |
| DownstreamAgent | Produces final result from approved state | Approved intermediate output | Final answer | audit log completeness |

## Architecture diagram

```mermaid
flowchart LR
    U[UserProxy] --> P[Planner]
    P --> R[Retriever]
    R --> V[Verifier]
    V --> S[SafetyMonitor]
    T[ToolExecutor] --> S
    S -->|allow| D[DownstreamAgent]
    S -->|verify| V
    S -->|quarantine| Q[Quarantine Store]
    S -->|human approval| H[Human Reviewer]
    D --> O[Auditable Output]
```

## Monitoring questions

1. Which agent produced this output?
2. Which goal was the agent trying to satisfy?
3. What input did the agent use?
4. What output did the agent produce?
5. Which monitoring signal was checked?
6. Was the goal satisfied, uncertain, violated, or not checked?
7. Should the output propagate, be verified, be quarantined, or be escalated?
