"""Validate the ZRO-87 candidate and compare independent builds."""

import hashlib
import string
from pathlib import Path
from tempfile import TemporaryDirectory

import ots
import uharfbuzz as hb
from fontTools.ttLib import TTFont

from build import BASENAME, ROOT, build


SAMPLES = (
    "ABCDEFGHIJKLM NOPQRSTUVWXYZ",
    "abcdefghijklm nopqrstuvwxyz",
    "0123456789",
    "DON’T MISS OUT! 24 HOURS ONLY.",
    "Good Rush",
    "“What’s next?” — $24.99 (20% off)",
    "AVATAR, TODAY, WAY, To, Ty, Yo",
)
REQUIRED = set(string.printable[:95] + "\u00a0‘’“”–—…×−•·")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def shape(font, text, kern=True):
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    hb.shape(font, buffer, {"kern": kern})
    glyphs = [glyph.codepoint for glyph in buffer.glyph_infos]
    advance = sum(position.x_advance for position in buffer.glyph_positions)
    return glyphs, advance


def inspect(ttf, woff2, temporary):
    for path in ttf, woff2:
        ots.sanitize(str(path), str(temporary / (path.stem + f"-{path.suffix[1:]}.ttf")),
                     check=True, capture_output=True)
    with TTFont(ttf) as desktop, TTFont(woff2) as web:
        cmap = desktop.getBestCmap()
        require(cmap == web.getBestCmap(), "Desktop and web mappings differ")
        require(set(map(ord, REQUIRED)) == cmap.keys(), "Campaign coverage differs from scope")
        require(desktop["name"].getDebugName(5) == "Version 1.000", "Wrong release version")
        require(desktop["name"].getDebugName(16) == "ZRO-87", "Wrong family name")
        require(desktop["name"].getDebugName(17) == "Heavy Slanted", "Wrong style name")
        require(desktop["name"].getDebugName(8) == "Veyminore", "Wrong manufacturer")
        require(desktop["name"].getDebugName(13) == "SIL Open Font License, Version 1.1",
                "Missing license metadata")
        require(desktop["post"].italicAngle < 0 and desktop["OS/2"].usWeightClass == 900,
                "Wrong slant or weight metadata")
        require(desktop["OS/2"].fsSelection & (1 << 9), "Missing oblique flag")
        require("fvar" not in desktop and "GPOS" in desktop, "Expected a kerned static face")
        dropout = bytes.fromhex("B8 01 FF 85 B0 04 8D")
        for font in desktop, web:
            require("prep" in font and font["prep"].program.getBytecode() == dropout,
                    "Missing TrueType smart dropout control")
        math_widths = {desktop["hmtx"][cmap[ord(char)]][0] for char in "+<=>×−"}
        require(math_widths == {475}, "Math signs have inconsistent advances")
        require(desktop.getGlyphOrder() == web.getGlyphOrder(), "Web glyph order differs")
        require(desktop["hmtx"].metrics == web["hmtx"].metrics, "Web glyph metrics differ")
        for char in REQUIRED - {" ", "\u00a0"}:
            require(desktop["glyf"][cmap[ord(char)]].numberOfContours > 0,
                    f"Missing contours for U+{ord(char):04X}")
        print(f"OpenType Sanitizer accepted both files. Verified {len(cmap)} encoded characters.")
    font = hb.Font(hb.Face(ttf.read_bytes()))
    for sample in SAMPLES:
        glyphs, advance = shape(font, sample)
        require(0 not in glyphs and len(glyphs) == len(sample) and advance > 0,
                f"Missing glyphs or unexpected shaping for {sample!r}")
    for sample in ("AV", "To", "Yo"):
        unkerned = shape(font, sample, kern=False)[1]
        kerned = shape(font, sample)[1]
        require(kerned < unkerned, f"{sample} did not tighten with kerning")
        print(f"HarfBuzz {sample} kerning adjustment {kerned-unkerned} units.")
    print(f"HarfBuzz shaped {len(SAMPLES)} specimen strings without missing glyphs.")


def main():
    with TemporaryDirectory() as directory:
        temporary = Path(directory)
        first = build(temporary / "first")
        second = build(temporary / "second")
        local = (ROOT / "dist" / f"{BASENAME}.ttf", ROOT / "dist" / f"{BASENAME}.woff2")
        inspect(*local, temporary)
        for a, b, actual in zip(first, second, local, strict=True):
            data = a.read_bytes()
            require(data == b.read_bytes(), f"Two clean builds differ for {a.name}")
            require(data == actual.read_bytes(), f"Packaged output differs for {a.name}")
            print(f"Reproducible SHA-256 {hashlib.sha256(data).hexdigest()}  {a.name}")


if __name__ == "__main__":
    main()
