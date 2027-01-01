# ZRO-87 v0.100 review checks

| Check | Result |
| --- | --- |
| OpenType Sanitizer | Accepted the desktop TTF and web WOFF2. |
| Character coverage | Verified 107 encoded characters, including all 95 printable ASCII characters and typographic quotes, dashes, and other campaign marks. |
| OpenType metadata | Verified Veyminore manufacturer, ZRO-87 family, Heavy Slanted style, license, weight, oblique designation, and consistent desktop and web glyph metrics. |
| HarfBuzz | Shaped seven specimen strings without missing glyphs. Compared kerning on and off for `AV` (−105 units), `To` (−85), and `Yo` (−105). |
| Clean builds | Two builds in separate output directories produced identical TTF and WOFF2 files and matched the candidate files. |
| Reference silhouettes | Compared all 52 rasterized font letters with their matching reference silhouettes at approximately the source size. Cropped silhouettes were aligned up to three pixels. The minimum intersection-over-union was 97.2% and the median was 97.9%. |
| Windows GDI+ | Loaded the TTF from a private font collection and resolved the family as ZRO-87 Heavy Slanted. |
| Microsoft Edge | Loaded the embedded WOFF2 from the offline specimen at 1280 px and 390 px. Verified that editing the sample and changing its size updates the preview. |
| FontBakery OpenType profile | 28 passed, 24 skipped, and one check reported `missing-roman`. That check pairs slanted fonts with an upright companion. The approved scope is one slanted face. Excluding that check gave 28 passed, 24 skipped, zero failures. |

## Candidate hashes

```text
6701c82aed873a56975aa5b7530c5177be7ac023174cca0e82325b6849d9b4a3  ZRO-87-HeavySlanted.ttf
608c25e838f0452550efe06da450768f3904e55437413ce9e934433f3168c6b0  ZRO-87-HeavySlanted.woff2
```

## Open review

Owner approval of the letterforms and spacing is pending. Platform testing covered the binaries and Edge specimen. Broader app and operating system testing remains open.
