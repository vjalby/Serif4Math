"""Geometry helpers: rightmost / leftmost ink at a given height."""
from fontTools.pens.basePen import BasePen

class _Flat(BasePen):
    def __init__(self, gs=None):
        super().__init__(gs); self.segs = []; self.cur = None; self.start = None
    def _moveTo(self, p): self.cur = self.start = p
    def _lineTo(self, p): self.segs.append((self.cur, p)); self.cur = p
    def _curveToOne(self, a, b, c):
        p0 = self.cur
        for i in range(1, 17):
            t = i / 16
            q = tuple((1-t)**3*p0[k] + 3*(1-t)**2*t*a[k] + 3*(1-t)*t*t*b[k] + t**3*c[k] for k in (0, 1))
            self.segs.append((self.cur, q)); self.cur = q
    def _closePath(self):
        if self.cur != self.start: self.segs.append((self.cur, self.start))
    _endPath = _closePath

def segments(gs, g):
    p = _Flat(gs); gs[g].draw(p); return p.segs

def ink_x(segs, y, side=max):
    xs = [x0 + (y-y0)*(x1-x0)/(y1-y0) for (x0, y0), (x1, y1) in segs if (y0-y)*(y1-y) <= 0 and y0 != y1]
    return side(xs) if xs else None

def ink_right_band(segs, y0, y1, step=10):
    """rightmost ink between two heights"""
    vals = [ink_x(segs, y) for y in range(int(y0), int(y1)+1, step)]
    vals = [v for v in vals if v is not None]
    return max(vals) if vals else None
