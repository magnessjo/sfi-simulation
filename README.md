# SFI Simulation

ENCE 662 - Spring 2026, University of Maryland. Go Terps.

**Author:** Josh Magness

## Scripts

### Cost Simulation

Monte Carlo simulation comparing Windows migration vs. Unix continuation costs for a hypothetical server farm upgrade.

```bash
uv run cost_simulation.py
```

Outputs `cost_simulation.png` — total cost histograms, CDF comparison, and cost-savings distribution.

### Schedule Gantt Chart

Computes critical path, float, and renders a project schedule Gantt chart with an accompanying task configuration table.

```bash
uv run schedule_gantt.py
```

Outputs:
- `schedule_table.png` — task configuration table (activity, predecessors, duration, resources)
- `schedule_gantt.png` — Gantt chart with critical path highlighting and float visualization
