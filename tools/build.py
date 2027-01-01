"""Compile desktop and web fonts from the checked-in UFO."""

import argparse
import base64
import os
from pathlib import Path

from fontTools.misc.timeTools import timestampSinceEpoch
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables.ttProgram import Program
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
    # Enable smart dropout control for monochrome and legacy rasterizers.
    prep = newTable("prep")
    prep.program = Program()
    prep.program.fromAssembly(["PUSHW[ ] 511", "SCANCTRL[ ]", "PUSHB[ ] 4", "SCANTYPE[ ]"])
    compiled["prep"] = prep
    compiled["maxp"].maxStackElements = max(compiled["maxp"].maxStackElements, 1)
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
    assets = {
        "__WOFF2__": woff2,
        "__REFERENCE__": ROOT / "reference" / "alphabet.png",
    }
    for placeholder, path in assets.items():
        if html.count(placeholder) != 1:
            raise ValueError(f"Specimen template requires exactly one {placeholder} placeholder")
        data = base64.b64encode(path.read_bytes()).decode("ascii")
        html = html.replace(placeholder, data)
    destination = template.with_name("index.html")
    destination.write_text(html, encoding="utf-8", newline="\n")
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
