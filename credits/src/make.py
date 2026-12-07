#!/usr/bin/env python3
"""Kanau Labs — end-credit logo system.

    python3 make.py <out_dir>          # writes every SVG / PNG deliverable into <out_dir>

Decisions (client): the name is "Kanau Labs" (no LLC); black and white; the credit reads
"LIGHTING CONTROL BY Kanau Labs"; the mark follows the Kanau app icon and its design is not changed.
The same lockups come in three finishes of the icon:
  line   the icon in one flat ink: its outline as a ring, its five lit faders solid (first choice for end credits)
  bw     a vector rebuild of the app icon file (img/icon.png) with the hue removed and nothing else changed
  color  the same rebuild in the app's own colours
All geometry is measured from the app's icon file (180 px). All type is Manrope, outlined, so the SVGs need no fonts.
"""
import os, sys, subprocess
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

HERE = os.path.dirname(os.path.abspath(__file__))
MAN = '/usr/share/fonts/truetype/manrope/Manrope-{}.ttf'
S = 180.0                                    # icon size; every ratio below is a fraction of S
# The Kanau app icon, measured from the app's own icon file (img/icon.png, 180 px) to sub-pixel accuracy.
# Content box = the middle 3/4 of the tile; five tracks at a pitch of 163/1024; pills lit to 55/100/44/68/30 %.
# The glow is the lit pills blurred as one layer whose alpha is applied twice (bright where two glows meet).
# All values are in 180-unit icon space.
U = S / 1024
ICON = dict(pitch=163 * U, w=110 * U, top=22.5, bottom=157.5, level=[0.55, 1.0, 0.44, 0.68, 0.30], r=0.2237)
ICON['x0'] = S / 2 - (4 * ICON['pitch'] + ICON['w']) / 2
TILE = '#09090b'; TRACK = '#131317'; RIM = ('#ffffff', 0.028, 1.0)          # track edge: white hairline (colour, opacity, width)
FADER = [((212, 208, 200), (150, 146, 138)), ((255, 196, 72), (214, 120, 14)), ((186, 224, 192), (116, 176, 132)),
         ((246, 202, 210), (214, 148, 163)), ((172, 200, 238), (108, 146, 198))]            # pill gradients, top -> bottom
GLOW = [(0, 4.75, (114, 141, 164), 0.833), (1, 4.87, (205, 139, 30), 1.000), (1, 18.00, (178, 106, 1), 1.000), (2, 9.50, (82, 93, 70), 1.000), (3, 10.08, (255, 242, 243), 0.911), (4, 7.99, (204, 204, 255), 0.896)]   # (pill, blur sigma, colour, opacity), composited in this order
EM_PER_CAP = 1 / 0.72                        # Manrope: cap height = 0.72 em

SPEC = dict(
    gap=0.245,                               # icon edge -> ink of the K stem
    weight='Bold', track=0.015, word_gap=0.38,   # the name: Manrope Bold, +15/1000 em, hand-set word space (em, ink to ink)
    # logo (icon + name)
    logo_cap=0.326, logo_base=0.650,
    # credit (icon + "LIGHTING CONTROL BY" over the name)
    phrase='LIGHTING CONTROL BY', d_cap=0.105, d_weight='SemiBold',
    c_cap=0.300, c_gap=0.135,                # name cap height; descriptor baseline -> name cap line
    # stacked (closing card)
    st_cap=0.180, st_gap=0.21, st_d_cap=0.063, st_d_gap=0.085,
)

_c = {}
def font(w):
    if w not in _c:
        p = MAN.format(w); _c[w] = (hb.Font(hb.Face(hb.Blob.from_file_path(p))), TTFont(p))
    return _c[w]

def _run(s, weight, track):
    """shape a run: [(glyph name, x offset in font units)], advance, (ink left, ink right) in font units"""
    hf, tt = font(weight); upem = tt['head'].unitsPerEm
    buf = hb.Buffer(); buf.add_str(s); buf.guess_segment_properties(); hb.shape(hf, buf, {'kern': True, 'liga': True})
    gs = tt.getGlyphSet(); order = tt.getGlyphOrder(); pen = 0; out = []; lo, hi = 1e9, -1e9
    for i, (inf, pos) in enumerate(zip(buf.glyph_infos, buf.glyph_positions)):
        n = order[inf.codepoint]; bp = BoundsPen(gs); gs[n].draw(bp)
        if bp.bounds: lo = min(lo, pen + pos.x_offset + bp.bounds[0]); hi = max(hi, pen + pos.x_offset + bp.bounds[2])
        out.append((n, pen + pos.x_offset)); pen += pos.x_advance + (track * upem if i < len(s) - 1 else 0)
    return out, lo, hi

def set_ink(s, x, base, cap, weight, track, fill, anchor='l'):
    """outlined text placed by its INK edge (anchor l/c/r at x). Returns (svg, ink_left, ink_right)."""
    hf, tt = font(weight); k = cap / tt['OS/2'].sCapHeight; gs = tt.getGlyphSet()
    run, lo, hi = _run(s, weight, track); lo *= k; hi *= k
    x0 = {'l': x - lo, 'c': x - (lo + hi) / 2, 'r': x - hi}[anchor]; parts = []
    for n, gx in run:
        sp = SVGPathPen(gs); gs[n].draw(TransformPen(sp, (1, 0, 0, -1, gx, 0))); d = sp.getCommands()
        if d: parts.append(d)
    return f'<path transform="translate({x0:.3f} {base:.3f}) scale({k:.5f})" fill="{fill}" d="{" ".join(parts)}"/>', x0 + lo, x0 + hi

def name(x, base, cap, fill, anchor='l'):
    """'Kanau Labs' with the word space set by hand. Returns (svg, ink_left, ink_right)."""
    p = SPEC
    def build(x):
        a, l, r = set_ink('Kanau', x, base, cap, p['weight'], p['track'], fill)
        b, _, r2 = set_ink('Labs', r + p['word_gap'] * cap * EM_PER_CAP, base, cap, p['weight'], p['track'], fill)
        return a + b, l, r2
    s, l, r = build(0)
    return build({'l': x, 'c': x - (l + r) / 2, 'r': x - r}[anchor] - (l if anchor == 'l' else 0) + (0 if anchor != 'l' else l))

def fit_track(s, cap, weight, width):
    """letter-spacing (em) that makes the ink of `s` exactly `width` wide"""
    lo, hi = 0.0, 0.6
    for _ in range(40):
        m = (lo + hi) / 2; _, l, r = set_ink(s, 0, 0, cap, weight, m, '#000')
        lo, hi = (m, hi) if r - l < width else (lo, m)
    return (lo + hi) / 2

def _squircle(x, y, w):
    """the iOS continuous-corner icon silhouette as segments: [('M', p), ('L', p), ('C', p1, p2, p3), ...], clockwise"""
    r = w * ICON['r']
    a, b, c, d, e, f, g = 1.52866483, 1.08849296, 0.86840694, 0.63149379, 0.07491139, 0.37282383, 0.16905956
    P = lambda cx, cy, sx, sy, u, v: (cx + sx * u * r, cy + sy * v * r)
    x1, y1 = x + w, y + w
    tr = lambda u, v: P(x1, y, -1, 1, u, v); br = lambda u, v: P(x1, y1, -1, -1, u, v)
    bl = lambda u, v: P(x, y1, 1, -1, u, v); tl = lambda u, v: P(x, y, 1, 1, u, v)
    return [('M', tl(a, 0)), ('L', tr(a, 0)), ('C', tr(b, 0), tr(c, 0), tr(d, e)), ('C', tr(f, g), tr(g, f), tr(e, d)), ('C', tr(0, c), tr(0, b), tr(0, a)),
            ('L', br(0, a)), ('C', br(0, b), br(0, c), br(e, d)), ('C', br(g, f), br(f, g), br(d, e)), ('C', br(c, 0), br(b, 0), br(a, 0)),
            ('L', bl(a, 0)), ('C', bl(b, 0), bl(c, 0), bl(d, e)), ('C', bl(f, g), bl(g, f), bl(e, d)), ('C', bl(0, c), bl(0, b), bl(0, a)),
            ('L', tl(0, a)), ('C', tl(0, b), tl(0, c), tl(e, d)), ('C', tl(g, f), tl(f, g), tl(d, e)), ('C', tl(c, 0), tl(b, 0), tl(a, 0))]

def _d(segs, close=True):
    f = lambda q: f'{q[0]:.3f} {q[1]:.3f}'
    return ' '.join(s[0] + ' '.join(f(q) for q in s[1:]) for s in segs) + (' Z' if close else '')

def squircle(x, y, w):
    """the iOS continuous-corner icon silhouette (path data)"""
    return _d(_squircle(x, y, w))

def _inset(segs, t, N=601):
    """the same outline moved inward by t everywhere: a true parallel curve. Each cubic's parallel is sampled exactly,
    neighbouring parallels are trimmed where they cross (the iOS outline has slight tangent breaks at its joints),
    and one cubic is fitted to each piece by least squares. Returns (segments, worst deviation of the fit)."""
    import numpy as np
    B = lambda P, u: ((1 - u) ** 3)[:, None] * P[0] + (3 * (1 - u) ** 2 * u)[:, None] * P[1] + (3 * (1 - u) * u ** 2)[:, None] * P[2] + (u ** 3)[:, None] * P[3]
    dB = lambda P, u: (3 * (1 - u) ** 2)[:, None] * (P[1] - P[0]) + (6 * (1 - u) * u)[:, None] * (P[2] - P[1]) + (3 * u ** 2)[:, None] * (P[3] - P[2])
    nrm = lambda v: np.stack([-v[:, 1], v[:, 0]], 1) / np.hypot(v[:, 0], v[:, 1])[:, None]       # inward, for a clockwise path (y down)
    items = []; cur = None
    for s in segs:                              # exact parallels: lines as two points, cubics as dense samples + unit tangents
        if s[0] == 'M': cur = np.array(s[1], float); continue
        if s[0] == 'L':
            q = np.array(s[1], float); n = nrm((q - cur)[None])[0]; items.append(['L', cur + t * n, q + t * n]); cur = q; continue
        P = np.array([cur, s[1], s[2], s[3]], float); u = np.linspace(0, 1, N); d = dB(P, u)
        items.append(['C', B(P, u) + t * nrm(d), d / np.hypot(d[:, 0], d[:, 1])[:, None]]); cur = P[3]
    def cross(p1, p2, p3, p4):                  # intersection of two short segments, or None
        r, s = p2 - p1, p4 - p3; den = r[0] * s[1] - r[1] * s[0]
        if abs(den) < 1e-14: return None
        a = ((p3 - p1)[0] * s[1] - (p3 - p1)[1] * s[0]) / den; b = ((p3 - p1)[0] * r[1] - (p3 - p1)[1] * r[0]) / den
        return p1 + a * r if -1e-9 <= a <= 1 + 1e-9 and -1e-9 <= b <= 1 + 1e-9 else None
    for k in range(len(items)):                 # trim two neighbouring curve parallels at their crossing
        a, b = items[k], items[(k + 1) % len(items)]
        if a[0] != 'C' or b[0] != 'C' or np.hypot(*(a[1][-1] - b[1][0])) < 1e-9: continue
        Qa, Qb = a[1], b[1]; m = N // 4; ta, tb = Qa[-m:], Qb[:m]
        D = ((ta[:, None, :] - tb[None, :, :]) ** 2).sum(2); i, j = np.unravel_index(D.argmin(), D.shape); i += len(Qa) - m; J = None
        for ii in (i - 1, i):
            for jj in (j - 1, j):
                if 0 <= ii < len(Qa) - 1 and 0 <= jj < len(Qb) - 1 and J is None: J = cross(Qa[ii], Qa[ii + 1], Qb[jj], Qb[jj + 1]); hit = (ii, jj)
        if J is None: J = (Qa[i] + Qb[j]) / 2; hit = (i - 1, j)
        ii, jj = hit
        a[1] = np.concatenate([Qa[:ii + 1], J[None]]); a[2] = np.concatenate([a[2][:ii + 1], a[2][ii + 1:ii + 2]])
        b[1] = np.concatenate([J[None], Qb[jj + 1:]]); b[2] = np.concatenate([b[2][jj:jj + 1], b[2][jj + 1:]])
    out = []; worst = 0.0; dense = np.linspace(0, 1, 1601)
    for it in items:
        if it[0] == 'L':
            if not out: out.append(('M', tuple(it[1])))
            out.append(('L', tuple(it[2]))); continue
        Q, T0, T1 = it[1], it[2][0], it[2][-1]; v = np.linspace(0, 1, len(Q))
        for _ in range(14):                     # fit the two handle lengths, then re-match the samples to the fitted curve
            b1, b2 = 3 * (1 - v) ** 2 * v, 3 * (1 - v) * v ** 2
            R = Q - ((1 - v) ** 3 + b1)[:, None] * Q[0] - (b2 + v ** 3)[:, None] * Q[-1]
            A = np.stack([np.concatenate([b1 * T0[0], b1 * T0[1]]), np.concatenate([-b2 * T1[0], -b2 * T1[1]])], 1)
            (ha, hb_), *_ = np.linalg.lstsq(A, np.concatenate([R[:, 0], R[:, 1]]), rcond=None)
            F = np.array([Q[0], Q[0] + ha * T0, Q[-1] - hb_ * T1, Q[-1]]); Fd = B(F, dense)
            D = ((Q[:, None, :] - Fd[None, :, :]) ** 2).sum(2); v = dense[D.argmin(1)]; v[0], v[-1] = 0, 1
        worst = max(worst, float(np.sqrt(D.min(1)).max()))
        if not out: out.append(('M', tuple(F[0])))
        out.append(('C', tuple(F[1]), tuple(F[2]), tuple(F[3])))
    return out, worst

def _reverse(segs):
    """the same closed outline drawn the other way round (so the ring is a hole under either fill rule)"""
    pts = [segs[0][1]]; ops = []
    for s in segs[1:]: ops.append((s[0], pts[-1], s[1:])); pts.append(s[-1])
    out = [('M', pts[-1])]
    for op, start, rest in reversed(ops):
        out.append(('L', start) if op == 'L' else ('C', rest[1], rest[0], start))
    return out

def _pill(x, top, w, bottom):
    """a round-ended bar as one closed path (cubic arcs), clockwise"""
    r = w / 2; k = 0.5522847498 * r; x1 = x + w; c = x + r
    return (f'M{x:.3f} {top + r:.3f} C{x:.3f} {top + r - k:.3f} {c - k:.3f} {top:.3f} {c:.3f} {top:.3f} C{c + k:.3f} {top:.3f} {x1:.3f} {top + r - k:.3f} {x1:.3f} {top + r:.3f} '
            f'L{x1:.3f} {bottom - r:.3f} C{x1:.3f} {bottom - r + k:.3f} {c + k:.3f} {bottom:.3f} {c:.3f} {bottom:.3f} C{c - k:.3f} {bottom:.3f} {x:.3f} {bottom - r + k:.3f} {x:.3f} {bottom - r:.3f} Z')

LINE = dict(ring=S / 20)                     # line icon: the outline is 1/20 of the icon thick = the stem of the name in the credit
_ring = {}

def icon_line(ox, oy, ink='#fff', ring=None, parts=False):
    """The app icon in one flat ink: its outline as a ring, its five lit faders solid. The outline is the icon's own
    silhouette; the faders keep the icon's positions, width and heights. No tint, no gradient, no filter: one path."""
    I = ICON; t = LINE['ring'] if ring is None else ring; b = oy + I['bottom']
    outer = _squircle(ox, oy, S)
    if t not in _ring: _ring[t] = _inset(_squircle(0, 0, S), t)[0]      # computed once, then moved into place
    inner = [(s[0],) + tuple((q[0] + ox, q[1] + oy) for q in s[1:]) for s in _ring[t]]
    d = [_d(outer), _d(_reverse(inner))]
    for i, lv in enumerate(I['level']):
        d.append(_pill(ox + I['x0'] + i * I['pitch'], b - (I['bottom'] - I['top']) * lv, I['w'], b))
    return d if parts else f'<path fill="{ink}" d="{" ".join(d)}"/>'

def _hex(c):
    return c if isinstance(c, str) else '#%02x%02x%02x' % tuple(int(round(v)) for v in c)

def gray(c):
    """remove the hue, keep the lightness (Rec.709 luma of the sRGB values)"""
    h = _hex(c).lstrip('#'); r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4)); l = round(0.2126 * r + 0.7152 * g + 0.0722 * b)
    return '#%02x%02x%02x' % (l, l, l)

def icon(ox, oy, tone='bw', uid='i', ink='#fff'):
    """tone 'color' / 'bw': the app icon as the app draws it (flat tile, glow, five tracks, five gradient pills);
    'bw' removes the hue (Rec.709 luma) and changes nothing else. tone 'line': the icon in one flat ink (icon_line)."""
    if tone == 'line': return icon_line(ox, oy, ink)
    I = ICON; g = gray if tone == 'bw' else _hex
    sq = squircle(ox, oy, S); w = I['w']; t0, b = oy + I['top'], oy + I['bottom']
    X = [ox + I['x0'] + i * I['pitch'] for i in range(5)]; T = [b - (I['bottom'] - I['top']) * lv for lv in I['level']]
    cap = lambda x, y, fill, extra='': f'<rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{b - y:.3f}" rx="{w / 2:.3f}" fill="{fill}"{extra}/>'
    box = f'x="{ox - S / 2:.1f}" y="{oy - S / 2:.1f}" width="{2 * S:.1f}" height="{2 * S:.1f}"'
    d = '<defs>' + ''.join(f'<linearGradient id="{uid}f{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{g(a)}"/><stop offset="1" stop-color="{g(c)}"/></linearGradient>' for i, (a, c) in enumerate(FADER))
    d += f'<clipPath id="{uid}c"><path d="{sq}"/></clipPath>'
    for k, (_, sd, _, _) in enumerate(GLOW):
        d += f'<filter id="{uid}b{k}" filterUnits="userSpaceOnUse" {box} color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="{sd}"/></filter>'
    # the glow layer is masked by its own alpha (drawn in white), so its alpha is applied twice
    glow = lambda white: ''.join(cap(X[i], T[i], '#fff' if white else g(col), f' opacity="{op}" filter="url(#{uid}b{k})"') for k, (i, sd, col, op) in enumerate(GLOW))
    d += f'<mask id="{uid}m" maskUnits="userSpaceOnUse" {box}>{glow(True)}</mask>'
    o = d + f'</defs><path d="{sq}" fill="{g(TILE)}"/><g clip-path="url(#{uid}c)"><g mask="url(#{uid}m)">{glow(False)}</g>'
    for i in range(5): o += cap(X[i], t0, g(TRACK), f' stroke="{RIM[0]}" stroke-opacity="{RIM[1]}" stroke-width="{RIM[2]}"')
    for i in range(5): o += cap(X[i], T[i], f'url(#{uid}f{i})')
    return o + '</g>'

# ------------------------------------------------------------------ lockups: each returns (svg body, bbox)
def logo(tone='bw', ink='#fff', uid='l'):
    """icon + Kanau Labs — for logo blocks"""
    p = SPEC; n, l, r = name(S + p['gap'] * S, p['logo_base'] * S, p['logo_cap'] * S, ink)
    return icon(0, 0, tone, uid, ink) + n, (0, 0, r, S)

def credit(tone='bw', ink='#fff', uid='c', phrase=None):
    """icon + LIGHTING CONTROL BY over Kanau Labs — the end-roll credit"""
    p = SPEC; phrase = phrase or p['phrase']; x = S + p['gap'] * S
    block = (p['d_cap'] + p['c_gap'] + p['c_cap']) * S; top = (S - block) / 2 + 0.01 * S
    n, l, r = name(x, top + block, p['c_cap'] * S, ink)
    tr = fit_track(phrase, p['d_cap'] * S, p['d_weight'], r - l)            # the line is exactly as wide as the name
    d, dl, dr = set_ink(phrase, x, top + p['d_cap'] * S, p['d_cap'] * S, p['d_weight'], tr, ink)
    return icon(0, 0, tone, uid, ink) + d + n, (0, 0, max(r, dr), S)

def stacked(tone='bw', ink='#fff', uid='s', with_phrase=True, phrase=None):
    """closing card, centred: icon / (LIGHTING CONTROL BY) / Kanau Labs"""
    p = SPEC; phrase = phrase or p['phrase']; cap = p['st_cap'] * S; o = ''; y = S + p['st_gap'] * S
    _, l, r = name(S / 2, 0, cap, ink, 'c')
    if with_phrase:
        dc = p['st_d_cap'] * S; tr = fit_track(phrase, dc, p['d_weight'], r - l)
        d, dl, dr = set_ink(phrase, S / 2, y + dc, dc, p['d_weight'], tr, ink, 'c'); o += d; y += dc + p['st_d_gap'] * S
    n, l, r = name(S / 2, y + cap, cap, ink, 'c')
    return icon(0, 0, tone, uid, ink) + o + n, (min(l, 0), 0, max(r, S), y + cap)

def mark(tone='bw', uid='m', ink='#fff'):
    return icon(0, 0, tone, uid, ink), (0, 0, S, S)

# ------------------------------------------------------------------ output
def svg(body, bb, pad=0.0, bg=None, W=None, H=None, scale=1.0, icon_px=None):
    """tight SVG (pad = margin as a fraction of the height), or a W x H frame with the artwork centred.
    icon_px puts the icon on the pixel grid: that many pixels tall, its corner on a whole pixel."""
    x0, y0, x1, y1 = bb; w, h = x1 - x0, y1 - y0
    if W:
        s = scale * W / w; tx = W / 2 - (x0 + w / 2) * s; ty = H / 2 - (y0 + h / 2) * s
        if icon_px: s = icon_px / S; tx = round(W / 2 - (x0 + w / 2) * s); ty = round(H / 2 - (y0 + h / 2) * s)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">' + (f'<rect width="{W}" height="{H}" fill="{bg}"/>' if bg else '')
                + f'<g transform="translate({tx:.2f} {ty:.2f}) scale({s:.5f})">{body}</g></svg>')
    p = pad * h
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w + 2 * p:.2f}" height="{h + 2 * p:.2f}" viewBox="{x0 - p:.2f} {y0 - p:.2f} {w + 2 * p:.2f} {h + 2 * p:.2f}">'
            + (f'<rect x="{x0 - p:.2f}" y="{y0 - p:.2f}" width="{w + 2 * p:.2f}" height="{h + 2 * p:.2f}" fill="{bg}"/>' if bg else '') + body + '</svg>')

def png_many(jobs):
    """jobs: [(svgfile, out.png, width_px, transparent)] rendered in one Chromium"""
    import json, tempfile
    js = """const {chromium}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch();
    for(const [f,out,W,tr] of JSON.parse(fs.readFileSync(process.argv[2],'utf8'))){const s=fs.readFileSync(f,'utf8');const m=s.match(/viewBox="([^"]+)"/)[1].split(' ').map(Number);
    const H=Math.round(W*m[3]/m[2]);const p=await b.newPage({viewport:{width:W,height:H}});
    await p.setContent('<html><body style="margin:0;background:transparent">'+s.replace(/<svg ([^>]*?)(?:width="[^"]*" height="[^"]*" )?viewBox/,'<svg style="display:block" width="'+W+'" height="'+H+'" $1viewBox')+'</body></html>');
    await p.screenshot({path:out,omitBackground:tr,clip:{x:0,y:0,width:W,height:H}});await p.close();}await b.close();})();"""
    with tempfile.TemporaryDirectory() as t:
        open(t + '/j.json', 'w').write(json.dumps(jobs)); open(t + '/r.js', 'w').write(js)
        subprocess.run(['node', t + '/r.js', t + '/j.json'], check=True, cwd=HERE)

TONES = ('line', 'bw', 'color')               # line = one flat ink; bw = the app icon without its hue; color = the app icon

def build(out):
    """write every deliverable: <out>/line, <out>/bw, <out>/color (SVG + transparent PNG) and <out>/frames (opaque stills on black)"""
    out = os.path.abspath(out); jobs = []; tmp = []; os.makedirs(f'{out}/frames', exist_ok=True)
    for tone in TONES:
        d = f'{out}/{tone}'; os.makedirs(d, exist_ok=True)
        def emit(nm, body, bb, width, pad=0.12, frames=()):
            f = f'{d}/kanau-labs-{nm}.svg'; open(f, 'w').write(svg(body, bb, pad)); jobs.append((f, f[:-4] + '.png', width, True))
            for tag, W, H, px in frames:
                ff = f'{out}/frames/_{nm}-{tag}.svg'; open(ff, 'w').write(svg(body, bb, 0, '#000', W, H, icon_px=px)); tmp.append(ff)
                jobs.append((ff, f'{out}/frames/kanau-labs-{nm.replace("-for-black", "")}-{tag}.png', W, False))
        b, bb = credit(tone); emit(f'credit-{tone}-for-black', b, bb, 4000, frames=(('UHD', 3840, 2160, 440), ('HD', 1920, 1080, 220)))
        b, bb = logo(tone); emit(f'logo-{tone}-for-black', b, bb, 4000)
        b, bb = stacked(tone); emit(f'stacked-{tone}-for-black', b, bb, 2400, frames=(('UHD', 3840, 2160, 560), ('HD', 1920, 1080, 280)))
        b, bb = credit(tone, '#000'); emit(f'credit-{tone}-for-white', b, bb, 4000)
        b, bb = logo(tone, '#000'); emit(f'logo-{tone}-for-white', b, bb, 4000)
        b, bb = stacked(tone, '#000'); emit(f'stacked-{tone}-for-white', b, bb, 2400)
        if tone == 'line':                      # the line icon takes the ink of its ground
            b, bb = mark(tone, ink='#fff'); emit('icon-line-for-black', b, bb, 2048, pad=0)
            b, bb = mark(tone, ink='#000'); emit('icon-line-for-white', b, bb, 2048, pad=0)
        else:
            b, bb = mark(tone); emit(f'icon-{tone}', b, bb, 2048, pad=0)
    png_many(jobs)
    for f in tmp: os.remove(f)
    return len(jobs)

if __name__ == '__main__':
    print(build(sys.argv[1]), 'PNG files (and their SVGs) written to', sys.argv[1])
