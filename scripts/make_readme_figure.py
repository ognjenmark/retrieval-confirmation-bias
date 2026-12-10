"""Draw the README figure from the saved results (development questions)."""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
OUT = ROOT / "docs" / "figures" / "pilot_results.png"

NEUTRAL_COLOR = "#8a8f94"
CORRECT_COLOR = "#2a7ab0"
WRONG_COLOR = "#c0392b"

plt.rcParams.update({"figure.dpi": 100, "axes.grid": True, "grid.alpha": 0.25, "axes.axisbelow": True})


def plot_search(ax: plt.Axes) -> None:
    table = pd.read_csv(RESULTS / "compare_all_queries_dev.csv")
    metrics = [f"recall@{k}" for k in [5, 10, 20, 100, 1000]]
    correct = table[table["query"] == "q_true"].set_index("metric").loc[metrics]
    wrong = table[table["query"] == "q_wrong"].set_index("metric").loc[metrics]

    ax.plot(metrics, correct["new"], marker="o", linewidth=2, color=CORRECT_COLOR, label="keywords + correct answer")
    ax.plot(metrics, correct["base"], marker="s", linewidth=2, color=NEUTRAL_COLOR, label="keywords only")
    ax.plot(metrics, wrong["new"], marker="^", linewidth=2, linestyle="--", color=WRONG_COLOR,
            label="keywords + wrong answer")
    ax.set_ylim(0, 1)
    ax.set_ylabel("Share of gold documents found")
    ax.set_title("Search: only the correct answer changes the result")
    ax.legend(loc="upper left")


def plot_reader(ax: plt.Axes) -> None:
    table = pd.read_csv(RESULTS / "reader_summary_dev.csv")
    table = table[table["verdict"] == "SUPPORTED"].set_index("comparison")
    wrong = table.loc["H4 wrong candidate: wrong_wrong - wrong_keywords"]
    correct = table.loc["correct answer: true_true - true_keywords"]

    for x, row, color in [(0, wrong, WRONG_COLOR), (1, correct, CORRECT_COLOR)]:
        bars = ax.bar([x - 0.19, x + 0.19], [row["base"], row["treated"]], width=0.34, color=[NEUTRAL_COLOR, color])
        ax.bar_label(bars, labels=[f"{row['base']:.0%}\nwithout it", f"{row['treated']:.0%}\nwith it"], padding=3)
    ax.set_xticks([0, 1], ["Wrong answer", "Correct answer"])
    ax.set_ylim(0, 0.7)
    ax.grid(axis="x", visible=False)
    ax.set_ylabel("Share of questions where the reader accepts it")
    ax.set_title("Reader: accepts an answer more often when the query contained it")


def main() -> None:
    fig, (left, right) = plt.subplots(1, 2, figsize=(14, 5))
    plot_search(left)
    plot_reader(right)
    plt.tight_layout()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, bbox_inches="tight")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
