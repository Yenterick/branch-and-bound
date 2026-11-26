from typing import Dict, List
import matplotlib.pyplot as plt

SIGN_LESS_EQUAL = -1
SIGN_EQUAL = 0
SIGN_GREATER_EQUAL = 1

SIGN_SYMBOLS = {SIGN_LESS_EQUAL: "≤", SIGN_EQUAL: "=", SIGN_GREATER_EQUAL: "≥"}

STATUS_NAMES = {
    0: "branched",
    1: "integer",
    2: "pruned",
    3: "infeasible",
    4: "unbounded",
}

STATUS_COLORS = {
    0: "#4C72B0",
    1: "#55A868",
    2: "#8C8C8C",
    3: "#C44E52",
    4: "#DD8452",
}


class Plotter:
    MAX_TREE_LABELS = 40

    @classmethod
    def format_number(cls, value: float) -> str:
        if abs(value - round(value)) < 1e-6:
            return str(int(round(value)))
        return f"{value:.2f}".rstrip("0").rstrip(".")

    @classmethod
    def format_branch(cls, node: Dict, variables: List[str]) -> str:
        return (
            f"{variables[node['branch_variable']]} "
            f"{SIGN_SYMBOLS[node['branch_sign']]} "
            f"{cls.format_number(node['branch_value'])}"
        )

    @classmethod
    def draw_tree(
        cls, tree: List[Dict], variables: List[str], best_id: int, path: str
    ) -> None:
        # The ids are assigned in DFS preorder, so a parent always comes before its children
        children: Dict[int, List[int]] = {node["id"]: [] for node in tree}
        for node in tree:
            if node["parent"] != -1:
                children[node["parent"]].append(node["id"])

        positions: Dict[int, float] = {}
        next_leaf = 0
        for node in tree:
            if not children[node["id"]]:
                positions[node["id"]] = next_leaf
                next_leaf += 1
        for node in reversed(tree):
            if children[node["id"]]:
                child_positions = [positions[c] for c in children[node["id"]]]
                positions[node["id"]] = sum(child_positions) / len(child_positions)

        max_depth = max(node["depth"] for node in tree)
        show_labels = len(tree) <= cls.MAX_TREE_LABELS

        width = max(6, next_leaf * (2.6 if show_labels else 0.3))
        height = max(4, (max_depth + 1) * (1.9 if show_labels else 0.4))
        fig, ax = plt.subplots(figsize=(min(width, 60), min(height, 60)))

        for node in tree:
            if node["parent"] == -1:
                continue
            x0, y0 = positions[node["parent"]], -tree[node["parent"]]["depth"]
            x1, y1 = positions[node["id"]], -node["depth"]
            ax.plot([x0, x1], [y0, y1], color="#444444", linewidth=1, zorder=1)
            if show_labels:
                ax.text(
                    (x0 + x1) / 2,
                    (y0 + y1) / 2,
                    cls.format_branch(node, variables),
                    ha="center",
                    va="center",
                    fontsize=8,
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none"),
                    zorder=2,
                )

        for node in tree:
            x, y = positions[node["id"]], -node["depth"]
            color = STATUS_COLORS[node["status"]]
            is_best = node["id"] == best_id

            if not show_labels:
                ax.scatter(x, y, color=color, s=60 if is_best else 12, zorder=3)
                continue

            lines = [f"N{node['id']}"]
            if node["status"] in (3, 4):
                lines.append(STATUS_NAMES[node["status"]])
            else:
                lines.append(f"z = {cls.format_number(node['z'])}")
                lines.append(
                    ", ".join(
                        f"{name} = {cls.format_number(value)}"
                        for name, value in zip(variables, node["x"])
                    )
                    if len(variables) <= 4
                    else f"{len(variables)} variables"
                )
                lines.append(STATUS_NAMES[node["status"]] + (" (best)" if is_best else ""))

            ax.text(
                x,
                y,
                "\n".join(lines),
                ha="center",
                va="center",
                fontsize=8,
                color="white",
                bbox=dict(
                    boxstyle="round,pad=0.4",
                    fc=color,
                    ec="#E1A100" if is_best else color,
                    linewidth=3 if is_best else 1,
                ),
                zorder=3,
            )

        handles = [
            plt.Line2D([], [], marker="s", linestyle="", color=STATUS_COLORS[s], label=n)
            for s, n in STATUS_NAMES.items()
        ]
        ax.legend(handles=handles, loc="upper right", fontsize=8)
        ax.set_xlim(-1, max(next_leaf, 1))
        ax.set_ylim(-max_depth - 0.7, 0.7)
        ax.set_title("Branch and Bound Tree")
        ax.axis("off")
        fig.tight_layout()
        fig.savefig(path, dpi=150)
        plt.close(fig)
