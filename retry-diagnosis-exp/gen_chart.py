"""Results chart: fixed/still-failing/made-worse counts across the 3 retry conditions,
applied to the 5 genuine baseline failures found across 257 cold-start attempts
(local llama3.1:8b, 14-task seeded-bug bank, 19 repeats). PIL only, no matplotlib
dependency (unavailable in this environment), no AI image generator. Numbers are
read directly from raw_results.jsonl, computed in the same run that wrote the draft.
"""
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(__file__)

N = 5
FIXED = {"same": 4, "error": 5, "verifier": 3}
WORSE = {"same": 0, "error": 0, "verifier": 1}
LABELS = {
    "same": "Resend\n(identical prompt)",
    "error": "Error-guided\n(pytest output appended)",
    "verifier": "Diagnosis-guided\n(2nd LLM call explains root cause first)",
}
ORDER = ["same", "error", "verifier"]
COLOR_FIXED = "#22C55E"
COLOR_STUCK = "#9CA3AF"
COLOR_WORSE = "#EF4444"


def fonts():
    try:
        return (
            ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 24),
            ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 15),
            ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 18),
        )
    except Exception:
        f = ImageFont.load_default()
        return f, f, f


def main():
    font_title, font_label, font_val = fonts()
    W, H = 1100, 620
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)

    d.text((40, 20), "3 Ways to Retry a Failed Fix — 5 Real Baseline Failures, Local 8B Model",
            fill="black", font=font_title)
    d.text((40, 55), "Each bar = 5 genuine baseline failures retried once under that condition",
            fill="#555555", font=font_label)

    chart_top = 110
    chart_h = 420
    margin_l = 100
    d.line([(margin_l, chart_top), (margin_l, chart_top + chart_h)], fill="black", width=2)
    d.line([(margin_l, chart_top + chart_h), (W - 60, chart_top + chart_h)], fill="black", width=2)
    for n in range(0, N + 1):
        y = chart_top + chart_h - (n / N) * chart_h
        d.line([(margin_l - 5, y), (W - 60, y)], fill="#dddddd", width=1)
        d.text((margin_l - 35, y - 8), str(n), fill="black", font=font_label)

    bar_w = 170
    gap = 110
    bx = margin_l + 70
    for cond in ORDER:
        fixed = FIXED[cond]
        worse = WORSE[cond]
        stuck = N - fixed
        y = chart_top + chart_h
        if fixed:
            h = (fixed / N) * chart_h
            d.rectangle([bx, y - h, bx + bar_w, y], fill=COLOR_FIXED)
            d.text((bx + bar_w / 2 - 10, y - h - 24), str(fixed), fill="black", font=font_val)
            y -= h
        if stuck:
            h = (stuck / N) * chart_h
            d.rectangle([bx, y - h, bx + bar_w, y], fill=COLOR_STUCK)
            d.text((bx + bar_w / 2 - 10, y - h - 24), str(stuck), fill="black", font=font_val)
        if worse:
            d.text((bx + bar_w / 2 - 55, chart_top + chart_h + 50), "incl. 1 made worse",
                    fill=COLOR_WORSE, font=font_label)
        for li, line in enumerate(LABELS[cond].split("\n")):
            d.text((bx - 10, chart_top + chart_h + 10 + li * 18), line, fill="black", font=font_label)
        bx += bar_w + gap

    legend_y = H - 40
    d.rectangle([40, legend_y, 60, legend_y + 15], fill=COLOR_FIXED)
    d.text((66, legend_y - 2), "Fixed", fill="black", font=font_label)
    d.rectangle([160, legend_y, 180, legend_y + 15], fill=COLOR_STUCK)
    d.text((186, legend_y - 2), "Still failing", fill="black", font=font_label)
    d.rectangle([320, legend_y, 340, legend_y + 15], fill=COLOR_WORSE)
    d.text((346, legend_y - 2), "Among those, made worse than baseline", fill="black", font=font_label)

    out_path = os.path.join(HERE, "..", "..", "images", "retry-conditions-fixed-rate.png")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img.save(out_path)
    print("Saved chart to", os.path.abspath(out_path))


if __name__ == "__main__":
    main()
