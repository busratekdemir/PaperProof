"""Headless, vector-friendly exports generated from the same CSV as each plot."""
from __future__ import annotations

from pathlib import Path
import os
import tempfile

import numpy as np
import pandas as pd
from sklearn.metrics import roc_curve


def csv(rows: list[dict], out: Path, stem: str):
    df = pd.DataFrame(rows)
    # Avoid treating free-text condition/session values as formulae in CSV viewers.
    for key in df.select_dtypes(include=["object", "string"]).columns:
        df[key] = df[key].map(
            lambda v: "'" + v if isinstance(v, str) and v.lstrip().startswith(("=", "+", "-", "@")) else v)
    df.to_csv(out / f"{stem}.csv", index=False)
    return df


def charts(summary: dict, trials: pd.DataFrame, out: Path):
    os.environ.setdefault("MPLCONFIGDIR", str(Path(tempfile.gettempdir()) / "paperproof-mpl"))
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.colors import LinearSegmentedColormap
    from matplotlib.ticker import PercentFormatter

    colors = ["#403795", "#007d7a", "#c05726", "#172b4d", "#815fb8", "#5a707e"]

    def figure(title, unit, percent=True):
        fig = Figure(figsize=(9.5, 5.4), layout="constrained", facecolor="#fbfaf7")
        FigureCanvasAgg(fig)
        ax = fig.subplots()
        ax.set_facecolor("#fbfaf7")
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.grid(axis="y", linewidth=.65, color="#d7dce2")
        ax.set_axisbelow(True)
        ax.set_title(f"PaperProof  /  {summary['label']}     {title}", loc="left",
                     fontsize=14, fontweight="bold", color="#10234a", pad=20)
        ax.set_ylabel(unit)
        if percent:
            ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
            ax.set_ylim(0, 1.05)
        return fig, ax

    def save(fig, stem):
        for ext in ("png", "svg"):
            fig.savefig(out / f"{stem}.{ext}", dpi=160)
        fig.clear()

    for key, title in [
        ("methods", "Bağımsız test • doğrulama yöntemleri"),
        ("algorithms", "Bağımsız test • tekil algoritmalar"),
        ("ablations", "Bağımsız test • D bileşenleri"),
    ]:
        rows = summary[key]
        if key == "ablations":
            rows = [summary["methods"][-1], *rows]
        frame = csv([{k: v for k, v in row.items() if k != "ci"} for row in rows], out, key)
        fig, ax = figure(title, "", False)
        values = ["far", "frr", "inconclusive", "low_quality", "eer", "drift", "latency_ms"]
        labels = ["FAR", "FRR", "Belirsiz", "Düşük kalite", "EER", "Kayma", "Süre (ms)"]
        if key == "algorithms":
            labels[5], values[5] = "AUC", "auc"
        cells = frame[values].to_numpy()
        # A numerical cell remains visible even when the measured rate is zero.
        scale = cells.copy()
        if key == "algorithms":
            scale[:, 5] = 1 - cells[:, 5]
        scale[:, -1] /= max(1., cells[:, -1].max())
        cmap = LinearSegmentedColormap.from_list("paper", ["#edf3f1", "#b6dbd4", "#11675e"])
        ax.imshow(scale, vmin=0., vmax=1., aspect="auto", cmap=cmap)
        for (y, x), value in np.ndenumerate(cells):
            fmt = ".1%" if x < 5 else (".3f" if x == 5 else ".1f")
            ax.text(x, y, format(value, fmt), va="center", ha="center", fontsize=11,
                    color="white" if scale[y, x] > .76 else "#10234a")
        ax.set_xticks(range(len(labels)), labels)
        ax.set_yticks(range(len(frame)), frame["name"])
        ax.xaxis.tick_top()
        ax.grid(False)
        ax.tick_params(length=0, pad=10)
        for i in range(len(frame) - 1):
            ax.axhline(i + .5, color="#fbfaf7", linewidth=3)
        ax.spines["bottom"].set_visible(False)
        detail = "Özellik çıkarma ve karşılaştırma" if key == "algorithms" else "Çekim işleme ve karşılaştırma"
        ax.set_xlabel(f"{int(frame.n.iloc[0])} deneme / satır  •  {detail} süresi satır ortalamasıdır.", labelpad=12)
        save(fig, key)

    board = csv(summary["leaderboard"], out, "leaderboard")
    fig, ax = figure("AutoML • model seçim kümesi", "Bölge ROC-AUC")
    ax.bar(board.model, board.score_val, color=colors[:len(board)], width=.45)
    save(fig, "leaderboard")

    fig, ax = figure("Bağımsız test • ROC", "Doğru kabul oranı")
    ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.plot([0, 1], [0, 1], color="#8290a4", linestyle="--", linewidth=1)
    curves = []
    for i, name in enumerate("ABCD"):
        data = trials[trials.name == name]
        fpr, tpr, thresholds = roc_curve(data.genuine, data.score, drop_intermediate=False)
        curves.extend({"name": name, "fpr": x, "tpr": y, "threshold": t}
                      for x, y, t in zip(fpr, tpr, thresholds, strict=True))
        ax.plot(fpr, tpr, label=name, color=colors[i], linewidth=2, linestyle=("-", "--", ":", "-.")[i])
    csv(curves, out, "roc")
    ax.legend(loc="lower right", frameon=False)
    ax.set_xlabel("Yanlış kabul oranı")
    save(fig, "roc")

    fig, ax = figure("Sıralı test • ortalama referans kayması", "1 − ilk kayda benzerlik", False)
    drift_rows = []
    for i, name in enumerate(("C", "D", "D−koruma")):
        frame = trials.loc[trials.name == name].groupby("step").drift.agg(["mean", "count"])
        ax.plot(frame.index, frame["mean"], marker="o", color=colors[i], label=name, markersize=4)
        drift_rows.extend({"name": name, "step": int(step), "drift": row["mean"], "n": int(row["count"])}
                          for step, row in frame.iterrows())
    csv(drift_rows, out, "drift")
    ax.legend(frameon=False)
    ax.set_xlabel("Kayıt başına doğrulama sırası")
    ax.set_ylim(bottom=0)
    save(fig, "drift")
