# Changelog

## 0.9 (2026-12-23)

**Fonts** (`Serif4Math-Regular.otf`, `Serif4Math-Bold.otf`)

New changes to STIX Two Math, in both weights:

- `\Vert` (‖): the sizes follow those of `|`. `\big\Vert`, `\Big\Vert` and medium-sized `\left\Vert`…`\right\Vert` are shorter than before.
- `\Vvert` (⦀): redrawn to match ‖ (weight, spacing and height), slightly lighter and narrower. It is now extensible, with the same sizes as `|` and ‖.
- `\lBrack` and `\rBrack` (⟦ ⟧): extensible beyond their largest size, like the square brackets.
- `/` and `\backslash`: twelve large sizes with the same heights as the brackets, instead of four. `\big/`, `\Big/` and `\bigg/` are a little smaller, `\Bigg/` a little larger. The base size is unchanged.
- Italic capital Rho and Theta symbol (`\symit{\Rho}`, `\symit{\varTheta}`): their script-size glyphs are exchanged, in the Regular (the Bold uses the bold Greek).
- Extensible arrows →, ↔ and ↦: the head overlaps the shaft.

Formulas that use these symbols may be set slightly differently. No other change: 22 glyphs are added at the end of the font, without code points; the glyph order and the code points are kept.

**Package** (`serif4math.sty`, `lum-serif4math.sty`, `tuserif4math*.fd`): the code is unchanged; copyright and maintenance notices added.

**Documentation**: README and user guide updated. The copyright holder of Serif4Math is now named as Vincent Jalby.

## 0.14a (2026-12-09)

**Fonts**: unchanged (still 0.14).

**Package** (`serif4math.sty`)

- Font loading reordered: with `unicode-math`, the math fonts are set right after the package, then the `text` option sets the text font. The output is unchanged.

**Documentation**: new user guide, `doc/serif4math.pdf` (source `doc/serif4math.tex`). README: `luaotfload-tool --update` is not needed after installation.

## 0.14 (2026-12-06)

**Fonts** (`Serif4Math-Regular.otf`, `Serif4Math-Bold.otf`)

- Three pieces of the STIX extensible arrows are encoded, for the arrows that `amsmath` and `mathtools` assemble (`\xmapsto`, `\xhookrightarrow`, `\xhookleftarrow`): U+E420 the bar of ↦, U+E421 and U+E422 the hooks of ↪ and ↩. The bar is a copy of the STIX piece with a smaller advance width, so that `\xmapsto` has no gap and `\xmapsto{}` is as wide as ↦. No other change: glyph order (the new glyph is the last), outlines, metrics and MATH table as in 0.13.

**Package** (`serif4math.sty`)

- `\mapstochar`, `\lhook` and `\rhook` use these glyphs. They were left to the old positions: with `unicode-math`, `\xmapsto` began with a 7 and the hooks were those of Computer Modern; with `lua-unicode-math`, all three were Computer Modern pieces.
- `\nuparrow` and `\ndownarrow` (`mathtools`) work when `mathtools` is loaded before the package. They stopped with an error (“constructed from \nrightarrow, which is not provided”).
- With `lum`: `\eth` (and ð typed in math), € typed in math (and `\euro`), `\digamma` and `\Digamma` work. `lua-unicode-math` 0.11 gives ð and € no math code (€ came from Latin Modern), defines `\digamma` only in its own `amssymb` and does not define `\Digamma` (`unicode-math` does).
- `amsfonts` loaded before the package gives a warning that it is not needed, like `amssymb`. Requested after the package, it is not loaded, with a warning: it replaced `\hbar`, `\ulcorner`, `\urcorner`, `\llcorner`, `\lrcorner`, `\widehat` and `\widetilde` with glyphs of the AMS fonts. With `lum`, it is loaded (the `lua-unicode-math` version is harmless).

- New option `lum`: `lua-unicode-math` instead of `unicode-math` (LuaLaTeX only, `lua-unicode-math` 0.11 or later). Same `text` option and same added commands. `\mathcal` and `\mathscr` use the variation sequences of the fonts 0.13; `\boldmath` uses `Serif4Math-Bold.otf` with its optical sizes. `amsmath` is not loaded automatically in this mode, as with `lua-unicode-math` alone.
- The `lum` option is set automatically when `lua-unicode-math` is already loaded. It is ignored, with a warning, when `unicode-math` is already loaded, and with XeLaTeX.
- `latexsym` loaded before the package gives a warning that it is not needed (it is harmless).
- With `lum`, `amssymb`, `amsfonts` and `latexsym` give the same warning when loaded before, with `lua-unicode-math` named in the message, and `amssymb` requested after is not loaded. `latexsym` requested after is not loaded either, with a warning: it replaced `\mho`, `\Join`, `\sqsubset` and `\sqsupset` with the glyphs of its own font.
- Needs the fonts 0.14.

**New files** for the `lum` option: `lum-serif4math.sty`, which only sets Serif4Math as the math font of `lua-unicode-math` (like the `lum-*` packages of `lua-unicode-math`, it can be used alone), and its font definition files `tuserif4math.fd`, `tuserif4math-sf.fd`, `tuserif4math-ssf.fd`.

**Documentation**: README section “With lua-unicode-math”; section “amsmath, mathtools, amssymb and latexsym”: `amsfonts`, and `amsmath` loaded before the package with `lum` too. `tests/serif4math-example.tex`: a fuller one-page example.

## 0.13 (2026-12-01)

**Fonts** (`Serif4Math-Regular.otf`, `Serif4Math-Bold.otf`)

- Unicode variation sequences for the script letters: the letter followed by U+FE00 gives the chancery, followed by U+FE01 the roundhand. Unicode standardizes them for the 26 capitals; they are also provided for the lowercase and bold script. With `lua-unicode-math`, `\symcal` and `\symscr` therefore give the two styles.
- The chancery glyphs reached through these sequences get the optical sizes of subscripts (`ssty`) and the dotless forms (`dtls`).
- No other change: glyphs, glyph order, metrics and MATH table as in 0.12. With `serif4math.sty` (`unicode-math`), the output is the same as with 0.12.

**Package** (`serif4math.sty`): unchanged apart from the version number.

## 0.12 (2026-12-01)

**Fonts** (`Serif4Math-Regular.otf`, `Serif4Math-Bold.otf`)

- The small set minus of STIX (`uni2216.var`, until now reachable only through `cv04`) is encoded at U+E40A, after the other `amssymb` variants. No other change: outlines and MATH table as in 0.11.

**Package** (`serif4math.sty`)

- `\smallsetminus` uses this glyph. The `unicode-math` version is built with `\rotatebox` and stops with an error unless `graphicx` is loaded.
- Defines the `amssymb` names that `unicode-math` lacks (`\square`, `\blacksquare`, `\lozenge`, `\blacklozenge`, `\circledS`, `\circledR`, `\centerdot`, `\doublecap`, `\doublecup`, `\circlearrowleft`, `\circlearrowright`, `\restriction`, `\dashrightarrow`, `\dashleftarrow`, `\dasharrow`, `\thicksim`, `\thickapprox`, `\varpropto`, `\doteqdot`, `\llless`, `\gggtr`, `\ntriangleleft`, `\ntriangleright`, `\smallfrown`, `\smallsmile`) and the `latexsym` names (`\Box`, `\Diamond`, `\lhd`, `\rhd`, `\unlhd`, `\unrhd`, `\leadsto`), with Serif4Math glyphs.
- `amssymb` is no longer needed. Loaded before `serif4math`, it gives a warning; requested after (directly or by another package), it is not loaded, with a warning, instead of stopping with errors.
- Needs a LaTeX format from 2020-10-01 or later.

**Documentation**

- README: the added commands, and the section “amsmath, mathtools, amssymb and latexsym”.
- The test page is split in two: `serif4math-test-latin.tex` (the Source Serif 4 glyphs, starting with the default letters, with nested scripts, cut-ins and italic corrections) and `serif4math-test-alphabets.tex` (STIX alphabets, text and symbol alphabets, added symbols grouped by origin). Both in normal and bold math, without overfull lines. They set Source Sans 3 and Source Code Pro as sans serif and monospace fonts (the package itself sets only the main font).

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
