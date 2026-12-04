#!/usr/bin/env python3
import argparse
import json
import math
import sys

LEVELS = ("low", "medium", "high")
GREEN = "\U0001F7E9"
YELLOW = "\U0001F7E8"
RED = "\U0001F7E5"
EMPTY = "⬜"
RISK = (("radius", "Radius"), ("complexity", "Complexity"), ("damage", "Damage"))
EXCELLENCE = (("depth", "Depth"), ("coupling", "Coupling"), ("tests", "Tests"))
RADAR_CENTER = 120
RADAR_RADIUS = 80
LABEL_OFFSET = 18


def level(value):
    if value not in LEVELS:
        raise argparse.ArgumentTypeError("score must be low, medium, or high: %r" % value)
    return value


def squares(score, better):
    if score == better:
        return GREEN * 3
    if score == "medium":
        return YELLOW * 2 + EMPTY
    return RED + EMPTY * 2


def radar(title, axes, scores):
    cx = cy = RADAR_CENTER
    r = RADAR_RADIUS
    directions = []
    for i in range(3):
        angle = -math.pi / 2 + i * 2 * math.pi / 3
        directions.append((math.cos(angle), math.sin(angle)))
    points = []
    spokes = []
    labels = []
    for (dx, dy), (key, name) in zip(directions, axes):
        frac = (LEVELS.index(scores[key]) + 1) / 3
        points.append("%.1f,%.1f" % (cx + dx * r * frac, cy + dy * r * frac))
        spokes.append('<line x1="%d" y1="%d" x2="%.1f" y2="%.1f" stroke="#999"/>' % (cx, cy, cx + dx * r, cy + dy * r))
        labels.append(
            '<text x="%.1f" y="%.1f" text-anchor="middle" font-size="12">%s</text>'
            % (cx + dx * (r + LABEL_OFFSET), cy + dy * (r + LABEL_OFFSET) + 4, name)
        )
    rings = []
    for step in (1, 2, 3):
        ring = []
        for dx, dy in directions:
            ring.append("%.1f,%.1f" % (cx + dx * r * step / 3, cy + dy * r * step / 3))
        rings.append('<polygon points="%s" fill="none" stroke="#ccc"/>' % " ".join(ring))
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 240" role="img" aria-label="%s">'
        % title
        + "".join(rings)
        + "".join(spokes)
        + '<polygon points="%s" fill="rgba(60,120,220,0.35)" stroke="#3c78dc"/>' % " ".join(points)
        + "".join(labels)
        + "</svg>"
    )


def main(argv=None):
    parser = argparse.ArgumentParser(prog="scorecard.py")
    for key, _ in RISK + EXCELLENCE:
        parser.add_argument("--" + key, type=level, required=True)
    args = vars(parser.parse_args(argv))
    rows = ["| Risk | Excellence |", "| --- | --- |"]
    for (risk_key, risk_name), (excellence_key, excellence_name) in zip(RISK, EXCELLENCE):
        rows.append(
            "| %s %s | %s %s |"
            % (
                risk_name,
                squares(args[risk_key], "low"),
                excellence_name,
                squares(args[excellence_key], "high"),
            )
        )
    result = {
        "table": "\n".join(rows),
        "risk_svg": radar("Risk", RISK, args),
        "excellence_svg": radar("Excellence", EXCELLENCE, args),
        "split": args["radius"] == "high" or args["complexity"] == "high",
    }
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
