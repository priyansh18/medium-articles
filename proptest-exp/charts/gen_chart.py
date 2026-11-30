"""Results chart: mean catch rate (validity-adjusted) and mean validity rate,
unit vs property, across 4 complete Ollama-only repeats (112 trials total).
PIL only, no matplotlib dependency, no AI image generator. Numbers are from
aggregate.py's output on this run's raw_results.jsonl.
"""
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(__file__)

# [unit, property]
CATCH_MEAN = [28.57, 19.64]
CATCH_PER_REPEAT = [[42.86, 28.57, 28.57, 14.29], [14.29, 14.29, 21.43, 28.57]]
VALID_MEAN = [30.36, 21.43]
COLORS = ["#3B82F6", "#F97316"]
LABELS = ["Unit\n(example-based)", "Property\n(Hypothesis)"]


def fonts():
    try:
        return (
            ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 24),
            ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 16),
            ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 18),
        )
    except Exception:
        f = ImageFont.load_default()
        return f, f, f


def draw_panel(d, x0, y0, w, h, title, means, per_repeat, font_title, font_label, font_val):
    chart_h = h - 70
    chart_top = y0 + 50
    margin_l = x0 + 60
    d.text((x0, y0), title, fill="black", font=font_title)
    d.line([(margin_l, chart_top), (margin_l, chart_top + chart_h)], fill="black", width=2)
    d.line([(margin_l, chart_top + chart_h), (x0 + w, chart_top + chart_h)], fill="black", width=2)
    for pct in (0, 25, 50):
        y = chart_top + chart_h - (pct / 55) * chart_h
        d.line([(margin_l - 5, y), (x0 + w, y)], fill="#dddddd", width=1)
        d.text((x0, y - 8), f"{pct}%", fill="black", font=font_label)

    bar_w = 90
    gap = 70
    bx = margin_l + 40
    for i, (mean, color, label) in enumerate(zip(means, COLORS, LABELS)):
        bar_h = (mean / 55) * chart_h
        by0 = chart_top + chart_h - bar_h
        d.rectangle([bx, by0, bx + bar_w, chart_top + chart_h], fill=color)
        d.text((bx + bar_w / 2 - 22, by0 - 26), f"{mean:.1f}%", fill="black", font=font_val)
        if per_repeat is not None:
            for v in per_repeat[i]:
                py = chart_top + chart_h - (v / 55) * chart_h
                r = 4
                d.ellipse([bx + bar_w / 2 - r, py - r, bx + bar_w / 2 + r, py + r], fill="black")
        for li, line in enumerate(label.split("\n")):
            d.text((bx - 5, chart_top + chart_h + 10 + li * 18), line, fill="black", font=font_label)
        bx += bar_w + gap


def main():
    font_title, font_label, font_val = fonts()
    W, H = 1100, 560
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    d.text((40, 15), "AI-Generated Unit Tests vs Property Tests — 14 Seeded Bugs, 4 Repeats, Local 8B Model",
            fill="black", font=font_title)

    panel_w = (W - 100) // 2
    draw_panel(d, 40, 70, panel_w, 440,
               "Catch rate, validity-adjusted\n(mean of 4 repeats, dots = each repeat)",
               CATCH_MEAN, CATCH_PER_REPEAT, font_title, font_label, font_val)
    draw_panel(d, 60 + panel_w, 70, panel_w, 440,
               "Validity rate\n(does the test suite even pass vs correct code)",
               VALID_MEAN, None, font_title, font_label, font_val)

    out_path = os.path.join(HERE, "..", "..", "images", "unit-vs-property-catch-rate.png")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img.save(out_path)
    print("Saved chart to", os.path.abspath(out_path))


if __name__ == "__main__":
    main()
