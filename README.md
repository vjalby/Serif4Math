# Serif4Math

Serif4Math is an OpenType math font that adapts **STIX Two Math** to the **Source Serif 4** family. It is meant for documents set in Source Serif 4 with LuaLaTeX (or XeLaTeX) and `unicode-math`, or with LuaLaTeX and `lua-unicode-math` (option `lum`).

## Quick start

You only need three files:

| File | Where to put it |
|---|---|
| [`fonts/Serif4Math-Regular.otf`](fonts/Serif4Math-Regular.otf) | a `fonts/opentype/` folder of your texmf tree |
| [`fonts/Serif4Math-Bold.otf`](fonts/Serif4Math-Bold.otf) | the same folder |
| [`latex/serif4math.sty`](latex/serif4math.sty) | a `tex/latex/` folder of your texmf tree |

Then, in your document:

```latex
\usepackage[text]{serif4math}   % [text]: Source Serif 4 as the text font too
```

With the `lum` option (`lua-unicode-math` instead of `unicode-math`), four more files go in the same `tex/latex/` folder: see [With lua-unicode-math](#with-lua-unicode-math). To load the font without the package (and without its added commands), see [Without the package](#without-the-package).

The user guide is [`doc/serif4math.pdf`](doc/serif4math.pdf): package, alphabets, symbols, stylistic sets and specimen. [`tests/serif4math-example.tex`](tests/serif4math-example.tex) is a one-page example. `build/` is only needed to rebuild the font.

The font keeps all of STIX Two Math (symbols, delimiters, operators, Greek, script, fraktur, blackboard bold, sans serif, monospace) and replaces the serif Latin letters with those of Source Serif 4:

- math italic (`\symit`, the default for letters), with ı, ȷ, ℓ, ℏ and ħ;
- upright (`\symup`), bold (`\symbfup`, `\symbf`) and bold italic (`\symbfit`);
- the digits, bold digits and common punctuation.

The Source Serif 4 letters come with their optical sizes: SmText for subscripts and Caption for second-level subscripts (`ssty` variants). The spacing has been tuned for Source Serif: side bearings of the italic letters, italic corrections, cut-ins for the subscripts of V, W and Y, and the positions of subscripts, superscripts, fractions and radical indices.

There are two weights. `Serif4Math-Bold.otf` is used by `\boldmath`. It uses Source Serif 4 Bold for the letters and the real STIX bold glyphs where they exist (Greek, script, fraktur), and emboldens the other STIX symbols.

The font also contains a few symbols that are missing or unencoded in STIX Two Math. The `serif4math` package gives them their usual names (see below).

## Installation

Copy `Serif4Math-Regular.otf` and `Serif4Math-Bold.otf` (in `fonts/`) to a `fonts/opentype/` folder of your texmf tree, for instance `~/texmf/fonts/opentype/` (`~/Library/texmf/` on macOS), and `serif4math.sty` (in `latex/`) to a `tex/latex/` folder of the same tree.

The `lum` option also needs `lum-serif4math.sty`, `tuserif4math.fd`, `tuserif4math-sf.fd` and `tuserif4math-ssf.fd` (in `latex/`), in the same `tex/latex/` folder.

The `text` option also needs Source Serif 4 as included in TeX Live: `SourceSerif4-Regular.otf`, `-RegularIt`, `-Bold` and `-BoldIt`.

## Usage

```latex
\documentclass{article}
\usepackage{amsmath}            % optional, before serif4math
\usepackage[text]{serif4math}
\begin{document}
Let $x_n \coloneq 1/n$. Then $\mathcal{L} \ne \mathscr{L}$ and $A \varsubsetneq B$.
\end{document}
```

`serif4math` loads `unicode-math` and sets Serif4Math as the math font. It has two options:

- `text` also sets Source Serif 4 as the main text font, in normal and bold math. Without it, the text font is left to your own `\setmainfont` (see below);
- `lum` uses `lua-unicode-math` instead of `unicode-math` (LuaLaTeX only, see [With lua-unicode-math](#with-lua-unicode-math)).

To pass options to `unicode-math` (for instance `math-style=ISO`), load it before `serif4math`:

```latex
\usepackage[math-style=ISO]{unicode-math}
\usepackage{serif4math}
```

`tests/serif4math-example.tex` is a one-page example document (analysis, linear algebra, systems and cases, probability, sets and alphabets, bold math). Two test documents, also in `tests/`, show everything in normal and bold math: `tests/serif4math-test-latin.tex`, the glyphs taken from Source Serif 4 (widths, accents, subscripts and superscripts), and `tests/serif4math-test-alphabets.tex`, the other alphabets, the text and symbol alphabets, and the added symbols.

### Another text font

Without the `text` option, set your text font **after** `serif4math`, with `\setboldmathrm` for bold math:

```latex
\usepackage{serif4math}
\setmainfont{texgyrepagella}[Extension=.otf, UprightFont=*-regular,
  ItalicFont=*-italic, BoldFont=*-bold, BoldItalicFont=*-bolditalic]
\setboldmathrm{texgyrepagella}[Extension=.otf, UprightFont=*-bold,
  ItalicFont=*-bolditalic, BoldFont=*-bold, BoldItalicFont=*-bolditalic]
```

`\setboldmathrm` takes the bold faces of the text font: `UprightFont` for bold `\mathrm`, `ItalicFont` for bold `\mathit`, `BoldFont` for bold `\mathbf`.

This concerns the text alphabets of math, `\mathrm`, `\mathit`, `\mathbf` and the operators (`\sin`, `\operatorname`), not the math letters. Both points come from `unicode-math` and `fontspec`, not from the font:

- `\setmainfont` placed **before** `serif4math` (or `unicode-math`): with LuaLaTeX, the text alphabets of math lose their ligatures, kerning and font features (`Numbers=OldStyle`, for instance). If you cannot move it, repeat the same `\setmainfont` after the package.
- Without `\setboldmathrm` (after the package), `\boldmath` sets these alphabets in Computer Modern: `unicode-math` defines them for normal math only.

With the `lum` option, `\setboldmathrm` is needed in the same way: `lua-unicode-math` also sets these alphabets for normal math only (in bold math they are otherwise in Latin Modern).

### Script and calligraphic

Like STIX Two Math, Serif4Math has two styles for the script letters: **roundhand** (default) and **chancery** (stylistic set `ss01`). The package uses chancery for `\mathcal` and roundhand for `\mathscr`.

Each style can also be selected with a Unicode variation sequence: the script letter followed by U+FE00 gives the chancery, followed by U+FE01 the roundhand (for example 𝒜 U+1D49C U+FE00). Unicode standardizes these sequences for the 26 script capitals; Serif4Math also provides them for the lowercase and bold script letters. `unicode-math` does not use them, but `lua-unicode-math` does: with it (option `lum`), `\symcal` and `\symscr` give the two styles without any stylistic set.

### Added commands

The package defines the following commands. They are set at `\begin{document}`, so they override any earlier definition of the same names (by `mathtools`, `amssymb` or `latexsym`, for instance).

| Commands | Symbols |
|---|---|
| `\lvertneqq` `\gvertneqq` `\varsubsetneq` `\varsupsetneq` `\varsubsetneqq` `\varsupsetneqq` | `amssymb` variants with a vertical stroke |
| `\shortmid` `\nshortmid` `\shortparallel` `\nshortparallel` | short bars |
| `\smallsetminus` | small set minus, the STIX glyph (`unicode-math` builds it with `\rotatebox`, which needs `graphicx`) |
| `\nleqslant` `\ngeqslant` `\nleqq` `\ngeqq` `\npreceq` `\nsucceq` `\nsubseteqq` `\nsupseteqq` | negated relations |
| `\coloneq` `\Coloneq` `\eqcolon` `\Eqcolon` (and the `qq` forms) | ≔ ⩴ ≕ =∷ |
| `\colondash` `\Colondash` `\dashcolon` `\Dashcolon` | :− ∷− −: −∷ |
| `\colonapprox` `\Colonapprox` `\colonsim` `\Colonsim` | :≈ ∷≈ :∼ ∷∼ |
| `\approxcolon` `\Approxcolon` `\simcolon` `\Simcolon` `\dblcolon` | ≈: ≈∷ ∼: ∼∷ ∷ |
| `\square` `\blacksquare` `\lozenge` `\blacklozenge` `\circledS` `\circledR` `\centerdot` `\doublecap` `\doublecup` `\circlearrowleft` `\circlearrowright` `\restriction` `\dashrightarrow` (`\dasharrow`) `\dashleftarrow` `\thicksim` `\thickapprox` `\varpropto` `\doteqdot` `\llless` `\gggtr` `\ntriangleleft` `\ntriangleright` `\smallfrown` `\smallsmile` | `amssymb` names that `unicode-math` does not define: □ ■ ◊ ⧫ Ⓢ Ⓡ ⬝ ⋒ ⋓ ↺ ↻ ↾ ⇢ ⇠ ∼ ≈ ∝ ≑ ⋘ ⋙ ⋪ ⋫ ⌢ ⌣ |
| `\Box` `\Diamond` `\lhd` `\rhd` `\unlhd` `\unrhd` `\leadsto` | `latexsym` names: □ ◇ ⊲ ⊳ ⊴ ⊵ ⤳ |
| `\mapstochar` `\lhook` `\rhook` | pieces of the arrows assembled by `amsmath` and `mathtools` (`\xmapsto`, `\xhookrightarrow`, `\xhookleftarrow`): the bar of ↦ and the hooks of ↪ ↩ |

Each colon symbol is a single glyph, so the colons are correctly centred on the math axis. The symbol ≝ (`\eqdef`) is set with the bars of STIX and "def" in Source Serif 4 Caption.

### amsmath, mathtools, amssymb and latexsym

`serif4math` needs neither `amsmath` nor `mathtools`. Both work with it. As always with `unicode-math`, load them before it, i.e. before `serif4math`. With the `lum` option, `amsmath` is not loaded automatically; load it (or `mathtools`) before `serif4math` too: loaded after `lua-unicode-math`, `amsmath` replaces `\longrightarrow`, `\Longleftrightarrow`, `\mapsto`, `\hookrightarrow`, `\doteq` and a few others with its own constructions ([lua-unicode-math issue #52](https://github.com/zauguin/lua-unicode-math/issues/52)).

The arrows that `mathtools` assembles from pieces (`\xmapsto`, `\xhookrightarrow`, `\xhookleftarrow`) use the Serif4Math pieces (see the table above). `\nuparrow` and `\ndownarrow` (`mathtools`) work in any loading order.

`amssymb`, `amsfonts` and `latexsym` are not needed: `unicode-math` (or `lua-unicode-math`, with the `lum` option) provides their symbols, and `serif4math` defines the names it lacks (`\square`, `\lozenge`, `\Box`, `\lhd`…, see the table above) with Serif4Math glyphs.

- Loaded before `serif4math`, `amssymb` and `amsfonts` are harmless, and a warning says they are not needed. Classes that load `amsfonts`, such as `amsart`, give this warning too; their `noamsfonts` option avoids it.
- Requested after `serif4math` (directly or by another package), `amssymb` is not loaded, with a warning: with `unicode-math` it would stop with errors (``Command `\eth' already defined``).
- Requested after `serif4math`, `amsfonts` is not loaded either, with a warning: it would replace `\hbar`, `\ulcorner`, `\urcorner`, `\llcorner`, `\lrcorner`, `\widehat` and `\widetilde` with glyphs of the AMS fonts. With the `lum` option it is loaded: `lua-unicode-math` substitutes its own `amsfonts`, which is harmless.
- Loaded before `serif4math`, `latexsym` is harmless, and a warning says it is not needed. Requested after, it is harmless too without the `lum` option: its names are redefined by `unicode-math` and `serif4math`. With the `lum` option, it is not loaded, with a warning: `\mho`, `\Join`, `\sqsubset` and `\sqsupset` would come from its own font.

### With lua-unicode-math

[`lua-unicode-math`](https://github.com/zauguin/lua-unicode-math) is a new, experimental and faster alternative to `unicode-math`, for LuaLaTeX only (version 0.11 or later, in TeX Live 2026). The `lum` option uses it instead of `unicode-math`:

```latex
\usepackage{amsmath}               % optional (not loaded by lua-unicode-math), before serif4math
\usepackage[lum,text]{serif4math}
```

It needs four more files, in the same `tex/latex/` folder as `serif4math.sty`:

| File | Contents |
|---|---|
| [`latex/lum-serif4math.sty`](latex/lum-serif4math.sty) | sets Serif4Math as the math font of `lua-unicode-math` |
| [`latex/tuserif4math.fd`](latex/tuserif4math.fd) | the font at text size (Regular, and Bold for `\boldmath`) |
| [`latex/tuserif4math-sf.fd`](latex/tuserif4math-sf.fd) | at script size, with the SmText optical size (`ssty=1`) |
| [`latex/tuserif4math-ssf.fd`](latex/tuserif4math-ssf.fd) | at script-script size, with the Caption optical size (`ssty=2`) |

`lum-serif4math` follows the model of the `lum-*` packages of `lua-unicode-math` (`lum-stix2`, `lum-lmodern`…): it only sets the math font, and can be used alone in the same way. `serif4math` with the `lum` option loads it and adds the `text` option and the [added commands](#added-commands).

The `lum` option is set automatically when `lua-unicode-math` is already loaded (directly or by a `lum-*` package). It is ignored, with a warning, when `unicode-math` is already loaded (`lua-unicode-math` cannot be loaded after it), and with XeLaTeX.

The same as without `lum`: the `text` option, `\setboldmathrm` with another text font, `\mathcal` in chancery and `\mathscr` in roundhand (here through the variation sequences of the font), `\boldmath` with `Serif4Math-Bold.otf` and its optical sizes, and the added commands. The package also gives ð and € a math code, so that they work typed in math and through `\eth` and `\euro`, and defines `\digamma` and `\Digamma` (as `\updigamma` and `\upDigamma`, like `unicode-math`): `lua-unicode-math` 0.11 gives ð and € no math code, defines `\digamma` only in its own `amssymb` and does not define `\Digamma`. About a hundred rarer characters of `unicode-math-table` have no math code either with `lua-unicode-math` 0.11 (bracket pieces such as ⎛, geometric shapes, ␣, ♪…): typed in math, or through their commands, they come from Latin Modern or are missing. This is fixed in the development version of `lua-unicode-math`.

### Without the package

The font can also be loaded directly, like any OpenType math font. Only the two `.otf` files are needed. The [added commands](#added-commands), the `text` option, the handling of `amssymb`, `amsfonts` and `latexsym`, and the `lua-unicode-math` fixes above are then not available; the added glyphs stay in the font (U+E400–E422), but have no command.

With `unicode-math`:

```latex
\usepackage{unicode-math}
\setmathfont{Serif4Math-Regular.otf}
\setmathfont{Serif4Math-Bold.otf}[version=bold]
\setmathfont{Serif4Math-Regular.otf}[range={cal,bfcal}, StylisticSet=1,
  BoldFont=Serif4Math-Bold.otf]
```

The first line is enough for normal math. The second sets the Bold for `\boldmath`, with its own optical sizes. The third sends `\mathcal` to the chancery (stylistic set `ss01`); without it, `\mathcal` and `\mathscr` are both roundhand. It uses `BoldFont` because `unicode-math` cannot combine `version` and `range`; the STIX bold script has no optical sizes anyway.

With `lua-unicode-math` (LuaLaTeX only), either load `lum-serif4math` alone, which needs the four files of the [previous section](#with-lua-unicode-math):

```latex
\usepackage{lum-serif4math}
```

or use the `\setmathfont` command that `lua-unicode-math` defines once `fontspec` is loaded (before or after it), with the two `.otf` files only:

```latex
\usepackage{lua-unicode-math}
\usepackage{fontspec}
\setmathfont{Serif4Math-Regular.otf}[BoldFont=Serif4Math-Bold.otf]
```

Both give the same result, with the optical sizes and the Bold in `\boldmath`. `\mathcal` (chancery) and `\mathscr` (roundhand) need no stylistic set: `lua-unicode-math` uses the variation sequences of the font.

## Changes to STIX Two Math

Serif4Math is STIX Two Math 2.13 with the following changes. Everything not listed here is unchanged.

**Glyphs replaced by Source Serif 4** (with their SmText and Caption optical sizes as `ssty` variants)

- math italic A–Z, a–z (U+1D434–1D467, ℎ U+210E), dotless ı ȷ (U+1D6A4–1D6A5), ℓ (U+2113), ℏ and ħ (U+210F, U+0127);
- upright A–Z, a–z, ı, ȷ (U+0041…, U+0061…, U+0131, U+0237);
- bold A–Z, a–z (U+1D400–1D433) and bold digits (U+1D7CE–1D7D7);
- bold italic A–Z, a–z (U+1D468–1D49B);
- digits and the punctuation `. , ; ! ? % # $ & @ £ ¥ § ¶ € † ‡`.

The italic letters get extra side bearings, italic corrections, accent positions and, for V, W and Y, cut-ins for subscripts (MathKern).

**MATH constants** (STIX value → Serif4Math value, in units per 1000)

| Constant | STIX | Serif4Math | Factor |
|---|---|---|---|
| AccentBaseHeight | 480 | 456 | ×0.95 |
| SubscriptShiftDown | 210 | 241 | ×1.15 |
| SubscriptBaselineDropMin | 160 | 184 | ×1.15 |
| SuperscriptShiftUp | 360 | 414 | ×1.15 |
| SuperscriptBaselineDropMax | 230 | 264 | ×1.15 |
| SuperscriptShiftUpCramped | 252 | 290 | ×1.15 |
| FractionNumeratorShiftUp | 585 | 497 | ×0.85 |
| FractionDenominatorShiftDown | 585 | 439 | ×0.75 |
| FractionNumDisplayStyleGapMin | 150 | 300 | ×2 |
| FractionDenomDisplayStyleGapMin | 150 | 300 | ×2 |
| RadicalDegreeBottomRaisePercent | 55 | 63 | ×1.15 |
| RadicalKernBeforeDegree | 65 | 98 | ×1.5 |
| RadicalKernAfterDegree | −335 | −502 | ×1.5 |

In short: lower subscripts and higher superscripts, text-style fractions closer to the fraction bar with more room in display style, and a radical index set higher, with more space before it and tucked further over the radical sign.

**Bold weight only**

- The STIX glyphs that are not already bold are emboldened by 24 units (12 on each side); their advance widths are unchanged.
- Greek, script and fraktur use the real STIX bold glyphs instead.
- Fraction rule, radical rule, overbar and underbar thickness: 68 → 92 (+24).

**Added glyphs**

- U+E400–E40A: `amssymb` variants that STIX has only as unencoded glyphs (`\lvertneqq`, `\varsubsetneq`, `\shortmid`, `\smallsetminus`…);
- U+E410–E41C: colon symbols precomposed as single glyphs (`\colondash`, `\Colonapprox`…);
- U+E420–E422: pieces of the STIX extensible arrows, for `\mapstochar`, `\lhook` and `\rhook` (the bar of ↦ is a copy with a smaller advance width, the hooks are the STIX pieces themselves);
- ≝ (U+225D) redrawn with the STIX bars and "def" in Source Serif 4 Caption.

**Delimiters**

- `\Vert` (‖): its sizes follow those of `|`, from `\big` to `\Bigg` and with `\left`…`\right`;
- `\Vvert` (⦀): redrawn as ‖ with a third bar (same weight, spacing and height), and extensible;
- `\lBrack` `\rBrack` (⟦ ⟧): extensible beyond their largest size;
- `/` and `\backslash`: twelve large sizes instead of four, with the same heights as the brackets. The base size is unchanged.

**Other changes**

- Extensible arrows →, ↔ and ↦: the head overlaps the shaft.
- Script sizes (`ssty`) of the italic capital Rho (U+1D6F2) and Theta symbol (U+1D6F3) exchanged.

**Added variation sequences**: script letters + U+FE00 (chancery) or U+FE01 (roundhand). The chancery glyphs reached this way have the optical sizes (`ssty`) and dotless forms (`dtls`) of their base letters.

**Not changed**: the glyph order, the script styles (roundhand by default, chancery in `ss01`), and all other glyphs, metrics and constants.

## Building the font

The font is built from STIX Two Math 2.13 and Source Serif 4 (4.005) with a Python script based on fontTools. The same script produces two files:

| File | Command |
|---|---|
| `fonts/Serif4Math-Regular.otf` | `python3 build/build.py 0.9` |
| `fonts/Serif4Math-Bold.otf` | `python3 build/build.py 0.9 bold` |

The first argument is the version number. It goes into `head.fontRevision`, name ID 5 ("Version 0.9") and the CFF. The second argument, `bold`, selects the bold weight.

### Requirements

- Python 3.10 or later (tested with 3.13).
- Python packages:

  ```sh
  pip install fonttools cffsubr skia-pathops opentype-sanitizer
  ```

  - `fonttools`: reads and writes the font (required);
  - `cffsubr`: CFF subroutinization. Without it, the font is written unsubroutinized, which makes it larger but still valid;
  - `skia-pathops`: emboldens the STIX glyphs, **required for the Bold**;
  - `opentype-sanitizer`: OTS validation (optional, see Checking).

### Files

```
Serif4Math/
├── fonts/                    the fonts: Serif4Math-Regular.otf, Serif4Math-Bold.otf
├── latex/                    serif4math.sty, lum-serif4math.sty and
│                             tuserif4math*.fd (option lum)
├── doc/                      serif4math.tex, the user guide, and its PDF
├── tests/                    serif4math-example.tex, serif4math-test-latin.tex,
│                             serif4math-test-alphabets.tex and their PDFs
├── build/
│   ├── build.py              the build script
│   ├── geom.py               ink at a given height (for MathKern)
│   ├── top_accent.json       accent attachment of the italic letters
│   ├── out/                  build reports: build-report-<Style>.json
│   └── sources/              source fonts (not in the repository, see below)
│       ├── STIXTwoMath-Regular.otf
│       ├── SourceSerif4-{Regular,It,Bold,BoldIt}.otf
│       ├── SourceSerif4SmText-{Regular,It,Bold,BoldIt}.otf     -> ssty 1 variants
│       └── SourceSerif4Caption-{Regular,It,Bold,BoldIt}.otf    -> ssty 2 variants
├── CHANGELOG.md              changes, version by version
├── OFL.txt                   font licence
└── README.md                 this file
```

The source fonts are not part of the repository. Put them in `build/sources/`:

- `STIXTwoMath-Regular.otf` 2.13, from [stipub/stixfonts](https://github.com/stipub/stixfonts);
- the twelve Source Serif 4 4.005 files above (Text, SmText and Caption optical sizes; Regular, It, Bold, BoldIt), from [adobe-fonts/source-serif](https://github.com/adobe-fonts/source-serif). The script uses the Adobe file names: if your italics are named `…-RegularIt.otf` (as in TeX Live), rename them `…-It.otf`.

### Building

```sh
python3 build/build.py 0.9          # Regular
python3 build/build.py 0.9 bold     # Bold
```

Each build takes about fifteen seconds. It writes the font to `fonts/` and a report to `build/out/build-report-<Style>.json`. The report lists the replaced code points, the modified MATH constants, the italic corrections and the MathKern values.

For a new version:

1. change the values (see What to change where);
2. build with the next version number;
3. check it (see Checking);
4. update the version in the files of `latex/` and in `doc/serif4math.tex` (`\GuideVersion`, `\GuideDate`), recompile the guide, and add an entry to `CHANGELOG.md`.

The script is deterministic: rebuilding the same version gives the same font content (identical `ttx` dump), apart from the modification date (`head.modified`) and the checksum.

### Checking

OTS validation:

```sh
python3 -c "import ots; print(ots.sanitize('fonts/Serif4Math-Bold.otf', '/dev/null', capture_output=True).returncode)"
```

`0` means the font is valid.

Then install the font and the package (see Installation) and compile `tests/serif4math-test-latin.tex` and `tests/serif4math-test-alphabets.tex` with LuaLaTeX. To use the package files of `latex/` instead of the installed ones, compile in `tests/` with `TEXINPUTS=../latex//: lualatex serif4math-test-latin`. If an older version of the font is still being used, run `luaotfload-tool --cache=erase`.

`serif4math.sty` loads the font with the three `\setmathfont` lines of [Without the package](#without-the-package). With the `lum` option, the font is loaded by `lum-serif4math.sty` and the `tuserif4math*.fd` files (`Serif4Math-Regular` and `-Bold`, with `ssty=1` and `ssty=2` for the script sizes). To test that option without changing the test files:

```bash
lualatex "\PassOptionsToPackage{lum}{serif4math}\input{serif4math-test-latin}"
```

`serif4math-test-latin.tex` shows the widths (boxes), accents, subscripts and superscripts of the default letters, the digits, `\symup`, `\symbfup`, `\symbfit` and the bold digits, with nested scripts (optical sizes), cut-ins and italic corrections. `serif4math-test-alphabets.tex` shows the STIX alphabets, the text and symbol alphabets, and the added symbols grouped by origin. Both are in normal and `\boldmath` modes.

### What to change where (in build.py)

All adjustable values are at the top of the script.

#### Glyphs taken from Source Serif 4

- `IT_MAP`: glyphs from SourceSerif4-It (BoldIt in the Bold) and the math code points they replace (U+1D434–1D467, ℎ, ı, ȷ, ℓ, ħ). Glyphs `S4it.*`.
- `UP_CHARS`: digits and punctuation from SourceSerif4-Regular (Bold in the Bold).
- `UP_LATIN` (v10): `\symup`, i.e. A–Z, a–z (U+0041…, U+0061…) and upright ı and ȷ, from SourceSerif4-Regular (Bold in the Bold). Glyphs `S4up.*`.
- `BFUP` (v10): `\symbfup` (U+1D400…) and the bold digits (U+1D7CE…), from SourceSerif4-Bold. Glyphs `S4bf.*` in the Regular; in the Bold they are the `S4up.*` glyphs.
- `BFIT` (v10): `\symbfit` (U+1D468…), from SourceSerif4-BoldIt. Glyphs `S4bfit.*` in the Regular; in the Bold they are the `S4it.*` glyphs.
- All of them have their ssty variants (SmText, Caption). Their MATH metrics:
  - **upright and bold upright:** Source widths, without side bearings. Accents attach at the centre of the ink. The italic correction equals the right overhang when it reaches 10 units, which in practice only happens for f.
  - **bold italic:** the `MATHWIDTH` side bearings of the italic and the italic-correction formula of the italic (`ITALIC_ALLOWANCE`). The accent attachment is the one measured on the italic × BoldIt width / It width. V, W and Y get MathKern.
- Everything else comes from STIX: Greek, `\symscr`, `\symfrak`, `\symbb`, `\symsf` (Source Sans designs), `\symtt`.

#### Side bearings (equivalent of the `mathwidth` and `commawidth` features)

- `MATHWIDTH`: left and right side bearings added to the italic, in units per 1000.
- `COMMAWIDTH`: the same for the comma, semicolon and exclamation mark.

#### Italic correction

- `ITALIC_ALLOWANCE` (20): the correction is `max(0, xmax − width + 20)`, computed on the Source glyph before the side bearings. This is the luaotfload computation (`itlc`), checked with `\fbox` measurements.

#### Subscripts of V, W, Y (MathKern)

- `KERN_LETTERS`: letters concerned.
- `KERN_BANDS`: height bands where the ink is measured.
- `KERN_CLEARANCE` (140): white space kept between the ink and the subscript. Smaller values tuck the subscript in further.

#### MATH constants

- `MATH_CONSTANTS`: (fontTools name, factor, group). Each STIX constant is multiplied by the factor: smaller accent base height, lower subscripts and higher superscripts, tighter fractions, more room around radical indices.
- Bold only: `RULE_CONSTANTS` get `+EMBOLDEN` (thickness of the fraction rule, radical rule and bars).

#### Accents

- `build/top_accent.json`: accent attachment point for each italic letter, in units of the Source Serif 4 It glyph. The Bold and the bold italic use the same value, scaled by bold width / Regular width.

#### Bold

- `EMBOLDEN` (24): thickness added to the STIX glyphs, in units (12 on each side). 24 matches the fontspec setting `AutoFakeBold=2.4`. Source Bold strokes are about 30 to 40 units thicker than the Regular ones, so raising this to 28–30 brings the STIX symbols closer to the weight of Source Bold.
- `EMBOLDEN_MITER` (4): miter limit of the joins. Beyond it the corner is bevelled, to avoid spikes on very sharp angles.
- The advance widths of the STIX glyphs do not change (as with fake bold).
- `BOLD_MAP`: code points that, in the Bold, point to the **real STIX bold glyphs** instead of an emboldened glyph:
  - upright Greek (U+0391…, ∇, ∂, ϵ ϑ ϰ ϕ ϱ ϖ, Ϝ ϝ) goes to bold (U+1D6A8…);
  - italic Greek (U+1D6E2…) goes to bold italic (U+1D71C…);
  - `\mathscr` goes to bold script (U+1D4D0…), and `\mathfrak` to bold fraktur (U+1D56C…).

  The letters of these alphabets that live in Letterlike Symbols (ℬ, ℰ, ℱ, ℋ, ℐ, ℒ, ℳ, ℛ, ℯ, ℊ, ℴ; ℭ, ℌ, ℑ, ℜ, ℨ) are listed in `SCR_HOLES` and `FRAK_HOLES`. These glyphs keep their own italic corrections and accent attachments. STIX has no ssty variants for them, so these bold alphabets have no optical sizes.
- `BOLD_RANGES`: blocks whose STIX glyphs are already bold (`\mathbf`, `\mathbfit`, `\mathbfscr`, `\mathbffrak`, bold sans, bold digits). They are never emboldened.

#### Added glyphs

- `AMS_EXTRAS`: unencoded STIX glyphs (`\lvertneqq`, `\varsubsetneq`, `\shortmid`…), encoded at U+E400–E40A.
- `COLON_GLYPHS`: mathtools colon symbols (≥ 2022), precomposed at U+E410–E41C with the geometry of the STIX ≔ (`build_colon_glyph`).
- `ARROW_PIECES`: the hook pieces of the STIX assemblies of ↪ and ↩ (`uni21AA.endl`, `uni21A9.endr`), encoded at U+E421–E422 for `\lhook` and `\rhook`.
- `MAPSTO_PIECE`: the bar piece of ↦ (`uni21A6.endl`, bar and a stub of shaft), copied as `uni21A6.endl.s4` at U+E420 for `\mapstochar`. The copy is made after emboldening (Bold), and its advance width is computed so that the minus of `\xmapsto` covers the stub and, with an empty label, the arrow tail starts at the bar: 14 mu (the back-up of `amsmath`'s `\arrowfill@`) − advance of − + left bearing of the piece − left bearing of →, i.e. 58 in both weights. The STIX pieces themselves are not changed: the MATH table uses them for the extensible arrows.
- The commands for all of them are defined in `latex/serif4math.sty`.
- ≝ (U+225D, glyph `uni225D.s4`): STIX bars and "def" in SourceSerif4Caption (Regular or Bold). Settings: `DEF_SCALE` (0.45, size of "def") and `TRACK` (−20, letter spacing, in `main()`).

#### Delimiters and arrows

- `VERT`, `VVERT`: ⦀ is drawn from the bars of ‖; both have the same assembly, made of the glyph itself.
- `BRACKS`, `BRACK_HEIGHT`, `BRACK_EXT`: assembly pieces of ⟦ and ⟧ (`.bot`, `.ext`, `.top`, unencoded), cut from their largest STIX size (`brack_pieces`), with the assembly data of `[`.
- `SLASHES`, `SLASH_SIZES`: large sizes of `/` and `\` (`.s1`–`.s12`), at the heights of `[`. Slant, weight and side bearings are interpolated between the STIX `slash.s1` and `slash.s4` (`slash_shape`).
- `ARROW_HEAD`: head of the extensible right arrows; its connector is on the side of the shaft.
- `RHO_IT`, `THETASYM_IT`: glyphs whose `ssty` variants are exchanged.

#### Script: \mathscr and \mathcal

Unicode has only one script alphabet (U+1D49C…), shared by `\symscr` and `\symcal`. STIX has two styles for it:

- by default, **roundhand**: the English thick-and-thin style, the one of `\mathscr`;
- in ss01, **chancery**: the calligraphic style, the one of `\mathcal`.

This is the Unicode convention (variation sequences FE00 chancery / FE01 roundhand). Since v09, Serif4Math keeps this STIX setting: the cmap gives the roundhand, and the STIX ss01 feature gives the chancery (ssty and bold script included). STIX ss01 only affects the script alphabet.

- `\symcal` and `\symscr` are only different if a `range={cal,bfcal}` line is added. unicode-math treats `cal` as a synonym of `scr` as long as no font is assigned to it ("with the STIX fonts we want to use the alternate alphabet", in `um-code-alphabets.dtx`). A `range={scr,bfscr}` line is not enough, because `cal` follows it.
- In `serif4math.sty`, `range={cal,bfcal}, StylisticSet=1` sends `\symcal`/`\mathcal` to the chancery (ss01), and `\symscr`/`\mathscr` keeps the roundhand (default).
- Since v13, the cmap also has the variation sequences (format 14 subtable): FE00 → the ss01 glyph (chancery), FE01 → the default glyph (roundhand), for the 104 script code points (Regular: script and bold script; Bold: both point to the STIX bold script). Unicode standardizes them for the 26 capitals only (`StandardizedVariants.txt`); `lua-unicode-math` (option `lum`) also looks them up for the lowercase and bold letters. So that the chancery glyphs reached through FE00 keep their size variants, the ss01 glyphs are added to the other substitutions of their base glyph (`ssty`: `u1D49C.ss01` → `u1D49C.ssty.ss01`; `dtls` for 𝒾 and 𝒿). Count in the build report: `variation_sequences` and `ss01_extended_lookups`.
- `FREEZE_SS01` (False): when True, the chancery (ss01) is frozen in the cmap as in v01–v08, and an `ss19` feature (`add_ss19()`) is added to get the roundhand back.

#### Names

- `FAMILY`, `PSNAME`, `FULLNAME`, and the `recs` dictionary of the `name` table (copyright, OFL licence, description).

### What the script does, in order

1. Loads STIX Two Math and the six Source Serif 4 fonts of the chosen weight (plus Bold and BoldIt for the Regular's bold alphabets).
2. Adds the Source glyphs (italic, upright, bold, bold italic, digits, punctuation; three sizes each) with their side bearings. They are named `S4it.*`, `S4up.*`, `S4bf.*`, `S4bfit.*`, and the optical sizes are `.ssty` / `.ssty2`.
3. Keeps the STIX ss01 as it is (the chancery script stays optional), and gives the ss01 glyphs the `ssty` and `dtls` substitutions of their base glyph. If `FREEZE_SS01` is True, it freezes ss01 in the cmap instead and adds `ss19`.
4. Adds the `ssty` variants of the Source glyphs, and exchanges those of the italic Rho and Theta symbol.
5. Bold: points Greek, script and fraktur to the real STIX bold glyphs.
6. Encodes the unencoded amssymb glyphs and the hook pieces of the arrows, then builds the colons, ≝, ⦀, the pieces of ⟦ ⟧ and the large sizes of `/` and `\`.
7. Bold: emboldens the other STIX glyphs (skia-pathops: union of the glyph and its stroked outline). Then, in both weights, copies the bar piece of ↦ for `\mapstochar`.
8. Updates the CFF, the cmap (with the FE00/FE01 sequences of the script letters) and GDEF, then the MATH table (constants, accent attachment, italic corrections, MathKern, delimiter sizes and assemblies, arrow heads), the `name` table, OS/2 and `head`.
9. Saves, then subroutinizes with cffsubr.

The STIX glyph order is kept, and the new glyphs are appended at the end.

## Licence

The fonts are licensed under the SIL Open Font License 1.1: see [OFL.txt](OFL.txt). Serif4Math is a Modified Version of STIX Two Math (Reserved Font Name "TM Math") and Source Serif 4 (Reserved Font Name "Source"), so it uses neither name. The package `serif4math.sty` is distributed under the LaTeX Project Public License 1.3c.

Copyright 2026 Vincent Jalby. STIX Two Math: Copyright 2001–2021 The STIX Fonts Project Authors. Source Serif 4: Copyright 2014–2023 Adobe.
