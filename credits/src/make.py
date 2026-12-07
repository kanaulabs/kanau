#!/usr/bin/env python3
"""Kanau Labs — end-credit logo system.

    python3 make.py <out_dir>          # writes every SVG / PNG deliverable into <out_dir>

Decisions (client): the name is "Kanau Labs" (no LLC); black and white; the credit reads
"LIGHTING CONTROL BY Kanau Labs"; the mark is the Kanau app icon AS IT IS — never redrawn.
The icon below reproduces the app icon file (img/icon.png) measured to sub-pixel accuracy: flat tile, glow, five
tracks, five gradient pills. The black-and-white version removes the hue and changes nothing else.
All type is Manrope, outlined, so the SVGs need no fonts.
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

def squircle(x, y, w):
    """the iOS continuous-corner icon silhouette"""
    r = w * ICON['r']
    a, b, c, d, e, f, g = 1.52866483, 1.08849296, 0.86840694, 0.63149379, 0.07491139, 0.37282383, 0.16905956
    P = lambda cx, cy, sx, sy, u, v: f'{cx + sx * u * r:.3f} {cy + sy * v * r:.3f}'
    x1, y1 = x + w, y + w
    tr = lambda u, v: P(x1, y, -1, 1, u, v); br = lambda u, v: P(x1, y1, -1, -1, u, v)
    bl = lambda u, v: P(x, y1, 1, -1, u, v); tl = lambda u, v: P(x, y, 1, 1, u, v)
    return (f'M{tl(a, 0)} L{tr(a, 0)} C{tr(b, 0)} {tr(c, 0)} {tr(d, e)} C{tr(f, g)} {tr(g, f)} {tr(e, d)} C{tr(0, c)} {tr(0, b)} {tr(0, a)} '
            f'L{br(0, a)} C{br(0, b)} {br(0, c)} {br(e, d)} C{br(g, f)} {br(f, g)} {br(d, e)} C{br(c, 0)} {br(b, 0)} {br(a, 0)} '
            f'L{bl(a, 0)} C{bl(b, 0)} {bl(c, 0)} {bl(d, e)} C{bl(f, g)} {bl(g, f)} {bl(e, d)} C{bl(0, c)} {bl(0, b)} {bl(0, a)} '
            f'L{tl(0, a)} C{tl(0, b)} {tl(0, c)} {tl(e, d)} C{tl(g, f)} {tl(f, g)} {tl(d, e)} C{tl(c, 0)} {tl(b, 0)} {tl(a, 0)} Z')

def _hex(c):
    return c if isinstance(c, str) else '#%02x%02x%02x' % tuple(int(round(v)) for v in c)

def gray(c):
    """remove the hue, keep the lightness (Rec.709 luma of the sRGB values)"""
    h = _hex(c).lstrip('#'); r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4)); l = round(0.2126 * r + 0.7152 * g + 0.0722 * b)
    return '#%02x%02x%02x' % (l, l, l)

def icon(ox, oy, tone='bw', uid='i'):
    """The app icon as the app draws it: flat tile, glow, five tracks, five gradient pills.
    tone='bw' removes the hue (Rec.709 luma) and changes nothing else."""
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
    return icon(0, 0, tone, uid) + n, (0, 0, r, S)

def credit(tone='bw', ink='#fff', uid='c', phrase=None):
    """icon + LIGHTING CONTROL BY over Kanau Labs — the end-roll credit"""
    p = SPEC; phrase = phrase or p['phrase']; x = S + p['gap'] * S
    block = (p['d_cap'] + p['c_gap'] + p['c_cap']) * S; top = (S - block) / 2 + 0.01 * S
    n, l, r = name(x, top + block, p['c_cap'] * S, ink)
    tr = fit_track(phrase, p['d_cap'] * S, p['d_weight'], r - l)            # the line is exactly as wide as the name
    d, dl, dr = set_ink(phrase, x, top + p['d_cap'] * S, p['d_cap'] * S, p['d_weight'], tr, ink)
    return icon(0, 0, tone, uid) + d + n, (0, 0, max(r, dr), S)

def stacked(tone='bw', ink='#fff', uid='s', with_phrase=True, phrase=None):
    """closing card, centred: icon / (LIGHTING CONTROL BY) / Kanau Labs"""
    p = SPEC; phrase = phrase or p['phrase']; cap = p['st_cap'] * S; o = ''; y = S + p['st_gap'] * S
    _, l, r = name(S / 2, 0, cap, ink, 'c')
    if with_phrase:
        dc = p['st_d_cap'] * S; tr = fit_track(phrase, dc, p['d_weight'], r - l)
        d, dl, dr = set_ink(phrase, S / 2, y + dc, dc, p['d_weight'], tr, ink, 'c'); o += d; y += dc + p['st_d_gap'] * S
    n, l, r = name(S / 2, y + cap, cap, ink, 'c')
    return icon(0, 0, tone, uid) + o + n, (min(l, 0), 0, max(r, S), y + cap)

def mark(tone='bw', uid='m'):
    return icon(0, 0, tone, uid), (0, 0, S, S)

# ------------------------------------------------------------------ output
def svg(body, bb, pad=0.0, bg=None, W=None, H=None, scale=1.0):
    x0, y0, x1, y1 = bb; w, h = x1 - x0, y1 - y0
    if W:
        s = scale * W / w; tx = W / 2 - (x0 + w / 2) * s; ty = H / 2 - (y0 + h / 2) * s
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">' + (f'<rect width="{W}" height="{H}" fill="{bg}"/>' if bg else '')
                + f'<g transform="translate({tx:.2f} {ty:.2f}) scale({s:.5f})">{body}</g></svg>')
    p = pad * h
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0 - p:.2f} {y0 - p:.2f} {w + 2 * p:.2f} {h + 2 * p:.2f}">'
            + (f'<rect x="{x0 - p:.2f}" y="{y0 - p:.2f}" width="{w + 2 * p:.2f}" height="{h + 2 * p:.2f}" fill="{bg}"/>' if bg else '') + body + '</svg>')

def png_many(jobs):
    """jobs: [(svgfile, out.png, width_px, transparent)] rendered in one Chromium"""
    import json, tempfile
    js = """const {chromium}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch();
    for(const [f,out,W,tr] of JSON.parse(fs.readFileSync(process.argv[2],'utf8'))){const s=fs.readFileSync(f,'utf8');const m=s.match(/viewBox="([^"]+)"/)[1].split(' ').map(Number);
    const H=Math.round(W*m[3]/m[2]);const p=await b.newPage({viewport:{width:W,height:H}});
    await p.setContent('<html><body style="margin:0;background:transparent">'+s.replace('<svg ','<svg style="display:block" width="'+W+'" height="'+H+'" ')+'</body></html>');
    await p.screenshot({path:out,omitBackground:tr,clip:{x:0,y:0,width:W,height:H}});await p.close();}await b.close();})();"""
    with tempfile.TemporaryDirectory() as t:
        open(t + '/j.json', 'w').write(json.dumps(jobs)); open(t + '/r.js', 'w').write(js)
        subprocess.run(['node', t + '/r.js', t + '/j.json'], check=True, cwd=HERE)

def build(out):
    """write every deliverable: <out>/bw, <out>/color (SVG + transparent PNG) and <out>/frames (opaque stills on black)"""
    jobs = []; tmp = []
    for tone in ('bw', 'color'):
        d = f'{out}/{tone}'; os.makedirs(d, exist_ok=True); os.makedirs(f'{out}/frames', exist_ok=True)
        def emit(nm, body, bb, width, pad=0.12, frames=()):
            f = f'{d}/kanau-labs-{nm}.svg'; open(f, 'w').write(svg(body, bb, pad)); jobs.append((f, f[:-4] + '.png', width, True))
            for tag, W, H, sc in frames:
                ff = f'{out}/frames/_{nm}-{tag}.svg'; open(ff, 'w').write(svg(body, bb, 0, '#000', W, H, sc)); tmp.append(ff)
                jobs.append((ff, f'{out}/frames/kanau-labs-{nm.replace("-for-black", "")}-{tag}.png', W, False))
        b, bb = credit(tone); emit(f'credit-{tone}-for-black', b, bb, 4000, frames=(('UHD', 3840, 2160, 0.40), ('HD', 1920, 1080, 0.40)))
        b, bb = logo(tone); emit(f'logo-{tone}-for-black', b, bb, 4000)
        b, bb = stacked(tone); emit(f'stacked-{tone}-for-black', b, bb, 2400, frames=(('UHD', 3840, 2160, 0.20), ('HD', 1920, 1080, 0.20)))
        b, bb = credit(tone, '#000'); emit(f'credit-{tone}-for-white', b, bb, 4000)
        b, bb = logo(tone, '#000'); emit(f'logo-{tone}-for-white', b, bb, 4000)
        b, bb = stacked(tone, '#000'); emit(f'stacked-{tone}-for-white', b, bb, 2400)
        b, bb = mark(tone); emit(f'icon-{tone}', b, bb, 2048, pad=0)
    png_many(jobs)
    for f in tmp: os.remove(f)
    return len(jobs)

if __name__ == '__main__':
    print(build(sys.argv[1]), 'PNG files (and their SVGs) written to', sys.argv[1])
