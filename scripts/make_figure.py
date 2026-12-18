"""Scatter plot: exam score (MedQA) against conversation score (HealthBench) for the 10 models.

Reads every number from the committed results file (results/analysis_2026-11-20_real.txt):
  - MedQA main ("primary") score per model, from the "[Model] MedQA .../1273 primary xx.xxx%" lines;
  - HealthBench overall score per model with the main grader (gpt-4.1), section 1 of that file, times 100.
No score is typed in by hand. Saves figures/exam_vs_conversation.png (1600 x 1000, white background) and
checks that no label overlaps another label, a dot or the dashed line, or leaves the plot; exits with an error if one does.

Usage (from medmarks/, so matplotlib comes from the project's environment):
  uv run python ../scripts/make_figure.py
Free: no API calls.
"""
import os
import re
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = os.path.join(PROJ, "results", "analysis_2026-11-20_real.txt")
OUT = os.path.join(PROJ, "figures", "exam_vs_conversation.png")

HIGHLIGHT = ("Llama 3.3 70B", "gpt-oss-20b")
ACCENT = "#C0392B"   # red: the two highlighted models
BASE = "#3B5B7A"     # slate blue: the other eight
TEXT = "#1F2933"

# Label position relative to its dot, in points (dx, dy, horizontal alignment). Layout only, not data.
OFFSETS = {
    "gpt-oss-120b": (0, 18, "center"),
    "DeepSeek V3.2": (-16, 4, "right"),
    "Mistral Large 3": (16, 0, "left"),
    "DeepSeek V3 0324": (16, 0, "left"),
    "Llama 3.3 70B": (16, -6, "left"),
    "gpt-oss-20b": (0, 24, "center"),
    "Gemma 3 27B": (-16, 6, "right"),
    "Mistral Small 3.2": (-16, 0, "right"),
    "Llama 3.1 8B": (16, 0, "left"),
    "Gemma 3 4B": (16, 0, "left"),
}


def read_scores(path):
    """{model: (medqa_primary_percent, healthbench_overall_gpt41_out_of_100)} from the results file."""
    text = open(path, encoding="utf-8").read()
    medqa = {m.group(1): float(m.group(2))
             for m in re.finditer(r"^\[(.+?)\] MedQA \d+/\d+ primary ([\d.]+)%", text, re.M)}
    try:
        block = text.split("-- grader openai/gpt-4.1\n", 1)[1].split("-- grader", 1)[0]
    except IndexError:
        sys.exit("results file: gpt-4.1 per-axis table not found")
    hb = {}
    for line in block.splitlines()[1:]:
        m = re.match(r"(.+?)\s{2,}([\d.]+)\s", line)
        if m:
            hb[m.group(1).strip()] = float(m.group(2)) * 100
    if not medqa or set(medqa) != set(hb):
        sys.exit(f"results file: model lists differ (MedQA {sorted(medqa)}, HealthBench {sorted(hb)})")
    return {k: (medqa[k], hb[k]) for k in medqa}


def overlaps(a, b, pad=2):
    return not (a.x1 + pad < b.x0 or b.x1 + pad < a.x0 or a.y1 + pad < b.y0 or b.y1 + pad < a.y0)


def main():
    scores = read_scores(RESULTS)
    missing = set(scores) - set(OFFSETS)
    if missing:
        sys.exit(f"no label position for: {sorted(missing)}")

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 22})
    fig, ax = plt.subplots(figsize=(16, 10), dpi=100, facecolor="white")
    ax.set_facecolor("white")

    # dashed line joining the two highlighted models, drawn under the dots
    (x1, y1), (x2, y2) = scores[HIGHLIGHT[0]], scores[HIGHLIGHT[1]]
    ax.plot([x1, x2], [y1, y2], linestyle=(0, (6, 4)), color=ACCENT, linewidth=2.5, zorder=2)

    dots, labels = [], []
    for model, (x, y) in scores.items():
        hi = model in HIGHLIGHT
        dots.append(ax.scatter([x], [y], s=260 if hi else 180, color=ACCENT if hi else BASE,
                               edgecolor="white", linewidth=1.5, zorder=3))
        dx, dy, ha = OFFSETS[model]
        labels.append(ax.annotate(model, (x, y), xytext=(dx, dy), textcoords="offset points", ha=ha,
                                  va="center", fontsize=22, color=ACCENT if hi else TEXT,
                                  fontweight="bold" if hi else "normal", zorder=4))

    # note: built from the same numbers, so it can't drift from the data
    exam_gap = abs(x1 - x2)
    conv_gap = abs(y1 - y2)
    note = f"{exam_gap:.1f} points apart on the exam,\n{conv_gap:.0f} apart in conversations"
    note_artist = ax.annotate(note, ((x1 + x2) / 2, (y1 + y2) / 2), xytext=(24, -78), textcoords="offset points",
                              ha="left", va="center", fontsize=21, color=ACCENT, style="italic", zorder=4)

    ax.set_xlabel("Exam score (MedQA, %)", fontsize=24, color=TEXT, labelpad=12)
    ax.set_ylabel("Conversation score (HealthBench, out of 100)", fontsize=24, color=TEXT, labelpad=12)
    xs = [v[0] for v in scores.values()]
    ys = [v[1] for v in scores.values()]
    ax.set_xlim(min(xs) - 9, max(xs) + 14)
    ax.set_ylim(0, max(ys) + 10)
    ax.tick_params(labelsize=20, colors=TEXT)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.grid(True, color="#E4E7EB", linewidth=1)
    ax.set_axisbelow(True)
    fig.tight_layout()

    # overlap check: every label and the note against each other, every dot and the plot area
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    texts = labels + [note_artist]
    boxes = [t.get_window_extent(r) for t in texts]
    names = list(scores) + ["note"]
    dot_boxes = [d.get_window_extent(r) for d in dots]
    area = ax.get_window_extent(r)
    problems = []
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            if overlaps(boxes[i], boxes[j]):
                problems.append(f"label '{names[i]}' overlaps label '{names[j]}'")
        for k, db in enumerate(dot_boxes):
            if overlaps(boxes[i], db, pad=0):
                problems.append(f"label '{names[i]}' overlaps the dot of '{list(scores)[k]}'")
        b = boxes[i]
        if b.x0 < area.x0 or b.x1 > area.x1 or b.y0 < area.y0 or b.y1 > area.y1:
            problems.append(f"label '{names[i]}' runs outside the plot area")

    # the dashed line must not cross any label except where it meets its own two dots
    line_pts = [ax.transData.transform(scores[m]) for m in HIGHLIGHT]
    for i, b in enumerate(boxes):
        if names[i] in HIGHLIGHT:
            continue
        for t in range(101):
            px = line_pts[0][0] + (line_pts[1][0] - line_pts[0][0]) * t / 100
            py = line_pts[0][1] + (line_pts[1][1] - line_pts[0][1]) * t / 100
            if b.x0 <= px <= b.x1 and b.y0 <= py <= b.y1:
                problems.append(f"the dashed line crosses label '{names[i]}'")
                break

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    fig.savefig(OUT, dpi=100, facecolor="white")
    w, h = (int(v) for v in fig.get_size_inches() * fig.dpi)
    print(f"saved {os.path.relpath(OUT, PROJ)} ({w} x {h})")
    for model, (x, y) in sorted(scores.items(), key=lambda kv: -kv[1][0]):
        print(f"  {model:18s} MedQA {x:6.3f}%   HealthBench (gpt-4.1) {y:5.2f}")
    print(f"  note: {note.replace(chr(10), ' ')}")
    if problems:
        print("OVERLAP CHECK FAILED:\n  " + "\n  ".join(problems))
        sys.exit(1)
    print(f"overlap check: OK ({len(texts)} labels, {len(dots)} dots, none overlapping)")


if __name__ == "__main__":
    main()
