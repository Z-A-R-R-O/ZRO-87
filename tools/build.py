"""Compile desktop and web fonts from the checked-in UFO."""

import argparse
import base64
import os
from pathlib import Path

from fontTools.misc.timeTools import timestampSinceEpoch
from fontTools.ttLib import TTFont
from ufo2ft import compileTTF
from ufoLib2 import Font


ROOT = Path(__file__).resolve().parents[1]
BASENAME = "ZRO-87-HeavySlanted"
SOURCE = ROOT / "sources" / f"{BASENAME}.ufo"
BUILD_EPOCH = 1798761600  # 2027-01-01 00:00:00 UTC


def build(output):
    os.environ["SOURCE_DATE_EPOCH"] = str(BUILD_EPOCH)
    output.mkdir(parents=True, exist_ok=True)
    ttf = output / f"{BASENAME}.ttf"
    woff2 = output / f"{BASENAME}.woff2"
    with Font.open(SOURCE, lazy=False) as source:
        compiled = compileTTF(source, removeOverlaps=False, inplace=False)
    compiled.recalcTimestamp = False
    compiled["head"].created = compiled["head"].modified = timestampSinceEpoch(BUILD_EPOCH)
    compiled.save(ttf)
    with TTFont(ttf, recalcTimestamp=False) as web:
        web.flavor = "woff2"
        web.save(woff2)
    return ttf, woff2

def write_specimen(woff2):
    template = ROOT / "specimen" / "template.html"
    html = template.read_text(encoding="utf-8")
    if html.count("__WOFF2__") != 1:
        raise ValueError("Specimen template must have one web font placeholder")
    data = base64.b64encode(woff2.read_bytes()).decode("ascii")
    destination = template.with_name("index.html")
    destination.write_text(html.replace("__WOFF2__", data), encoding="utf-8", newline="\n")
    return destination


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    parser.add_argument("--specimen", action="store_true", help="Write the offline specimen")
    args = parser.parse_args()
    ttf, woff2 = build(args.output)
    print(ttf)
    print(woff2)
    if args.specimen:
        print(write_specimen(woff2))
