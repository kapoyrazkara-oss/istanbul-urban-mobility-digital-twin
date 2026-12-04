from pathlib import Path
import csv
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
rows = list(csv.DictReader((ROOT / "results/multiseed_results.csv").open()))
seeds = sorted({int(r["seed"]) for r in rows})
scenarios = [("balanced", "Balanced demand"), ("ns-heavy", "North-south-heavy demand")]
colors = {"fixed": "#e76f61", "adaptive": "#20b7aa"}
labels = {"fixed": "Fixed-Time", "adaptive": "Adaptive"}

plt.style.use("seaborn-v0_8-whitegrid")
fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), sharey=True)
fig.suptitle("Waiting time in each matched seed", fontsize=16, fontweight="bold", y=1.02)

for ax, (scenario, title) in zip(axes, scenarios):
    values = {}
    for controller in ("fixed", "adaptive"):
        values[controller] = [
            float(next(r["average_waiting_time_s"] for r in rows
                       if int(r["seed"]) == seed and r["scenario"] == scenario
                       and r["controller"] == controller))
            for seed in seeds
        ]
        ax.plot(seeds, values[controller], marker="o", linewidth=2.4,
                markersize=6, color=colors[controller], label=labels[controller])
    for i, seed in enumerate(seeds):
        ax.plot([seed, seed], [values["fixed"][i], values["adaptive"][i]],
                color="#b8c2c7", linewidth=1.2, zorder=0)
    ax.set_title(title, fontsize=11, fontweight="bold")
    ax.set_xlabel("Matched random seed")
    ax.set_xticks(seeds)
    ax.set_ylim(8.5, 16.5)
    ax.set_axisbelow(True)
    ax.grid(axis="y", alpha=0.25)

axes[0].set_ylabel("Average waiting time (seconds per completed vehicle)")
axes[0].legend(frameon=False, loc="upper left")
fig.text(0.5, -0.02, "Each vertical connector compares both controllers under the same traffic demand.",
         ha="center", fontsize=9, color="#52616b")
fig.tight_layout()
out = ROOT / "results/figures/multiseed-per-seed-waiting-time.png"
fig.savefig(out, dpi=200, bbox_inches="tight")
print(out)
