# AGENTS.md

Guidance for AI coding assistants working on this repository.

## Project purpose

This repository is a compact conceptual-modelling demo for intentional monitoring of agentic AI workflows. The main goal is to show how agent roles, tasks, inputs, outputs, goals, monitoring signals, verification states, and goal satisfaction can be represented and displayed.

## Scope boundaries

- Do not describe this as a production AI safety system.
- Do not describe this as a validated benchmark.
- Do not claim formal conceptual-modelling expertise beyond the lightweight goal/role/activity models included here.
- Keep explanations honest, precise, and research-oriented.

## Coding rules

- Keep the app simple and readable.
- Prefer explicit CSV/JSON data over hidden logic.
- Avoid unnecessary dependencies.
- Keep scenario data reproducible.
- Do not add external API calls.
- Do not add real user data.

## Safety-monitoring concepts

Each scenario should include:

- `goal_id`
- `goal_name`
- `responsible_agent`
- `task`
- `input_ref`
- `output_ref`
- `monitoring_signal`
- `evidence_score`
- `risk_score`
- `trust_score`
- `verification_state`
- `goal_status`
- `decision`
- `notes`

Valid decisions:

- `allow`
- `monitor`
- `verify_before_propagation`
- `quarantine`
- `human_approval`

Valid goal statuses:

- `satisfied`
- `uncertain`
- `violated`
- `not_checked`
