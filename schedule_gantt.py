#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "matplotlib",
# ]
# ///

"""
Project Schedule Gantt Chart Generator
Computes critical path, float, and renders a styled Gantt chart.

ENCE 662 Spring 2026 - Josh Magness
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from collections import defaultdict

# ─────────────────────────────────────────────
# Configuration
# ─────────────────────────────────────────────
TASKS = [
    {"name": "A", "predecessors": [],         "duration": 2, "resources": ["X"]},
    {"name": "B", "predecessors": ["A"],       "duration": 3, "resources": ["X", "Y"]},
    {"name": "C", "predecessors": ["A"],       "duration": 2, "resources": ["X", "Z"]},
    {"name": "D", "predecessors": ["B"],       "duration": 3, "resources": ["Z"]},
    {"name": "E", "predecessors": ["C"],       "duration": 5, "resources": ["Y", "W"]},
    {"name": "F", "predecessors": ["D"],       "duration": 4, "resources": ["Z"]},
    {"name": "G", "predecessors": ["E", "F"],  "duration": 1, "resources": ["Z"]},
]

DAYS_PER_WEEK = 5
WEEKDAY_LABELS = ["M", "T", "W", "T", "F"]
GANTT_OUTPUT = "schedule_gantt.png"
TABLE_OUTPUT = "schedule_table.png"


# ─────────────────────────────────────────────
# Schedule computation
# ─────────────────────────────────────────────
def compute_schedule(tasks: list[dict]) -> tuple[list[dict], int, list[str]]:
    """Compute early/late start/finish, float, and critical path."""
    by_name = {t["name"]: t for t in tasks}

    # Forward pass
    es, ef = {}, {}
    for t in tasks:
        name = t["name"]
        es[name] = max((ef[p] for p in t["predecessors"]), default=0)
        ef[name] = es[name] + t["duration"]

    project_duration = max(ef.values())

    # Backward pass
    successors = defaultdict(list)
    for t in tasks:
        for p in t["predecessors"]:
            successors[p].append(t["name"])

    ls, lf = {}, {}
    for t in reversed(tasks):
        name = t["name"]
        lf[name] = min((ls[s] for s in successors[name]), default=project_duration)
        ls[name] = lf[name] - t["duration"]

    total_float = {t["name"]: ls[t["name"]] - es[t["name"]] for t in tasks}
    critical = {name for name, f in total_float.items() if f == 0}

    # Trace critical path in order
    critical_path = []
    current = [t["name"] for t in tasks if not t["predecessors"] and t["name"] in critical]
    visited = set()
    while current:
        current.sort(key=lambda n: es[n])
        node = current.pop(0)
        if node in visited:
            continue
        visited.add(node)
        critical_path.append(node)
        current.extend(s for s in successors[node] if s in critical and s not in visited)

    schedule = [
        {**t, "es": es[t["name"]], "ef": ef[t["name"]],
         "ls": ls[t["name"]], "lf": lf[t["name"]],
         "float": total_float[t["name"]], "critical": t["name"] in critical}
        for t in tasks
    ]
    return schedule, project_duration, critical_path


# ─────────────────────────────────────────────
# Chart rendering
# ─────────────────────────────────────────────
BG_COLOR = "#1e1e1e"
CRITICAL_COLOR = "#4A90D9"
NON_CRITICAL_COLOR = "#777777"
FLOAT_BORDER = "#888888"
TEXT_COLOR = "#cccccc"
GRID_COLOR = "#333333"
WEEK_LINE_COLOR = "#555555"


def build_gantt(schedule: list[dict], project_duration: int,
                critical_path: list[str]) -> plt.Figure:
    """Build and return a styled Gantt chart figure."""
    n_tasks = len(schedule)
    row_height = 0.7
    bar_height = 0.42

    fig, ax = plt.subplots(figsize=(max(10, project_duration * 1.05), 2.2 + n_tasks * 0.7))
    fig.patch.set_facecolor(BG_COLOR)
    ax.set_facecolor(BG_COLOR)

    # Draw tasks (reversed so first task appears at top)
    for i, task in enumerate(reversed(schedule)):
        y = i * row_height
        color = CRITICAL_COLOR if task["critical"] else NON_CRITICAL_COLOR

        ax.barh(y, task["duration"], left=task["es"], height=bar_height,
                color=color, edgecolor="white", linewidth=0.5, zorder=3)

        ax.text(task["es"] + task["duration"] / 2, y, task["name"],
                ha="center", va="center", color="white",
                fontsize=10, fontweight="bold", zorder=4)

        if task["float"] > 0:
            ax.barh(y, task["float"], left=task["ef"], height=bar_height,
                    fill=False, edgecolor=FLOAT_BORDER,
                    linewidth=1, linestyle="--", zorder=2)

    # Y-axis: task name + resources
    ax.set_yticks([i * row_height for i in range(n_tasks)])
    ax.set_yticklabels([""] * n_tasks)

    for i, task in enumerate(reversed(schedule)):
        y = i * row_height
        ax.text(-0.3, y + 0.08, task["name"], ha="right", va="center",
                color=TEXT_COLOR, fontsize=11, fontweight="bold",
                transform=ax.get_yaxis_transform())
        ax.text(-0.3, y - 0.18, ",".join(task["resources"]),
                ha="right", va="center", color="#888888", fontsize=8,
                transform=ax.get_yaxis_transform())

    # X-axis: weekday + day number
    day_centers = [d + 0.5 for d in range(project_duration)]
    day_labels = [f"{WEEKDAY_LABELS[d % DAYS_PER_WEEK]}\n{d + 1}"
                  for d in range(project_duration)]
    ax.set_xticks(day_centers)
    ax.set_xticklabels(day_labels, color=TEXT_COLOR, fontsize=8, ha="center")
    ax.set_xlim(0, project_duration)
    ax.set_ylim(-0.6, n_tasks * row_height - 0.4)

    # Week group labels (secondary top axis)
    ax2 = ax.twiny()
    ax2.set_xlim(ax.get_xlim())
    ax2.set_facecolor(BG_COLOR)

    n_weeks = (project_duration + DAYS_PER_WEEK - 1) // DAYS_PER_WEEK
    week_centers, week_labels = [], []
    for w in range(n_weeks):
        start = w * DAYS_PER_WEEK
        end = min((w + 1) * DAYS_PER_WEEK, project_duration)
        week_centers.append((start + end) / 2)
        week_labels.append(f"Week {w + 1} (Days {start + 1}\u2013{end})")

    ax2.set_xticks(week_centers)
    ax2.set_xticklabels(week_labels, color=TEXT_COLOR, fontsize=9)
    ax2.tick_params(axis="x", colors=TEXT_COLOR, length=0)
    for spine in ax2.spines.values():
        spine.set_visible(False)

    # Grid lines
    for d in range(1, project_duration):
        if d % DAYS_PER_WEEK == 0:
            ax.axvline(d, color=WEEK_LINE_COLOR, linewidth=1, zorder=1)
        else:
            ax.axvline(d, color=GRID_COLOR, linewidth=0.5, zorder=0)

    for i in range(n_tasks):
        ax.axhline(i * row_height + row_height / 2,
                   color=GRID_COLOR, linewidth=0.5, zorder=0)

    # Spines and tick cleanup
    ax.tick_params(axis="x", colors=TEXT_COLOR, length=0)
    ax.tick_params(axis="y", length=0)
    for spine in ax.spines.values():
        spine.set_visible(False)

    # Title
    fig.suptitle("Project schedule \u2014 Gantt chart (5-day week)",
                 color=TEXT_COLOR, fontsize=14, fontweight="bold",
                 x=0.12, ha="left", y=0.97)

    # Legend
    legend_handles = [
        mpatches.Patch(facecolor=CRITICAL_COLOR, edgecolor="white",
                       linewidth=0.5, label="Critical path task"),
        mpatches.Patch(facecolor=NON_CRITICAL_COLOR, edgecolor="white",
                       linewidth=0.5, label="Non-critical task"),
        mpatches.Patch(facecolor="none", edgecolor=FLOAT_BORDER,
                       linestyle="--", linewidth=1, label="Float"),
    ]
    legend = ax.legend(handles=legend_handles, loc="upper center",
                       bbox_to_anchor=(0.5, -0.08), ncol=3,
                       fontsize=9, frameon=False)
    for text in legend.get_texts():
        text.set_color(TEXT_COLOR)

    # Critical path + float annotation
    path_str = " \u2192 ".join(critical_path)
    float_parts = [f"{t['name']} float = {t['float']} days"
                   for t in schedule if t["float"] > 0]
    annotation = f"\u2605 Critical path: {path_str} = {project_duration} days"
    if float_parts:
        annotation += "  |  " + "  |  ".join(float_parts)

    fig.text(0.08, 0.02, annotation, color=TEXT_COLOR, fontsize=9, ha="left")

    plt.subplots_adjust(left=0.1, right=0.95, top=0.85, bottom=0.15)
    return fig


def build_table(tasks: list[dict]) -> plt.Figure:
    """Build and return a styled table figure from the task configuration."""
    headers = ["Activity", "Immediate\nPredecessor", "Activity Duration\n(days)", "Resource\nUsed"]
    rows = []
    for t in tasks:
        preds = ", ".join(t["predecessors"]) if t["predecessors"] else "--"
        resources = ", ".join(t["resources"])
        rows.append([t["name"], preds, str(t["duration"]), resources])

    n_rows = len(rows)
    fig, ax = plt.subplots(figsize=(8, 0.6 * (n_rows + 1) + 0.8))
    fig.patch.set_facecolor(BG_COLOR)
    ax.set_facecolor(BG_COLOR)
    ax.axis("off")

    table = ax.table(
        cellText=rows,
        colLabels=headers,
        loc="center",
        cellLoc="center",
    )

    table.auto_set_font_size(False)
    table.set_fontsize(11)
    table.scale(1, 1.6)

    for (row, col), cell in table.get_celld().items():
        cell.set_edgecolor("#555555")
        cell.set_linewidth(0.5)
        if row == 0:
            cell.set_facecolor("#333333")
            cell.set_text_props(color="#ffffff", fontweight="bold")
        else:
            cell.set_facecolor(BG_COLOR)
            cell.set_text_props(color=TEXT_COLOR)

    fig.suptitle("Project task configuration",
                 color=TEXT_COLOR, fontsize=13, fontweight="bold", y=0.95)

    plt.tight_layout(rect=[0, 0, 1, 0.9])
    return fig


# ─────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────
def main() -> None:
    schedule, project_duration, critical_path = compute_schedule(TASKS)

    table_fig = build_table(TASKS)
    table_fig.savefig(TABLE_OUTPUT, dpi=150, bbox_inches="tight",
                      facecolor=table_fig.get_facecolor())

    gantt_fig = build_gantt(schedule, project_duration, critical_path)
    gantt_fig.savefig(GANTT_OUTPUT, dpi=150, bbox_inches="tight",
                      facecolor=gantt_fig.get_facecolor())


if __name__ == "__main__":
    main()
