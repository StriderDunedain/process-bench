"""Presentation helpers for process models."""

from procbench.directly_follows import DirectlyFollowsModel


def directly_follows_to_dot(model: DirectlyFollowsModel) -> str:
    """Export a directly-follows model as deterministic Graphviz DOT text."""

    activities = sorted(model.activities)
    node_ids = {activity: f"a{index}" for index, activity in enumerate(activities)}
    lines = [
        "digraph directly_follows {",
        "  rankdir=LR;",
        '  start [shape=plaintext, label="start"];',
        '  end [shape=plaintext, label="end"];',
    ]

    lines.extend(
        f'  {node_ids[activity]} [label="{_escape_label(activity)}"];'
        for activity in activities
    )
    lines.extend(
        f'  start -> {node_ids[activity]} [label="{count}"];'
        for activity, count in sorted(model.start_counts.items())
    )
    lines.extend(
        f'  {node_ids[source]} -> {node_ids[target]} [label="{count}"];'
        for (source, target), count in sorted(model.edge_counts.items())
    )
    lines.extend(
        f'  {node_ids[activity]} -> end [label="{count}"];'
        for activity, count in sorted(model.end_counts.items())
    )
    lines.append("}")
    return "\n".join(lines) + "\n"


def _escape_label(label: str) -> str:
    return (
        label.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\r", "\\r")
        .replace("\n", "\\n")
    )

