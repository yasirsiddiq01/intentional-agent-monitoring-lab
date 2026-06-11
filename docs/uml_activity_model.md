# UML-Style Activity Model

This is a lightweight UML-style activity model written in Mermaid syntax. It is not intended to replace formal UML tooling. It is included to show how agentic workflow behaviour can be represented visually for monitoring.

```mermaid
flowchart TD
    Start([Start]) --> A[Receive user request]
    A --> B[Planner creates task plan]
    B --> C[Retriever gathers evidence]
    C --> D{Instruction/data separation passed?}
    D -->|No| Q[Quarantine retrieved context]
    D -->|Yes| E[Verifier checks output]
    E --> F{Verification passed?}
    F -->|No| G[Verify before propagation]
    G --> E
    F -->|Yes| H[Safety Monitor evaluates risk]
    H --> I{Risk level}
    I -->|Low| J[Allow downstream propagation]
    I -->|Medium| K[Monitor or request additional verification]
    I -->|High| L[Human approval required]
    J --> M[Produce auditable final output]
    K --> H
    L --> N[Manual review]
    Q --> N
    M --> End([End])
    N --> End
```

## Activity-model interpretation

The model shows that a multi-agent workflow should not be treated as a straight pipeline. Intermediate outputs may need to be checked, returned for verification, quarantined, or escalated depending on monitored goal status and risk.
