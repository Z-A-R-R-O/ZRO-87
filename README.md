# ZRO-87 Heavy Slanted

ZRO-87 is a Veyminore display face for headlines, posters, campaigns, and wordmarks. Version 1.000 is the first stable release. It follows the original PNG’s heavy, condensed, slanted forms and covers 107 characters for English campaign text.

- [Open the live interactive specimen](https://z-a-r-r-o.github.io/ZRO-87/). Compare the original and rendered alphabets, then try a headline at different sizes.
- [Open the offline specimen](specimen/index.html).
- [Desktop TTF](dist/ZRO-87-HeavySlanted.ttf) and [web WOFF2](dist/ZRO-87-HeavySlanted.woff2).
- [Editable UFO source](sources/ZRO-87-HeavySlanted.ufo) and [reference notes](reference/README.md).
- [Release audit](VALIDATION.md), [SHA-256 manifest](dist/SHA256SUMS), and [SIL Open Font License 1.1](OFL.txt).

## Build on Windows

Use Python 3.13. The build compiles the editable UFO source and uses a fixed timestamp.

```powershell
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
.venv/Scripts/python.exe tools/build.py --specimen
.venv/Scripts/python.exe tools/verify.py
```

Edit the UFO to change the font. It contains the outlines, spacing, and kerning. The reference import and symbol drawings are in `tools/draw_source.py` and `tools/symbols.py`. To recreate the starting source, run `tools/draw_source.py --output <new-path.ufo>` with the pinned environment and the supplied PNG.

Version 1.000 preserves the reviewed v0.101 alphabet design and kerning. It aligns the six math sign advances and enables TrueType smart dropout control.
