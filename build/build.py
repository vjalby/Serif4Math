#!/usr/bin/env python3
"""Builds Serif4Math-Regular.otf (fontTools).

Base: STIX Two Math 2.13 (STIX settings: roundhand script by default, chancery in ss01).
Replaced by Source Serif 4 (4.005):
  - the Latin math italic (U+1D434–1D467, ℎ U+210E), ı ȷ (U+1D6A4/5),
    ℓ (U+2113) and ħ (U+210F and U+0127), from SourceSerif4-It;
  - the digits and common punctuation, from SourceSerif4-Regular;
  - (v10) upright, bold upright, bold italic Latin and bold digits.
Optical sizes become ssty variants (1 = SmText, 2 = Caption).
Spacing adjustments (side bearings, MATH constants) are built in, so no Lua
code is needed at run time. See ../README.md.

Usage: python3 build.py [version] [bold]   (default version: 0.9)
  bold: builds Serif4Math-Bold.otf (Source Serif 4 Bold/BoldIt, STIX glyphs
        emboldened by EMBOLDEN units, like AutoFakeBold=2.4).
"""
import copy, json, os, shutil, sys
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import otTables as ot
from fontTools.cffLib import CharStrings
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

from geom import segments, ink_right_band

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..'))
OTF = os.path.join(HERE, 'sources')   # source fonts
VERSION = sys.argv[1] if len(sys.argv) > 1 else '0.9'
BOLD = len(sys.argv) > 2 and sys.argv[2].lower() == 'bold'
STYLE = 'Bold' if BOLD else 'Regular'

# ---------------------------------------------------------------- data
# Italic: left/right side bearings added (units per 1000)
MATHWIDTH = {
    'A': (40, 0), 'I': (20, 20), 'J': (100, 20), 'M': (20, 0), 'Q': (0, 20),
    'U': (0, 20), 'X': (20, 0), 'Z': (20, 0),
    'a': (20, 0), 'c': (20, 0), 'd': (20, 0), 'e': (20, 0), 'f': (150, 5),
    'g': (50, 30), 'h': (40, 0), 'i': (50, 50), 'j': (75, 50), 'p': (60, 0),
    's': (20, 0), 'x': (60, 0), 'y': (60, 0), 'z': (40, 0),
    'dotlessi': (50, 50), 'uni0237': (75, 50), 'hbar': (40, 0),
}
# Comma, semicolon, exclamation mark: side bearings added
COMMAWIDTH = {'comma': (20, 20), 'semicolon': (20, 20), 'exclam': (20, 40)}

# Italic: Source glyph -> Unicode code points in Serif4Math
IT_MAP = {}
for i, c in enumerate('ABCDEFGHIJKLMNOPQRSTUVWXYZ'):
    IT_MAP[c] = [0x1D434 + i]
for i, c in enumerate('abcdefghijklmnopqrstuvwxyz'):
    IT_MAP[c] = [0x210E if c == 'h' else 0x1D44E + i]
IT_MAP.update({'dotlessi': [0x1D6A4], 'uni0237': [0x1D6A5],
               'uni2113': [0x2113], 'hbar': [0x210F, 0x0127]})
# Upright: digits + punctuation
UP_CHARS = '0123456789.,;!?%#$&@£¥§¶€†‡'

# v10: STIX serif Latin alphabets replaced by Source Serif 4
LATIN = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
DIGITS = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine']
UP_LATIN = {c: [ord(c)] for c in LATIN}                     # \symup: U+0041, U+0061
UP_LATIN.update({'dotlessi': [0x131], 'uni0237': [0x237]})
BFUP = {c: 0x1D400 + i for i, c in enumerate(LATIN)}        # \symbfup (Source Bold)
BFUP.update({d: 0x1D7CE + i for i, d in enumerate(DIGITS)}) # bold digits
BFIT = {c: 0x1D468 + i for i, c in enumerate(LATIN)}        # \symbfit (Source BoldIt)

# amssymb symbols that STIX has only as unencoded glyphs -> new PUA code points
# (commands in ../latex/serif4math.sty)
AMS_EXTRAS = [  # (command, STIX glyph, Serif4Math code point)
    ('lvertneqq', 'uni2268.var', 0xE400), ('gvertneqq', 'uni2269.var', 0xE401),
    ('varsubsetneq', 'uni228A.var', 0xE402), ('varsupsetneq', 'uni228B.var', 0xE403),
    ('varsubsetneqq', 'uni2ACB.var', 0xE404), ('varsupsetneqq', 'uni2ACC.var', 0xE405),
    ('shortmid', 'uni2223.var', 0xE406), ('nshortmid', 'uni2224.var', 0xE407),
    ('shortparallel', 'uni2225.var', 0xE408), ('nshortparallel', 'uni2226.var', 0xE409),
    ('smallsetminus', 'uni2216.var', 0xE40A),   # since v12; STIX cv04 of U+2216
]

# Arrow pieces for amsmath/mathtools constructions (\xmapsto, \xhookrightarrow,
# \xhookleftarrow): the STIX MATH assembly pieces, encoded as they are
ARROW_PIECES = [  # (command, STIX glyph, Serif4Math code point)
    ('lhook', 'uni21AA.endl', 0xE421), ('rhook', 'uni21A9.endr', 0xE422),
]
# \mapstochar: copy of the STIX piece (bar + stub) with a small advance, so
# that the minus of \xmapsto covers the stub and \xmapsto{} is as wide as ↦
MAPSTO_PIECE = ('uni21A6.endl', 'uni21A6.endl.s4', 0xE420)  # source, copy, code

# v0.9: script sizes of Rho and Theta symbol, right arrow head
RHO_IT, THETASYM_IT = 'u1D6F2', 'u1D6F3'
ARROW_HEAD = 'uni2192.var'               # head of the extensible right arrows

# v0.9: delimiters
VERT, VVERT = 'uni2016', 'uni2980'       # ‖ and ⦀
BRACKS = [('uni27E6', False), ('uni27E7', True)]   # ⟦ ⟧ (glyph, mirrored)
BRACK_HEIGHT, BRACK_EXT = 1274, 1000     # piece heights, as the STIX [ pieces
SLASHES = [('slash', False), ('backslash', True)]  # / \ (glyph, mirrored)
SLASH_SIZES = 12                         # .s1-.s12, same heights as [

# MathKern (bottom-right cut-ins): letters and settings
KERN_LETTERS = ['V', 'W', 'Y']
KERN_BANDS = [(-200, 120), (120, 250), (250, 380)]   # height bands (units)
KERN_CLEARANCE = 140                     # white space kept between ink and subscript

# MathConstants: (fontTools name, factor, group)
MATH_CONSTANTS = [
    ('AccentBaseHeight', 0.95, 'accents'),
    ('SubscriptShiftDown', 1.15, 'scripts'),
    ('SubscriptBaselineDropMin', 1.15, 'scripts'),
    ('SuperscriptShiftUp', 1.15, 'scripts'),
    ('SuperscriptBaselineDropMax', 1.15, 'scripts'),
    ('SuperscriptShiftUpCramped', 1.15, 'scripts'),
    ('FractionNumeratorShiftUp', 0.85, 'fractions'),
    ('FractionDenominatorShiftDown', 0.75, 'fractions'),
    ('FractionNumDisplayStyleGapMin', 2, 'fractions'),
    ('FractionDenomDisplayStyleGapMin', 2, 'fractions'),
    ('RadicalDegreeBottomRaisePercent', 1.15, 'radicals'),
    ('RadicalKernBeforeDegree', 1.5, 'radicals'),
    ('RadicalKernAfterDegree', 1.5, 'radicals'),
]

DEF_SCALE = 0.45       # size of “def” in ≝
ITALIC_ALLOWANCE = 20   # allowance of the luaotfload itlc computation

FAMILY, PSNAME = 'Serif4 Math', f'Serif4Math-{STYLE}'
FULLNAME = f'Serif4 Math {STYLE}'

# Bold: thickness added to STIX glyphs (outline offset by EMBOLDEN/2 on each
# side). 24 = AutoFakeBold=2.4 (0.24 pt PDF stroke at 10 pt). Rule thicknesses
# (fraction, radical, bars) get the same amount.
EMBOLDEN = 24
EMBOLDEN_MITER = 4
RULE_CONSTANTS = ['FractionRuleThickness', 'RadicalRuleThickness',
                  'OverbarRuleThickness', 'UnderbarRuleThickness']


# Bold: real STIX bold glyphs (math bold alphanumerics).
# Greek: upright and italic code points point to the STIX bold and bold italic
# glyphs (blocks U+1D6A8, U+1D71C), in the Unicode order of these blocks:
GREEK_UP = ([*range(0x391, 0x3A2), 0x3F4, *range(0x3A3, 0x3AA), 0x2207,
             *range(0x3B1, 0x3CA), 0x2202, 0x3F5, 0x3D1, 0x3F0, 0x3D5, 0x3F1, 0x3D6])
BOLD_MAP = {c: 0x1D6A8 + i for i, c in enumerate(GREEK_UP)}            # upright -> bold
BOLD_MAP.update({0x1D6E2 + i: 0x1D71C + i for i in range(len(GREEK_UP))})  # italic -> bold italic
BOLD_MAP.update({0x3DC: 0x1D7CA, 0x3DD: 0x1D7CB})                     # digamma
# v07: \mathscr -> bold script (U+1D4D0; STIX ss01 gives the bold chancery), \mathfrak -> bold
# fraktur (U+1D56C). Letters missing from the blocks are in Letterlike Symbols (U+21xx).
SCR_HOLES = {'B': 0x212C, 'E': 0x2130, 'F': 0x2131, 'H': 0x210B, 'I': 0x2110, 'L': 0x2112,
             'M': 0x2133, 'R': 0x211B, 'e': 0x212F, 'g': 0x210A, 'o': 0x2134}
FRAK_HOLES = {'C': 0x212D, 'H': 0x210C, 'I': 0x2111, 'R': 0x211C, 'Z': 0x2128}
for i, L in enumerate('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'):
    BOLD_MAP[SCR_HOLES.get(L, 0x1D49C + i)] = 0x1D4D0 + i
    BOLD_MAP[FRAK_HOLES.get(L, 0x1D504 + i)] = 0x1D56C + i
# Code points whose STIX glyphs are already bold: never emboldened
BOLD_RANGES = [(0x1D400, 0x1D433), (0x1D468, 0x1D49B), (0x1D4D0, 0x1D503),
               (0x1D56C, 0x1D59F), (0x1D5D4, 0x1D607), (0x1D63C, 0x1D66F),
               (0x1D6A8, 0x1D6E1), (0x1D71C, 0x1D755), (0x1D756, 0x1D7CB),
               (0x1D7CE, 0x1D7D7), (0x1D7EC, 0x1D7F5)]


def embolden_path(draw):
    """draw(pen) draws the glyph; returns an emboldened pathops.Path (union of
    the glyph and its outline stroked at EMBOLDEN, miter joins)."""
    import pathops
    p = pathops.Path(); draw(p.getPen())
    if not len(list(p.segments)):
        return None
    st = pathops.Path(p)
    st.stroke(EMBOLDEN, pathops.LineCap.BUTT_CAP, pathops.LineJoin.MITER_JOIN, EMBOLDEN_MITER)
    return pathops.op(p, st, pathops.PathOp.UNION, fix_winding=True)


# ---------------------------------------------------------------- v03
# mathtools colon symbols, precomposed (PUA code points)
COLON_GLYPHS = [  # (mathtools >= 2022 command, code point, composition)
    ('colondash', 0xE410, ':-'), ('Colondash', 0xE411, '::-'),
    ('dashcolon', 0xE412, '-:'), ('Dashcolon', 0xE413, '-::'),
    ('Eqcolon', 0xE414, '=::'),                      # = \Eqqcolon
    ('colonapprox', 0xE415, ':~~'), ('Colonapprox', 0xE416, '::~~'),
    ('colonsim', 0xE417, ':~'), ('Colonsim', 0xE418, '::~'),
    ('approxcolon', 0xE419, '~~:'), ('simcolon', 0xE41A, '~:'),
    ('Approxcolon', 0xE41B, '~~::'), ('Simcolon', 0xE41C, '~::'),
]


class _Contours:
    """Separate contours of a glyph, with their bounding boxes."""
    def __init__(self, gs, g):
        from fontTools.pens.recordingPen import RecordingPen
        p = RecordingPen(); gs[g].draw(p)
        self.items = []; cur = []
        for op, args in p.value:
            cur.append((op, args))
            if op in ('closePath', 'endPath'):
                rp = RecordingPen(); rp.value = cur
                bp = BoundsPen(None); rp.replay(bp)
                self.items.append((rp, bp.bounds)); cur = []


def _rect(pen, x0, y0, x1, y1):
    pen.moveTo((x0, y0)); pen.lineTo((x1, y0)); pen.lineTo((x1, y1)); pen.lineTo((x0, y1)); pen.closePath()


def brack_pieces(stix_gs, g, mirrored):
    """Assembly pieces of ⟦ or ⟧, cut from the largest STIX size (.s12).
    Returns ({'bot', 'ext', 'top'} -> list of contours, advance width)."""
    from fontTools.pens.recordingPen import RecordingPen
    p = RecordingPen(); stix_gs[f'{g}.s12'].draw(p)
    pts = [a[0] for op, a in p.value if op in ('moveTo', 'lineTo')]
    width = stix_gs[f'{g}.s12'].width
    # x: stems a-b and c-d, foot a-e (measured on the left bracket)
    xs = sorted({width - x if mirrored else x for x, y in pts})
    ys = sorted({y for x, y in pts})
    assert len(xs) == 5 and len(ys) == 4, g
    a, b, c, d, e = xs
    h, foot = BRACK_HEIGHT, BRACK_HEIGHT - (ys[3] - ys[2])
    top = [(a, 0), (b, 0), (b, foot), (c, foot), (c, 0), (d, 0), (d, foot), (e, foot), (e, h), (a, h)]
    pieces = {
        'bot': [[(x, h - y) for x, y in reversed(top)]],
        'ext': [[(x0, 0), (x1, 0), (x1, BRACK_EXT), (x0, BRACK_EXT)] for x0, x1 in ((a, b), (c, d))],
        'top': [top],
    }
    if mirrored:
        pieces = {k: [[(width - x, y) for x, y in reversed(ct)] for ct in cts] for k, cts in pieces.items()}
    return pieces, width


def slash_models(stix_gs):
    """(height, (left bearing, stroke, ink width, right bearing)) of the STIX
    slash.s1 and slash.s4. Call before their advance widths are replaced."""
    from fontTools.pens.recordingPen import RecordingPen
    models = []
    for g in ('slash.s1', 'slash.s4'):
        p = RecordingPen(); stix_gs[g].draw(p)
        pts = {a[0] for op, a in p.value if op in ('moveTo', 'lineTo')}
        assert len(pts) == 4, g
        xs, ys = [x for x, y in pts], [y for x, y in pts]
        foot = max(x for x, y in pts if y == min(ys))
        models.append((max(ys) - min(ys), (min(xs), foot - min(xs), max(xs) - min(xs),
                                           stix_gs[g].width - max(xs))))
    return models


def slash_shape(models, y0, y1):
    """Large / between y0 and y1, interpolated on the height between the models.
    Returns (contour, advance width)."""
    (h1, m1), (h4, m4) = models
    t = (y1 - y0 - h1) / (h4 - h1)
    lsb, stroke, ink, rsb = (round(a + t * (b - a)) for a, b in zip(m1, m4))
    x0, x1 = lsb, lsb + ink
    return [(x0, y0), (x0 + stroke, y0), (x1, y1), (x1 - stroke, y1)], x1 + rsb


def build_colon_glyph(stix_gs, comp):
    """Returns (list of (RecordingPen|rect, dx), advance width). Geometry of STIX ≔ (uni2254):
    side bearing 49, dots 130 wide, dot-to-bar gap 94 (84 after a double colon),
    two dot columns 206 apart, bars 521 long, right side bearing 50."""
    dots = [it for it in _Contours(stix_gs, 'uni2254').items if it[1][2] - it[1][0] < 200]
    dot_x0 = min(b[0] for _, b in dots)
    parts = []   # (callable(pen, dx), width)
    def colon(n):
        def draw(pen, dx):
            for k in range(n):
                for rp, b in dots:
                    rp.replay(TransformPen(pen, (1, 0, 0, 1, dx + 206*k - dot_x0, 0)))
        return draw, 130 + 206*(n-1)
    def bar(kind):
        ys = {'-': [(225, 293)], '=': [(123, 190), (327, 395)]}[kind]
        def draw(pen, dx):
            for y0, y1 in ys: _rect(pen, dx, y0, dx + 521, y1)
        return draw, 521
    def curve(g):
        cs = _Contours(stix_gs, g).items
        x0 = min(b[0] for _, b in cs); x1 = max(b[2] for _, b in cs)
        def draw(pen, dx):
            for rp, b in cs: rp.replay(TransformPen(pen, (1, 0, 0, 1, dx - x0, 0)))
        return draw, x1 - x0
    i = 0
    while i < len(comp):
        if comp[i] == ':':
            n = 2 if comp[i:i+2] == '::' else 1
            parts.append(('colon', colon(n))); i += n
        elif comp[i:i+2] == '~~':
            parts.append(('op', curve('uni2248'))); i += 2
        elif comp[i] == '~':
            parts.append(('op', curve('uni223C'))); i += 1
        else:
            parts.append(('op', bar(comp[i]))); i += 1
    placed = []; x = 49
    for k, (kind, (draw, w)) in enumerate(parts):
        if k > 0:
            prev = parts[k-1]
            double = prev[0] == 'colon' and prev[1][1] > 130 or kind == 'colon' and w > 130
            x += 84 if double else 94
        placed.append((draw, x)); x += w
    return placed, x + 50


# v09: ss01 (chancery script) is no longer frozen: as in STIX, the default script
# is roundhand and ss01 gives chancery. STIX ss01 only affects the script alphabet
# (216 substitutions). FREEZE_SS01 = True restores the v01–v08 behaviour
# (ss01 frozen in the cmap, plus ss19 to get the roundhand back).
FREEZE_SS01 = False
CAL_FEATURE = 'ss19'
CAL_FEATURE_NAME = 'Roundhand script: undo the frozen chancery ss01'


def add_ss19(font, gsub, ss01):
    """Adds CAL_FEATURE: ss01 glyphs (chancery) -> original STIX glyphs (roundhand).
    The feature list stays sorted; LangSys indices are recomputed."""
    inv = {v: k for k, v in ss01.items()}
    lk = ot.Lookup(); lk.LookupType = 1; lk.LookupFlag = 0
    st = ot.SingleSubst(); st.mapping = inv; st.Format = 2
    lk.SubTable = [st]; lk.SubTableCount = 1
    gsub.LookupList.Lookup.append(lk); gsub.LookupList.LookupCount = len(gsub.LookupList.Lookup)
    feat = ot.Feature(); feat.LookupListIndex = [len(gsub.LookupList.Lookup) - 1]; feat.LookupCount = 1
    name = font['name']
    nid = max([n.nameID for n in name.names] + [255]) + 1
    name.setName(CAL_FEATURE_NAME, nid, 3, 1, 0x409)
    fp = ot.FeatureParamsStylisticSet(); fp.Version = 0; fp.UINameID = nid
    feat.FeatureParams = fp
    fr = ot.FeatureRecord(); fr.FeatureTag = CAL_FEATURE; fr.Feature = feat
    old = gsub.FeatureList.FeatureRecord
    assert all(r.FeatureTag != CAL_FEATURE for r in old)
    new = sorted(old + [fr], key=lambda r: r.FeatureTag)   # stable sort
    remap = {id(r): i for i, r in enumerate(new)}
    o2n = [remap[id(r)] for r in old]; idx = remap[id(fr)]
    gsub.FeatureList.FeatureRecord = new; gsub.FeatureList.FeatureCount = len(new)
    for sr in gsub.ScriptList.ScriptRecord:
        lss = ([sr.Script.DefaultLangSys] if sr.Script.DefaultLangSys else []) + \
              [r.LangSys for r in sr.Script.LangSysRecord]
        for ls in lss:
            ls.FeatureIndex = sorted([o2n[i] for i in ls.FeatureIndex] + [idx])
            ls.FeatureCount = len(ls.FeatureIndex)


def mvr(v):
    r = ot.MathValueRecord(); r.Value = int(round(v)); r.DeviceTable = None; return r


def load_all(path):
    f = TTFont(path)
    for tag in f.keys():
        if tag != 'GlyphOrder':
            f[tag]
    return f


def main():
    stix = load_all(os.path.join(OTF, 'STIXTwoMath-Regular.otf'))
    srcfile = {'It': 'BoldIt', 'Regular': 'Bold'} if BOLD else {'It': 'It', 'Regular': 'Regular'}
    src = {(k, s): TTFont(os.path.join(OTF, f'SourceSerif4{s}-{srcfile[k]}.otf'))
           for k in ('It', 'Regular') for s in ('', 'SmText', 'Caption')}
    # widths of the Regular glyphs (accent attachment was measured on the Regular)
    reg_it = TTFont(os.path.join(OTF, 'SourceSerif4-It.otf'))
    top_accent = json.load(open(os.path.join(HERE, 'top_accent.json')))

    order = list(stix.getGlyphOrder())
    cff = stix['CFF '].cff
    td = cff.topDictIndex[0]
    private = td.Private
    hmtx = stix['hmtx'].metrics
    newcs = CharStrings(None, None, cff.GlobalSubrs, private, None, None)
    for g in order:
        newcs[g] = td.CharStrings[g]

    report = {'glyphs': {}, 'cmap': {}, 'kerns': {}, 'constants': {}}
    stix_cmap = stix.getBestCmap()
    cmap_updates = {}
    ssty_new = {}
    new_glyph_info = {}   # name -> dict(src, width, lb)

    def add_glyph(name, font, gname, lb, rb):
        gs = font.getGlyphSet()
        adv = font['hmtx'][gname][0]
        width = adv + lb + rb
        pen = T2CharStringPen(width - private.nominalWidthX, None)
        gs[gname].draw(TransformPen(pen, (1, 0, 0, 1, lb, 0)))
        cs = pen.getCharString(private=private, globalSubrs=cff.GlobalSubrs)
        newcs[name] = cs
        bp = BoundsPen(None)
        gs[gname].draw(TransformPen(bp, (1, 0, 0, 1, lb, 0)))
        xmin = int(round(bp.bounds[0])) if bp.bounds else 0
        hmtx[name] = (width, xmin)
        order.append(name)
        new_glyph_info[name] = {'font': font, 'gname': gname, 'lb': lb, 'width': width,
                                'srcwidth': adv, 'rb': rb,
                                'xmin': bp.bounds[0] if bp.bounds else 0,
                                'xmax': bp.bounds[2] if bp.bounds else 0}
        return name

    sizes = [('', ''), ('SmText', '.ssty'), ('Caption', '.ssty2')]
    # --- italic
    for gname, codes in IT_MAP.items():
        lb, rb = MATHWIDTH.get(gname, (0, 0))
        names = []
        for s, suf in sizes:
            names.append(add_glyph(f'S4it.{gname}{suf}', src[('It', s)], gname, lb, rb))
        ssty_new[names[0]] = names[1:]
        for c in codes:
            cmap_updates[c] = names[0]
            report['cmap'][f'U+{c:04X}'] = names[0]
    # --- upright (digits, punctuation)
    reg_cmap = src[('Regular', '')].getBestCmap()
    for ch in UP_CHARS:
        gname = reg_cmap[ord(ch)]
        lb, rb = COMMAWIDTH.get(gname, (0, 0))
        names = []
        for s, suf in sizes:
            names.append(add_glyph(f'S4up.{gname}{suf}', src[('Regular', s)], gname, lb, rb))
        ssty_new[names[0]] = names[1:]
        cmap_updates[ord(ch)] = names[0]
        report['cmap'][f'U+{ord(ch):04X}'] = names[0]

    # --- v10: upright (\symup), bold (\symbfup, bold digits), bold italic (\symbfit)
    # In the Bold, src is already Bold/BoldIt: bfup and bfit reuse S4up and S4it.
    bfsrc = {s: TTFont(os.path.join(OTF, f'SourceSerif4{s}-Bold.otf')) for s, _ in sizes}
    bfitsrc = {s: TTFont(os.path.join(OTF, f'SourceSerif4{s}-BoldIt.otf')) for s, _ in sizes}
    for gname, codes in UP_LATIN.items():
        names = [add_glyph(f'S4up.{gname}{suf}', src[('Regular', s)], gname, 0, 0) for s, suf in sizes]
        ssty_new[names[0]] = names[1:]
        for c in codes:
            cmap_updates[c] = names[0]; report['cmap'][f'U+{c:04X}'] = names[0]
    for gname, c in BFUP.items():
        if BOLD:
            n0 = f'S4up.{gname}'
        else:
            names = [add_glyph(f'S4bf.{gname}{suf}', bfsrc[s], gname, 0, 0) for s, suf in sizes]
            ssty_new[names[0]] = names[1:]; n0 = names[0]
        cmap_updates[c] = n0; report['cmap'][f'U+{c:04X}'] = n0
    for gname, c in BFIT.items():
        if BOLD:
            n0 = f'S4it.{gname}'
        else:
            lb, rb = MATHWIDTH.get(gname, (0, 0))
            names = [add_glyph(f'S4bfit.{gname}{suf}', bfitsrc[s], gname, lb, rb) for s, suf in sizes]
            ssty_new[names[0]] = names[1:]; n0 = names[0]
        cmap_updates[c] = n0; report['cmap'][f'U+{c:04X}'] = n0

    # --- frozen ss01 (only if FREEZE_SS01)
    gsub = stix['GSUB'].table
    ss01_idx = [fr.Feature.LookupListIndex for fr in gsub.FeatureList.FeatureRecord if fr.FeatureTag == 'ss01'][0]
    ss01 = {}
    for li in ss01_idx:
        for st in gsub.LookupList.Lookup[li].SubTable:
            ss01.update(st.mapping)
    for c, g in stix_cmap.items():
        if FREEZE_SS01 and g in ss01 and c not in cmap_updates:
            cmap_updates[c] = ss01[g]
    # The ss01 glyphs get the substitutions of their base glyph (ssty above
    # all: u1D49C.ss01 -> u1D49C.ssty.ss01). Needed when they are reached
    # without ss01: frozen in the cmap (FREEZE_SS01), or, since v13, through
    # the FE00 variation sequences (see the cmap section).
    ss01_extended = {}
    for li, lk in enumerate(gsub.LookupList.Lookup):
        if li in ss01_idx:
            continue
        for st in lk.SubTable:
            if lk.LookupType == 1:
                for k in list(st.mapping):
                    if k in ss01 and ss01[k] not in st.mapping:
                        st.mapping[ss01[k]] = ss01.get(st.mapping[k], st.mapping[k])
                        ss01_extended[li] = ss01_extended.get(li, 0) + 1
            elif lk.LookupType == 3:
                for k in list(st.alternates):
                    if k in ss01 and ss01[k] not in st.alternates:
                        st.alternates[ss01[k]] = [ss01.get(a, a) for a in st.alternates[k]]
                        ss01_extended[li] = ss01_extended.get(li, 0) + 1
    report['ss01_extended_lookups'] = {str(li): n for li, n in ss01_extended.items()}
    # ssty: size variants of the Source glyphs
    ssty_idx = [fr.Feature.LookupListIndex for fr in gsub.FeatureList.FeatureRecord if fr.FeatureTag == 'ssty'][0]
    for li in ssty_idx:
        for st in gsub.LookupList.Lookup[li].SubTable:
            st.alternates.update(ssty_new)
    # v0.9: ssty glyphs of italic Rho and Theta symbol exchanged
    for li in ssty_idx:
        for st in gsub.LookupList.Lookup[li].SubTable:
            alt = st.alternates
            if RHO_IT in alt:
                assert alt[RHO_IT][0] == f'{THETASYM_IT}.ssty' and alt[THETASYM_IT][0] == f'{RHO_IT}.ssty'
                alt[RHO_IT], alt[THETASYM_IT] = alt[THETASYM_IT], alt[RHO_IT]
    # --- v08: ss19 = roundhand script (STIX default), undoes the frozen ss01
    # (STIX ss01 = chancery, frozen in the cmap); unused since v09
    if FREEZE_SS01:
        add_ss19(stix, gsub, ss01)
    ssty_all = {}
    for li in ssty_idx:
        for st in gsub.LookupList.Lookup[li].SubTable:
            ssty_all.update(st.alternates)

    # --- Bold: STIX real bold glyphs (Greek, script, fraktur)
    if BOLD:
        for c, t in BOLD_MAP.items():
            if c in stix_cmap and t in stix_cmap:
                g = stix_cmap[t]
                if FREEZE_SS01:
                    g = ss01.get(g, g)   # frozen ss01 (bold script)
                cmap_updates[c] = g
                report['cmap'][f'U+{c:04X}'] = f'{g} (STIX bold)'

    # --- amssymb variants and arrow pieces: encode the unencoded STIX glyphs
    for cmd, g, code in AMS_EXTRAS + ARROW_PIECES:
        assert g in order and code not in stix_cmap, (g, hex(code))
        cmap_updates[code] = g
        report['cmap'][f'U+{code:04X}'] = f'{g} (\\{cmd})'

    # --- v03: precomposed colon symbols
    stix_gs = stix.getGlyphSet()
    for cmd, code, comp in COLON_GLYPHS:
        placed, width = build_colon_glyph(stix_gs, comp)
        name = f'colon.{cmd}'
        pen = T2CharStringPen(width - private.nominalWidthX, None)
        bp = BoundsPen(None)
        for draw, dx in placed:
            draw(pen, dx); draw(bp, dx)
        newcs[name] = pen.getCharString(private=private, globalSubrs=cff.GlobalSubrs)
        hmtx[name] = (width, int(round(bp.bounds[0])))
        order.append(name)
        new_glyph_info[name] = {'width': width, 'lb': 0, 'rb': 0, 'xmax': bp.bounds[2]}
        cmap_updates[code] = name
        report['cmap'][f'U+{code:04X}'] = f'{name} (\\{cmd} = {comp})'

    # --- v03: ≝ (U+225D) with “def” in Source Serif 4 Caption
    cap = src[('Regular', 'Caption')]; cgs = cap.getGlyphSet()
    stix_def = _Contours(stix_gs, 'uni225D').items
    bars = [(rp, b) for rp, b in stix_def if b[3] < 400]
    letters = [b for rp, b in stix_def if b[1] >= 400]
    lx0 = min(b[0] for b in letters); lx1 = max(b[2] for b in letters)
    base_y = min(b[1] for b in letters)          # 460: baseline of “def”
    # ink boxes of the Source letters
    ink = {}
    for g in 'def':
        b = BoundsPen(None); cgs[g].draw(b); ink[g] = b.bounds
    TRACK = -20   # tracking between letters (Source units)
    xs = []; x = 0
    for g in 'def':
        xs.append(x); x += cap['hmtx'][g][0] + TRACK
    ink_x0 = xs[0] + ink['d'][0]; ink_x1 = xs[2] + ink['f'][2]
    scale = DEF_SCALE
    bar_c = (min(b[0] for _, b in bars) + max(b[2] for _, b in bars)) / 2
    off = bar_c - scale * (ink_x0 + ink_x1) / 2
    name = 'uni225D.s4'
    width = stix['hmtx']['uni225D'][0]
    pen = T2CharStringPen(width - private.nominalWidthX, None); bp = BoundsPen(None)
    if BOLD:
        def _bars(p):
            for rp, b in bars: rp.replay(p)
        eb = embolden_path(_bars); eb.draw(pen); eb.draw(bp)
    else:
        for rp, b in bars:
            rp.replay(pen); rp.replay(bp)
    for g, gx in zip('def', xs):
        tr = (scale, 0, 0, scale, off + scale * gx, base_y)
        cgs[g].draw(TransformPen(pen, tr)); cgs[g].draw(TransformPen(bp, tr))
    newcs[name] = pen.getCharString(private=private, globalSubrs=cff.GlobalSubrs)
    hmtx[name] = (width, int(round(bp.bounds[0])))
    order.append(name)
    new_glyph_info[name] = {'width': width, 'lb': 0, 'rb': 0, 'xmax': bp.bounds[2]}
    cmap_updates[0x225D] = name
    report['cmap']['U+225D'] = f'{name} (def in SourceSerif4Caption, scale {scale}; STIX: {lx0}-{lx1})'

    # --- v0.9: ⦀ redrawn as ‖ plus a third bar (same weight, pitch and height)
    bars = [b for _, b in _Contours(stix_gs, VERT).items]
    assert len(bars) == 2
    x0, x1 = sorted(b[0] for b in bars)
    width = hmtx[VERT][0] + x1 - x0
    pen = T2CharStringPen(width - private.nominalWidthX, None)
    for k in range(3):
        dx = k * (x1 - x0)
        _rect(pen, x0 + dx, bars[0][1], x0 + dx + bars[0][2] - bars[0][0], bars[0][3])
    newcs[VVERT] = pen.getCharString(private=private, globalSubrs=cff.GlobalSubrs)
    hmtx[VVERT] = (width, x0)
    report['delimiters'] = {VVERT: f'redrawn from {VERT}, width {width}'}

    # --- v0.9: assembly pieces of ⟦ ⟧ (unencoded)
    for g, mirrored in BRACKS:
        pieces, width = brack_pieces(stix_gs, g, mirrored)
        for part, contours in pieces.items():
            name = f'{g}.{part}'
            pen = T2CharStringPen(width - private.nominalWidthX, None); bp = BoundsPen(None)
            for ct in contours:
                for q in (pen, bp):
                    q.moveTo(ct[0])
                    for pt in ct[1:]: q.lineTo(pt)
                    q.closePath()
            newcs[name] = pen.getCharString(private=private, globalSubrs=cff.GlobalSubrs)
            hmtx[name] = (width, int(round(bp.bounds[0])))
            order.append(name)
            new_glyph_info[name] = {'width': width, 'lb': 0, 'rb': 0, 'xmax': bp.bounds[2]}
        report['delimiters'][g] = 'assembly pieces .bot .ext .top'

    # --- v0.9: large / and \ at the heights of [ (.s1-.s4 redrawn, .s5-.s12 added)
    models = slash_models(stix_gs)
    for g, mirrored in SLASHES:
        for k in range(1, SLASH_SIZES + 1):
            bp = BoundsPen(None); stix_gs[f'bracketleft.s{k}'].draw(bp)
            ct, width = slash_shape(models, bp.bounds[1], bp.bounds[3])
            if mirrored:
                ct = [(width - x, y) for x, y in reversed(ct)]
            name = f'{g}.s{k}'
            pen = T2CharStringPen(width - private.nominalWidthX, None)
            pen.moveTo(ct[0])
            for pt in ct[1:]: pen.lineTo(pt)
            pen.closePath()
            newcs[name] = pen.getCharString(private=private, globalSubrs=cff.GlobalSubrs)
            hmtx[name] = (width, min(x for x, y in ct))
            if name not in order:
                order.append(name)
                new_glyph_info[name] = {'width': width, 'lb': 0, 'rb': 0, 'xmax': max(x for x, y in ct)}
        report['delimiters'][g] = f'{SLASH_SIZES} sizes at the heights of ['

    # --- Bold: embolden the STIX glyphs (and the composed colons)
    if BOLD:
        final = dict(stix_cmap); final.update(cmap_updates)
        boldg = {g for c, g in final.items() if any(a <= c <= b for a, b in BOLD_RANGES)}
        boldg |= {final[c] for c in BOLD_MAP if c in final}
        boldg |= {ss01[k] for k in list(boldg) if k in ss01}
        for g in list(boldg):
            boldg.update(ssty_all.get(g, []))
        targets = [g for g in order if not g.startswith(('S4it.', 'S4up.')) and g != 'uni225D.s4'
                   and g not in boldg]
        report['bold_stix'] = len(boldg)
        for g in targets:
            cs = newcs[g]
            eb = embolden_path(cs.draw)
            if eb is None:
                continue
            width = hmtx[g][0]
            pen = T2CharStringPen(width - private.nominalWidthX, None)
            eb.draw(pen)
            newcs[g] = pen.getCharString(private=private, globalSubrs=cff.GlobalSubrs)
            hmtx[g] = (width, int(round(eb.bounds[0])))
            if g in new_glyph_info:
                new_glyph_info[g]['xmax'] = eb.bounds[2]
        report['embolden'] = f'{len(targets)} STIX glyphs emboldened by {EMBOLDEN}'

    # --- \mapstochar piece (after emboldening: copies the final outline).
    # amsmath's \arrowfill@ backs up 14 mu (2 x -7 mu) after \mapstochar\relbar;
    # with an empty label the → tail then starts at the bar's left edge.
    src_g, name, code = MAPSTO_PIECE
    assert src_g in order and code not in stix_cmap, (src_g, hex(code))
    upem = stix['head'].unitsPerEm
    width = (round(14 * upem / 18) - hmtx['uni2212'][0]
             + hmtx[src_g][1] - hmtx['uni2192'][1])
    pen = T2CharStringPen(width - private.nominalWidthX, None); bp = BoundsPen(None)
    newcs[src_g].draw(pen); newcs[src_g].draw(bp)
    newcs[name] = pen.getCharString(private=private, globalSubrs=cff.GlobalSubrs)
    hmtx[name] = (width, hmtx[src_g][1])
    order.append(name)
    new_glyph_info[name] = {'width': width, 'lb': 0, 'rb': 0, 'xmax': bp.bounds[2]}
    cmap_updates[code] = name
    report['cmap'][f'U+{code:04X}'] = f'{name} (\\mapstochar, copy of {src_g}, width {width})'

    # --- CFF
    td.CharStrings = newcs
    td.charset = order
    cff.fontNames = [PSNAME]
    td.FullName = FULLNAME
    td.Weight = STYLE
    td.FamilyName = FAMILY
    td.Notice = ('Serif4 Math: derived from STIX Two Math and Source Serif 4. '
                 'Licensed under the SIL Open Font License 1.1.')
    td.Copyright = ('Copyright 2026 Vincent Jalby; '
                    'Copyright 2001-2021 The STIX Fonts Project Authors, with Reserved Font Name TM Math; '
                    'Copyright 2014-2023 Adobe, with Reserved Font Name Source.')
    td.version = VERSION
    stix.setGlyphOrder(order)

    # --- cmap
    for st in stix['cmap'].tables:
        if st.format in (4, 12):
            for c, g in cmap_updates.items():
                if c <= 0xFFFF or st.format == 12:
                    st.cmap[c] = g

    # --- v13: variation sequences of the script letters (cmap format 14):
    # FE00 = chancery, FE01 = roundhand. Unicode standardizes them for the 26
    # script capitals (StandardizedVariants.txt); they are also given to the
    # lowercase and bold script, which lua-unicode-math looks up for
    # \symcal / \symscr. The default style keeps a default entry (None).
    final = dict(stix_cmap); final.update(cmap_updates)
    inv01 = {v: k for k, v in ss01.items()}
    uvs = {0xFE00: {}, 0xFE01: {}}
    for c, g in sorted(final.items()):
        if FREEZE_SS01 and g in inv01:
            chancery, roundhand = g, inv01[g]
        elif not FREEZE_SS01 and g in ss01:
            chancery, roundhand = ss01[g], g
        else:
            continue
        uvs[0xFE00][c] = None if chancery == g else chancery
        uvs[0xFE01][c] = None if roundhand == g else roundhand
    for st in stix['cmap'].tables:
        if st.format == 14:
            for vs, seqs in uvs.items():
                old = {u: g for u, g in st.uvsDict.get(vs, [])}
                assert not set(old) & set(seqs), vs
                old.update(seqs)
                st.uvsDict[vs] = sorted(old.items())
    report['variation_sequences'] = {f'U+{vs:04X}': len(s) for vs, s in uvs.items()}

    # --- GDEF: new glyphs = base
    gd = stix['GDEF'].table
    for g in new_glyph_info:
        gd.GlyphClassDef.classDefs[g] = 1

    # --- MATH
    math = stix['MATH'].table
    mc = math.MathConstants
    for name, fac, origin in MATH_CONSTANTS:
        if name == 'RadicalDegreeBottomRaisePercent':
            old = getattr(mc, name); new = int(round(old * fac)); setattr(mc, name, new)
        else:
            old = getattr(mc, name).Value; new = int(round(old * fac)); getattr(mc, name).Value = new
        report['constants'][name] = f'{old} -> {new} (x{fac}, {origin})'
    if BOLD:
        for name in RULE_CONSTANTS:
            r = getattr(mc, name); old = r.Value; r.Value = old + EMBOLDEN
            report['constants'][name] = f'{old} -> {r.Value} (+{EMBOLDEN}, bold)'

    gid = {g: i for i, g in enumerate(order)}
    gi = math.MathGlyphInfo
    # accent attachment
    ta = gi.MathTopAccentAttachment
    tad = dict(zip(ta.TopAccentCoverage.glyphs, ta.TopAccentAttachment))
    char_of = {'dotlessi': 'ı', 'uni0237': 'ȷ', 'uni2113': 'ℓ', 'hbar': 'ħ'}
    for gname in IT_MAP:
        ch = char_of.get(gname, gname)
        base = f'S4it.{gname}'
        S = top_accent[ch]
        lb, rb = MATHWIDTH.get(gname, (0, 0))
        w0 = reg_it['hmtx'][gname][0] + lb + rb   # width of the measured Regular glyph
        for suf in ('', '.ssty', '.ssty2'):
            n = base + suf
            tad[n] = mvr(S * new_glyph_info[n]['width'] / w0)
    # v10: bold italic = measured italic attachment × BoldIt width / It width
    if not BOLD:
        for gname in BFIT:
            S = top_accent[gname]
            lb, rb = MATHWIDTH.get(gname, (0, 0))
            w0 = reg_it['hmtx'][gname][0] + lb + rb
            for suf in ('', '.ssty', '.ssty2'):
                n = f'S4bfit.{gname}{suf}'
                tad[n] = mvr(S * new_glyph_info[n]['width'] / w0)
    # v10: upright and bold upright = centre of the ink
    for n, info in new_glyph_info.items():
        if n.startswith(('S4up.', 'S4bf.')) and n.split('.')[1] in UP_LATIN:
            tad[n] = mvr((info['xmin'] + info['xmax']) / 2)
    gl = sorted(tad, key=gid.get)
    ta.TopAccentCoverage.glyphs = gl
    ta.TopAccentAttachment = [tad[g] for g in gl]
    ta.TopAccentAttachmentCount = len(gl)

    # Italic correction: reproduces the luaotfload computation (itlc) on the
    # original Source font, before the mathwidth side bearings:
    #   italic = max(0, xmax_orig - width_orig + 20)
    # i.e., in the widened box, max(0, xmax - width + rb + 20).
    # Checked against \fbox measurements of Source Serif 4 It under luaotfload.
    ic = gi.MathItalicsCorrectionInfo
    icd = dict(zip(ic.Coverage.glyphs, ic.ItalicsCorrection))
    # v10: bold italic, same formula; upright and bold upright: right overhang only.
    for n, info in new_glyph_info.items():
        if n.startswith(('S4it.', 'S4bfit.')):
            it = max(0, round(info['xmax'] - info['width'] + info['rb'] + ITALIC_ALLOWANCE))
        elif n.startswith(('S4up.', 'S4bf.')) and n.split('.')[1] in UP_LATIN:
            it = round(info['xmax'] - info['width'])
            it = it if it >= 10 else 0   # only a real overhang (f)
        else:
            continue
        if it > 0:
            icd[n] = mvr(it)
            report.setdefault('italic', {})[n] = it
    gl = sorted(icd, key=gid.get)
    ic.Coverage.glyphs = gl
    ic.ItalicsCorrection = [icd[g] for g in gl]
    ic.ItalicsCorrectionCount = len(gl)

    # MathKern: subscript cut-ins (bottom right)
    ki = gi.MathKernInfo
    kd = dict(zip(ki.MathKernCoverage.glyphs, ki.MathKernInfoRecords))
    for L, suf, pre in [(L, suf, pre) for L in KERN_LETTERS for suf in ('', '.ssty', '.ssty2')
                        for pre in (('S4it.',) if BOLD else ('S4it.', 'S4bfit.'))]:
        if True:   # (keeps the original loop indentation)
            n = f'{pre}{L}{suf}'
            info = new_glyph_info[n]
            segs = segments(info['font'].getGlyphSet(), info['gname'])
            w = info['width']
            heights, kerns = [], []
            for y0, y1 in KERN_BANDS:
                ink = ink_right_band(segs, max(y0, -50), y1) + info['lb']
                kerns.append(min(0, int(round(-(w - ink - KERN_CLEARANCE) / 10.0) * 10)))
                heights.append(y1)
            kerns.append(0)
            mk = ot.MathKern()
            mk.HeightCount = len(heights)
            mk.CorrectionHeight = [mvr(h) for h in heights]
            mk.KernValue = [mvr(k) for k in kerns]
            rec = ot.MathKernInfoRecord()
            rec.TopRightMathKern = rec.TopLeftMathKern = rec.BottomLeftMathKern = None
            rec.BottomRightMathKern = mk
            kd[n] = rec
            report['kerns'][n] = {'heights': heights, 'kerns': kerns}
    gl = sorted(kd, key=gid.get)
    ki.MathKernCoverage.glyphs = gl
    ki.MathKernInfoRecords = [kd[g] for g in gl]
    ki.MathKernCount = len(gl)

    # v0.9: delimiter assemblies
    mv = math.MathVariants
    vert = dict(zip(mv.VertGlyphCoverage.glyphs, mv.VertGlyphConstruction))
    # ‖: same connector lengths for both parts, so that the sizes follow |
    overlap = vert[VERT].GlyphAssembly.PartRecords[0].EndConnectorLength
    for r in vert[VERT].GlyphAssembly.PartRecords:
        r.StartConnectorLength = r.EndConnectorLength = overlap
    # ⦀: same construction as ‖
    vert[VVERT] = copy.deepcopy(vert[VERT])
    for r in vert[VVERT].MathGlyphVariantRecord: r.VariantGlyph = VVERT
    for r in vert[VVERT].GlyphAssembly.PartRecords: r.glyph = VVERT
    # ⟦ ⟧: same assembly as [
    for g, _ in BRACKS:
        vert[g].GlyphAssembly = copy.deepcopy(vert['bracketleft'].GlyphAssembly)
        for r, part in zip(vert[g].GlyphAssembly.PartRecords, ('bot', 'ext', 'top'), strict=True):
            r.glyph = f'{g}.{part}'
    # / \: same sizes as [ (the base size is kept)
    for g, _ in SLASHES:
        recs = copy.deepcopy(vert['bracketleft'].MathGlyphVariantRecord[1:SLASH_SIZES + 1])
        for k, r in enumerate(recs, 1):
            assert r.VariantGlyph == f'bracketleft.s{k}'
            r.VariantGlyph = f'{g}.s{k}'
        vert[g].MathGlyphVariantRecord[1:] = recs
        vert[g].VariantCount = SLASH_SIZES + 1
    gl = sorted(vert, key=gid.get)
    mv.VertGlyphCoverage.glyphs = gl
    mv.VertGlyphConstruction = [vert[g] for g in gl]
    mv.VertGlyphCount = len(gl)

    # v0.9: right arrow head: connector on the side of the shaft
    fixed = []
    for g, k in zip(mv.HorizGlyphCoverage.glyphs, mv.HorizGlyphConstruction):
        for r in (k.GlyphAssembly.PartRecords if k.GlyphAssembly else []):
            if r.glyph == ARROW_HEAD and r.StartConnectorLength == 0:
                r.StartConnectorLength, r.EndConnectorLength = r.EndConnectorLength, 0
                fixed.append(g)
    assert fixed
    report['arrow_heads'] = fixed

    # --- names
    name = stix['name']
    name.names = [n for n in name.names if n.nameID not in (16, 17, 21, 22)]
    vers = f'Version {VERSION}'
    recs = {
        0: ('Copyright 2026 Vincent Jalby. '
            'Copyright 2001-2021 The STIX Fonts Project Authors (https://github.com/stipub/stixfonts), '
            'with Reserved Font Name ‘TM Math’. '
            'Copyright 2014-2023 Adobe (http://www.adobe.com/), with Reserved Font Name ‘Source’.'),
        1: FAMILY, 2: STYLE, 3: f'{VERSION};NONE;{PSNAME}', 4: FULLNAME,
        5: vers, 6: PSNAME,
        7: ('STIX Fonts and STIX Two are trademarks of The Institute of Electrical and Electronics '
            'Engineers, Inc. Source is a trademark of Adobe in the United States and/or other countries.'),
        8: 'Tiro Typeworks Ltd; Adobe',
        9: 'STIX Two Math: Ross Mills, John Hudson & Paul Hanslow (Tiro Typeworks). Source Serif 4: Frank Grießhammer.',
        10: ('Serif4 Math: STIX Two Math 2.13 adapted to Source Serif 4 (4.005), with the Latin '
             'italic, upright, bold and bold italic letters, digits and punctuation of Source Serif 4; '
             'optical sizes as ssty variants.'),
        13: ('This Font Software is licensed under the SIL Open Font License, Version 1.1. '
             'This license is available with a FAQ at: https://openfontlicense.org'),
        14: 'https://openfontlicense.org',
    }
    for nid, txt in recs.items():
        name.setName(txt, nid, 3, 1, 0x409)
        if name.getName(nid, 1, 0, 0) is not None:
            name.setName(txt, nid, 1, 0, 0)
    stix['head'].fontRevision = float(VERSION)
    os2 = stix['OS/2']; os2.achVendID = 'NONE'
    if BOLD:
        os2.usWeightClass = 700
        os2.fsSelection = (os2.fsSelection & ~0x0040) | 0x0020   # BOLD, not REGULAR
        stix['head'].macStyle |= 1
    if 'DSIG' in stix:
        del stix['DSIG']

    # the font goes to ../fonts (the deliverables), the report to out/
    out_dir = os.path.join(HERE, 'out'); os.makedirs(out_dir, exist_ok=True)
    font_dir = os.path.join(ROOT, 'fonts'); os.makedirs(font_dir, exist_ok=True)
    tmp = os.path.join(out_dir, f'{PSNAME}.unsubr.otf')
    stix.save(tmp)
    out = os.path.join(font_dir, f'{PSNAME}.otf')
    try:
        import cffsubr
        f = TTFont(tmp); cffsubr.subroutinize(f); f.save(out); os.remove(tmp)
    except Exception as e:  # no cffsubr: font left unsubroutinized
        print('cffsubr unavailable:', e); shutil.move(tmp, out)
    report['glyphs'] = {'total': len(order), 'new': len(new_glyph_info)}
    json.dump(report, open(os.path.join(out_dir, f'build-report-{STYLE}.json'), 'w'), indent=1, ensure_ascii=False)
    print('wrote', out, os.path.getsize(out), 'bytes,', len(order), 'glyphs')


if __name__ == '__main__':
    main()
