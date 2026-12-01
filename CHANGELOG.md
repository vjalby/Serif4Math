# Changelog

## 0.11 (2026-12-01)

**Fonts**: unchanged (still 0.10).

**Package** (`serif4math.sty`)

- `\boldmath` now uses the optical sizes of `Serif4Math-Bold.otf`: subscripts and second-level subscripts take the SmText and Caption Bold designs, as in normal math, instead of the reduced Bold design. The bold font is set with `version=bold` rather than `BoldFont`, which only gave optical sizes to the regular font.
- Option `text`: in `\boldmath`, `\mathrm`, `\mathbf` and the operators (`\sin`, `\operatorname`) are set in Source Serif 4 Bold and `\mathit` in Bold Italic. They were in Computer Modern bold.
- Option `text`: Source Serif 4 is loaded under its TeX Live file names only (`SourceSerif4-RegularIt.otf` for the italic).
- Engine check with `iftex` (`\RequireTUTeX`): under pdfLaTeX, compilation stops at once with a short message.

**Documentation**

- README, new section “Another text font”: without the `text` option, load `serif4math`, then `\setmainfont` and `\setboldmathrm`, and why.

## 0.10 (2026-11-29)

First public version.

**Fonts** (`Serif4Math-Regular.otf`, `Serif4Math-Bold.otf`)

- STIX Two Math 2.13, with the Latin letters, digits and common punctuation of Source Serif 4 (4.005):
  math italic (`\symit`, with ı, ȷ, ℓ, ℏ, ħ), upright (`\symup`), bold (`\symbfup`), bold italic (`\symbfit`) and bold digits.
- Source Serif 4 optical sizes for subscripts: SmText (first level) and Caption (second level), as `ssty` variants.
- Spacing tuned for Source Serif: side bearings and italic corrections of the italic letters, cut-ins for the subscripts of V, W and Y.
- Modified STIX MATH constants: lower subscripts and higher superscripts, text-style fractions closer to the bar and more room in display style, radical index higher, with more space before it and tucked further over the radical sign (values in the README, “Changes to STIX Two Math”).
- Bold weight for `\boldmath`: Source Serif 4 Bold and Bold Italic, real STIX bold glyphs for Greek, script and fraktur, other STIX symbols emboldened.
- Script letters as in STIX: roundhand by default, chancery in stylistic set `ss01`.
- Added glyphs: the `amssymb` variants missing from STIX's encoding (`\lvertneqq`, `\varsubsetneq`, `\shortmid`…), the mathtools colon symbols as single glyphs, and ≝ with "def" in Source Serif 4.

**Package** (`serif4math.sty`)

- Loads `unicode-math` and the two fonts; `\mathcal` in chancery, `\mathscr` in roundhand.
- Defines the commands of the added symbols, whatever the loading order of `amssymb` or `mathtools`.
- Option `text`: Source Serif 4 as the text font too (italic found under its TeX Live name, `SourceSerif4-RegularIt.otf`, or its Adobe name, `SourceSerif4-It.otf`).
- Stops with a clear error under pdfLaTeX.

## 0.01–0.09 (2026-11-29)

Development versions, not published.
