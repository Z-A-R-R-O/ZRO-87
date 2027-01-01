"""Build an editable initial UFO from the owner’s raster and original symbol drawings."""

import hashlib
import math
import string
from pathlib import Path

import cv2
import numpy as np
from fontTools import agl
from fontTools.pens.basePen import BasePen
from fontTools.svgLib.path import parse_path
from PIL import Image
from ufoLib2 import Font

from symbols import SYMBOLS


ROOT = Path(__file__).resolve().parents[1]
RASTER = ROOT / "reference" / "alphabet.png"
SOURCE = ROOT / "sources" / "ZRO-87-HeavySlanted.ufo"
EXPECTED_RASTER = "2ade81db74bb8bf42b34fc9f81fdeb458fdec550961395bb5885d7f3247a9722"
ROWS = (
    ("ABCDEFGHIJKLM", 0, 290, 272, 4.0),
    ("NOPQRSTUVWXYZ", 290, 545, 504, 3.91),
    ("abcdefghijklm", 545, 780, 731, 4.0),
    ("nopqrstuvwxyz", 780, 1024, 940, 4.0),
)
LEAN = 0.22
MATH_SIGNS = "+<=>×−"
CREATED = "2027/01/01 00:00:00"


def glyph_name(char):
    return agl.UV2AGL.get(ord(char), f"uni{ord(char):04X}")


def alphabet_shapes():
    if hashlib.sha256(RASTER.read_bytes()).hexdigest() != EXPECTED_RASTER:
        raise ValueError("Alphabet reference checksum has changed")
    pixels = np.asarray(Image.open(RASTER).convert("L"))
    ink = 255 - pixels
    _, labels, stats, _ = cv2.connectedComponentsWithStats(
        (pixels < 140).astype(np.uint8), connectivity=8
    )
    for letters, top, bottom, baseline, scale in ROWS:
        components = sorted(
            (int(x), int(y), index)
            for index, (x, y, _, _, area) in enumerate(stats)
            if index and top <= y < bottom and area > 50
        )
        if letters.startswith("a"):
            dots = [component for component in components if stats[component[2], 4] < 2500]
            components = [component for component in components if component not in dots]
        else:
            dots = []
        if len(components) != len(letters):
            raise ValueError(f"Found {len(components)} components for {letters}")
        for char, (_, _, index) in zip(letters, components, strict=True):
            ids = [index]
            if char in "ij":
                ids.append(dots["ij".index(char)][2])
            glyph_mask = np.isin(labels, ids).astype(np.uint8)
            x, y, width, height = cv2.boundingRect(glyph_mask)
            padding = 4
            x -= padding
            y -= padding
            crop = np.s_[y:y+height+2*padding, x:x+width+2*padding]
            own = glyph_mask[crop]
            other = (labels[crop] != 0) & (own == 0)
            # Keep the antialiased edge of this letter, even when its
            # slant makes the neighboring letter's bounding box overlap.
            own_distance = cv2.distanceTransform(1 - own, cv2.DIST_L2, cv2.DIST_MASK_PRECISE)
            other_distance = cv2.distanceTransform(
                (~other).astype(np.uint8), cv2.DIST_L2, cv2.DIST_MASK_PRECISE
            )
            isolated = np.where(own_distance < other_distance, ink[crop], 0).astype(np.uint8)
            upsample = 4
            enlarged = cv2.resize(
                isolated, None, fx=upsample, fy=upsample, interpolation=cv2.INTER_CUBIC
            )
            smooth = cv2.GaussianBlur(enlarged, (0, 0), sigmaX=2.4)
            cutoff = (smooth >= 128).astype(np.uint8)
            yield char, contour_points(cutoff, scale / upsample, (baseline-y)*scale, 3.4), x*scale


def contour_points(mask, scale, top, tolerance):
    contours, _ = cv2.findContours(mask, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    contours = sorted(contours, key=lambda contour: -abs(cv2.contourArea(contour)))
    return [
        [(int(x) * scale, top - int(y) * scale)
         for [[x, y]] in cv2.approxPolyDP(contour, tolerance, True)]
        for contour in contours if abs(cv2.contourArea(contour)) >= 12
    ]


class SamplePen(BasePen):
    """Sample hand-drawn SVG paths for variable-width strokes and boolean union."""

    def __init__(self):
        super().__init__()
        self.paths = []

    def _moveTo(self, point):
        self.paths.append([point])

    def _lineTo(self, point):
        self.paths[-1].append(point)

    def _qCurveToOne(self, control, end):
        start = self.paths[-1][-1]
        for step in range(1, 25):
            t = step / 24
            u = 1 - t
            self._lineTo(tuple(u*u*a + 2*u*t*b + t*t*c for a, b, c in zip(start, control, end)))

    def _curveToOne(self, control1, control2, end):
        start = self.paths[-1][-1]
        for step in range(1, 33):
            t = step / 32
            u = 1 - t
            self._lineTo(tuple(u**3*a + 3*u*u*t*b + 3*u*t*t*c + t**3*d
                               for a, b, c, d in zip(start, control1, control2, end)))

    def _closePath(self):
        self._lineTo(self.paths[-1][0])

    def _endPath(self):
        pass


def symbol_shape(parts):
    canvas = np.zeros((1150, 1170), dtype=np.uint8)
    origin = np.array((180, 875))
    for part in parts:
        path, *brush = part
        pen = SamplePen()
        parse_path(path, pen)
        if not brush:
            polygons = [np.rint(origin + np.array(path) * (1, -1)).astype(np.int32)
                        for path in pen.paths]
            part_mask = np.zeros_like(canvas)
            cv2.fillPoly(part_mask, polygons, 1)
            canvas |= part_mask
            continue
        rx, ry = brush
        for path in pen.paths:
            first = path[0]
            for last in path[1:] or [first]:
                steps = max(1, math.ceil(math.dist(first, last) / 8))
                for step in range(steps + 1):
                    t = step / steps
                    cx, cy = np.rint(origin + np.array((
                        first[0] + (last[0] - first[0]) * t,
                        -first[1] - (last[1] - first[1]) * t,
                    ))).astype(int)
                    cv2.ellipse(canvas, (cx, cy), (rx, ry), 0, 0, 360, 1, -1)
                first = last
    return [
        [(x + LEAN*y, y) for x, y in contour]
        for contour in contour_points(canvas, 1, int(origin[1]), 2.4)
    ]


def delta(a, b):
    return b[0] - a[0], b[1] - a[1]


def unit(vector):
    scale = math.hypot(*vector)
    return tuple(value / scale for value in vector) if scale else (0, 0)


def tangent(previous, point, following):
    incoming = unit(delta(previous, point))
    outgoing = unit(delta(point, following))
    if sum(a*b for a, b in zip(incoming, outgoing)) < 0.48:
        return None
    return unit(tuple(a+b for a, b in zip(incoming, outgoing)))


def control_point(point, direction, segment, length):
    cross = abs(direction[0]*segment[1] - direction[1]*segment[0])
    # Prevent a rounded join from bending a long straight stem.
    if cross > 0:
        length = min(length, 4.5 / cross)
    return tuple(round(x + d*length) for x, d in zip(point, direction))


def draw_contour(pen, points):
    if len(points) < 3:
        return
    tangents = [tangent(points[i-1], point, points[(i+1) % len(points)])
                for i, point in enumerate(points)]
    pen.moveTo(points[0])
    for i, a in enumerate(points):
        following = (i+1) % len(points)
        b = points[following]
        if a == b:
            continue
        forward = unit(delta(a, b))
        in_dir = tangents[i] or forward
        out_dir = tangents[following] or forward
        if all(abs(u-v) < 0.015 and abs(u-w) < 0.015
               for u, v, w in zip(forward, in_dir, out_dir)):
            pen.lineTo(b)
            continue
        length = math.dist(a, b) / 3
        control1 = control_point(a, in_dir, forward, length)
        control2 = control_point(b, (-out_dir[0], -out_dir[1]), forward, length)
        pen.curveTo(control1, control2, b)
    pen.closePath()


def add_glyph(font, char, contours, margin):
    glyph = font.newGlyph(glyph_name(char))
    glyph.unicodes = [ord(char)]
    left = min(x - LEAN*y for contour in contours for x, y in contour)
    right = max(x - LEAN*y for contour in contours for x, y in contour)
    shift = margin - left
    glyph.width = round(right - left + 2*margin)
    pen = glyph.getPen()
    placed = [[(round(x + shift), round(y)) for x, y in contour] for contour in contours]
    for contour in placed:
        draw_contour(pen, contour)
    return placed, shift


def align_math_widths(font):
    signs = [font[glyph_name(char)] for char in MATH_SIGNS]
    width = max(glyph.width for glyph in signs)
    for glyph in signs:
        glyph.move((round((width - glyph.width) / 2), 0))
        glyph.width = width


def profile(contours):
    """Get outer intersections after removing the common forward lean."""
    samples = {}
    for height in range(-120, 760, 12):
        xs = []
        for contour in contours:
            for a, b in zip(contour, contour[1:] + contour[:1]):
                if min(a[1], b[1]) <= height < max(a[1], b[1]):
                    t = (height - a[1]) / (b[1] - a[1])
                    xs.append(a[0] + t*(b[0] - a[0]) - LEAN*height)
        if xs:
            samples[height] = min(xs), max(xs)
    return samples


def reference_advances(origins):
    """Recover design-unit spacing between each pair shown in the PNG."""
    return {
        (left, right): origins[right] - origins[left]
        for letters, *_ in ROWS
        for left, right in zip(letters, letters[1:])
    }


def add_kerning(font, outlines, measured_advances):
    profiles = {char: profile(points) for char, points in outlines.items()}
    pairs = set()
    for left, rights in {
        "A": "CTUVWYvwy", "D": "AVWY", "F": "Aaeioruy.,", "K": "OTY",
        "L": "CTUVWYtvwy", "O": "ATVWXY", "P": "Aaeo.,",
        "R": "OTVWY", "T": "ACGOSWZacdeghmnopqrsuvwy.,:;", "U": "A",
        "V": "ACGOacdeghopqrsuy.,", "W": "ACGOacdeghopqrsuy.,",
        "X": "CO", "Y": "ACGOSacdeghmnopqrsuy.,:;", "f": "ait.,’",
        "r": "acdegoq.,’", "v": "aegos.,", "w": "aegos.,", "y": "aegos.,",
        "’": "adgost", "“": "AT", "‘": "AT", "7": ".,", "1": "147",
    }.items():
        pairs.update((left, right) for right in rights)
    for left, right in sorted(pairs | measured_advances.keys()):
        lprof, rprof = profiles[left], profiles[right]
        width = font[glyph_name(left)].width
        gaps = [width + rprof[height][0] - lprof[height][1] for height in lprof.keys() & rprof.keys()]
        if not gaps:
            continue
        if (left, right) in measured_advances:
            # Preserve the reference's tighter spacing without introducing
            # contacts where the sampled outlines are almost touching.
            desired = measured_advances[(left, right)] - width
            adjustment = max(math.ceil(10 - min(gaps)), round(desired))
            if adjustment:
                font.kerning[(glyph_name(left), glyph_name(right))] = adjustment
        else:
            adjustment = max(-105, 5 * round((34 - min(gaps)) / 5))
            if adjustment <= -10:
                font.kerning[(glyph_name(left), glyph_name(right))] = adjustment


def new_font():
    font = Font()
    info = font.info
    info.familyName = "ZRO-87"
    info.styleName = "Heavy Slanted"
    info.styleMapFamilyName = "ZRO-87 Heavy Slanted"
    info.styleMapStyleName = "regular"
    info.unitsPerEm = 1000
    info.capHeight = 724
    info.xHeight = 520
    info.ascender = 787
    info.descender = -250
    info.italicAngle = -12.4
    info.versionMajor = 1
    info.versionMinor = 0
    info.openTypeHeadCreated = CREATED
    info.openTypeOS2WeightClass = 900
    info.openTypeOS2WidthClass = 3
    info.openTypeOS2VendorID = "VEYM"
    info.openTypeOS2Type = []
    info.openTypeOS2Selection = [7, 9]
    info.openTypeHheaAscender = 835
    info.openTypeHheaDescender = -270
    info.openTypeHheaLineGap = 0
    info.openTypeOS2TypoAscender = 835
    info.openTypeOS2TypoDescender = -270
    info.openTypeOS2TypoLineGap = 0
    info.openTypeOS2WinAscent = 905
    info.openTypeOS2WinDescent = 300
    info.openTypeNameManufacturer = "Veyminore"
    info.openTypeNameDesigner = "Veyminore"
    info.openTypeNameLicense = "SIL Open Font License, Version 1.1"
    info.openTypeNameLicenseURL = "https://openfontlicense.org/"
    info.copyright = "Copyright 2027 The ZRO-87 Project Authors."
    info.trademark = "ZRO-87 is part of the Veyminore Type System."
    info.postscriptFontName = "ZRO-87-HeavySlanted"
    info.postscriptFullName = "ZRO-87 Heavy Slanted"
    info.postscriptWeightName = "Heavy"
    info.postscriptUnderlinePosition = -105
    info.postscriptUnderlineThickness = 62
    return font


def main():
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=SOURCE)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Output exists. Choose a fresh directory to preserve edited source.")
    font = new_font()
    notdef = font.newGlyph(".notdef")
    notdef.width = 575
    pen = notdef.getPen()
    draw_contour(pen, [(45, 0), (530, 0), (530, 694), (45, 694)])
    draw_contour(pen, [(126, 80), (126, 614), (449, 614), (449, 80)])
    for char in (" ", "\u00a0"):
        space = font.newGlyph(glyph_name(char))
        space.unicodes = [ord(char)]
        space.width = 235
    outlines = {}
    origins = {}
    for char, contours, reference_x in alphabet_shapes():
        outlines[char], shift = add_glyph(font, char, contours, 20)
        origins[char] = reference_x - shift
    for char, parts in SYMBOLS.items():
        contours = symbol_shape(parts)
        if not contours:
            raise ValueError(f"No contours for {char!r}")
        outlines[char], _ = add_glyph(font, char, contours, 25)
    required = set(string.printable[:95])
    missing = required - set(outlines) - {" "}
    if missing:
        raise ValueError(f"Missing ASCII characters: {sorted(missing)}")
    align_math_widths(font)
    add_kerning(font, outlines, reference_advances(origins))
    font.glyphOrder = [".notdef"] + [
        glyph.name for glyph in sorted((g for g in font if g.unicodes), key=lambda g: g.unicodes[0])
    ]
    font.save(args.output, formatVersion=3)


if __name__ == "__main__":
    main()
