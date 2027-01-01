# ZRO-87 v1.000 release audit

| Check | Result |
| --- | --- |
| OpenType Sanitizer | Accepted the desktop TTF and web WOFF2. |
| UFO source | UFOLint passed all 108 glyph files and the UFO structure. |
| Character coverage | Verified 107 encoded characters, including all 95 printable ASCII characters and typographic quotes, dashes, and other campaign marks. |
| OpenType metadata | Verified v1.000, Veyminore manufacturer, ZRO-87 family, Heavy Slanted style, OFL 1.1 license, weight, slant, and matching desktop and web metrics. |
| Release comparison | Compared all 108 glyphs with v0.101. The contours and GPOS kerning are identical. Six math signs were centered on a common 475-unit advance. Both formats include TrueType smart dropout control. |
| Reference fidelity | The v0.101 alphabet geometry and spacing carry through to v1.000. The prior comparison of all 52 letters measured minimum 97.4% and median 98.2% silhouette overlap. Across all 48 adjacent pairs the average spacing error was 0.37 px and the maximum was 1 px at the PNG’s scale. |
| HarfBuzz | Shaped seven specimen strings without missing glyphs. Kerning adjustments were −105 units for `AV`, −90 for `To`, and −105 for `Yo`. |
| Windows GDI+ | Loaded the desktop font into a private collection and confirmed the family as ZRO-87 Heavy Slanted. All outlines fit the Windows vertical metrics. |
| Browser specimen | Chrome, Edge, and Firefox loaded the embedded WOFF2 and the comparison image at 1280 px and 390 px. Verified the sample text and size controls. Edge also loaded the specimen directly from disk. |
| Reproducibility | Two clean builds produced byte-identical TTF and WOFF2 files and matched the release binaries. |
| FontBakery Universal profile | 73 passed, 50 skipped, 3 informational findings, zero warnings, and one `missing-roman` result from the upright-companion check. Excluding that check produced zero failures. The release scope is one slanted face. |

The [SHA-256 manifest](dist/SHA256SUMS) records the two release binaries. Platform coverage includes Windows font loading and the three browsers listed above.
