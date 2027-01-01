# ZRO-87 v0.101 review checks

| Check | Result |
| --- | --- |
| OpenType Sanitizer | Accepted the desktop TTF and web WOFF2. |
| Character coverage | Verified 107 encoded characters, including all 95 printable ASCII characters and typographic quotes, dashes, and other campaign marks. |
| OpenType metadata | Verified Veyminore manufacturer, ZRO-87 family, Heavy Slanted style, license, weight, oblique designation, and consistent desktop and web glyph metrics. |
| HarfBuzz | Shaped seven specimen strings without missing glyphs. Compared kerning on and off for `AV` (−105 units), `To` (−90), and `Yo` (−105). |
| Clean builds | Two builds in separate output directories produced identical TTF and WOFF2 files and matched the candidate files. |
| Reference silhouettes | Compared all 52 rasterized font letters with their matching reference silhouettes at approximately the source size. Cropped silhouettes were aligned up to three pixels. The minimum intersection-over-union was 97.4% and the median was 98.2%. |
| Reference spacing | Measured the change in left ink edge position across all 48 adjacent pairs at the PNG’s scale. Mean absolute error fell from 9.30 px in v0.100 to 0.37 px in v0.101. Maximum error fell from 30 px to 1 px. |
| Windows GDI+ | Loaded the TTF from a private font collection and resolved the family as ZRO-87 Heavy Slanted. |
| Microsoft Edge | Loaded the embedded WOFF2 from the offline specimen at 1280 px and 390 px. Verified that editing the sample and changing its size updates the preview. |
| FontBakery OpenType profile | 28 passed, 24 skipped, and one check reported `missing-roman`. That check pairs slanted fonts with an upright companion. The approved scope is one slanted face. Excluding that check gave 28 passed, 24 skipped, zero failures. |

## Candidate hashes

```text
0ea010190e684507503a6fc0fefc8667c788df3c4579debb6c1cc643b313d6e3  ZRO-87-HeavySlanted.ttf
85159c1e3169426ec2b92640be8d4b274be34ae1a14b86aabd183d9ecab9fb44  ZRO-87-HeavySlanted.woff2
```

## Open review

Owner approval of the letterforms and spacing is pending. Platform testing covered the binaries and Edge specimen. Broader app and operating system testing remains open.
