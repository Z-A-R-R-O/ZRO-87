# ZRO-87 Heavy Slanted

ZRO-87 is a Veyminore display face for headlines, posters, campaigns, and wordmarks. The v0.101 review candidate follows the owner’s alphabet specimen closely and includes English campaign characters. The alphabet uses revised contours and pair spacing measured against the PNG.

- [Open the offline specimen](specimen/index.html). Compare the original and rendered alphabets side by side, then enter a headline and change its size.
- [Desktop TTF](dist/ZRO-87-HeavySlanted.ttf) and [web WOFF2](dist/ZRO-87-HeavySlanted.woff2).
- [Editable UFO source](sources/ZRO-87-HeavySlanted.ufo) and [reference notes](reference/README.md).
- [Verification results](VALIDATION.md) and [SIL Open Font License 1.1](OFL.txt).

## Build on Windows

Use Python 3.13. The build compiles the editable UFO source and uses a fixed timestamp.

```powershell
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
.venv/Scripts/python.exe tools/build.py --specimen
.venv/Scripts/python.exe tools/verify.py
```

Edit the UFO for design changes. The source captures the smoothed outlines, sidebearings, and kerning. The reference import and original symbol drawings are in `tools/draw_source.py` and `tools/symbols.py`. To reproduce that starting source, run `tools/draw_source.py --output <new-path.ufo>` with the pinned environment and the supplied PNG.

## Release review

Review the specimen’s 52 letterforms against the PNG and read the campaign and wordmark samples at display sizes. Owner design sign-off remains open for v0.101.
