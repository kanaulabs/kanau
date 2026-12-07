"""Kanau Labs LLC end-credit logos. All text outlined, so the SVGs open anywhere without fonts."""
import os, sys, subprocess
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
HERE = os.path.dirname(os.path.abspath(__file__))
MAN = '/usr/share/fonts/truetype/manrope/Manrope-{}.ttf'
ICON = dict(bar_x=[23, 51, 80, 109, 138], bar_w=19, track_top=22, track_bottom=157, bar_top=[83, 22, 98, 65, 117], r=0.2237)
AMBER = '#f4a424'
_c = {}
def font(w):
    if w not in _c:
        p = MAN.format(w); blob = hb.Blob.from_file_path(p); _c[w] = (hb.Font(hb.Face(blob)), TTFont(p))
    return _c[w]

def text(s, x, base, cap, weight='SemiBold', track=0.0, fill='#fff', anchor='l'):
    """outlined text; cap = cap height in px, track = letter spacing in em. Returns (svg, width)."""
    hf, tt = font(weight); upem = tt['head'].unitsPerEm; capH = tt['OS/2'].sCapHeight; k = cap / capH
    buf = hb.Buffer(); buf.add_str(s); buf.guess_segment_properties(); hb.shape(hf, buf, {'kern': True, 'liga': True})
    gs = tt.getGlyphSet(); order = tt.getGlyphOrder(); pen_x = 0; parts = []
    for i, (inf, pos) in enumerate(zip(buf.glyph_infos, buf.glyph_positions)):
        name = order[inf.codepoint]; sp = SVGPathPen(gs)
        gs[name].draw(TransformPen(sp, (1, 0, 0, -1, pen_x + pos.x_offset, 0))); d = sp.getCommands()
        if d: parts.append((d))
        pen_x += pos.x_advance + (track * upem if i < len(s) - 1 else 0)
    w = pen_x * k; x0 = {'l': x, 'c': x - w / 2, 'r': x - w}[anchor]
    return f'<path transform="translate({x0:.2f} {base:.2f}) scale({k:.5f})" fill="{fill}" d="{" ".join(parts)}"/>', w

def faders(x, y, h, lit='#fff', track='rgba(255,255,255,0.22)', accent=None, tile=False):
    """the five faders of the app icon, height h px, top-left (x,y). Returns (svg, width)."""
    k = h / (ICON['track_bottom'] - ICON['track_top']); w = ICON['bar_w'] * k; out = ''
    X = lambda i: x + (ICON['bar_x'][i] - ICON['bar_x'][0]) * k
    W = (ICON['bar_x'][4] - ICON['bar_x'][0]) * k + w
    if tile:   # solid rounded tile with the tracks knocked out (one ink)
        pad = ICON['bar_x'][0] * k; S = 180 * k; tx, ty = x - pad, y - ICON['track_top'] * k
        m = f'<mask id="m{abs(hash((x,y,h)))%99999}"><rect x="{tx:.2f}" y="{ty:.2f}" width="{S:.2f}" height="{S:.2f}" rx="{S*ICON["r"]:.2f}" fill="#fff"/>'
        for i in range(5):
            t = y + (ICON['bar_top'][i] - ICON['track_top']) * k
            m += f'<rect x="{X(i):.2f}" y="{t:.2f}" width="{w:.2f}" height="{y+h-t:.2f}" rx="{w/2:.2f}" fill="#000"/>'
        m += '</mask>'
        out += m + f'<rect x="{tx:.2f}" y="{ty:.2f}" width="{S:.2f}" height="{S:.2f}" rx="{S*ICON["r"]:.2f}" fill="{lit}" mask="url(#m{abs(hash((x,y,h)))%99999})"/>'
        if accent:
            t = y + (ICON['bar_top'][1] - ICON['track_top']) * k
            e = w * 0.04
            out += f'<rect x="{X(1)-e:.2f}" y="{t-e:.2f}" width="{w+2*e:.2f}" height="{y+h-t+2*e:.2f}" rx="{w/2+e:.2f}" fill="{accent}"/>'
        return out, S
    for i in range(5):
        out += f'<rect x="{X(i):.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{w/2:.2f}" fill="{track}"/>'
        t = y + (ICON['bar_top'][i] - ICON['track_top']) * k
        out += f'<rect x="{X(i):.2f}" y="{t:.2f}" width="{w:.2f}" height="{y+h-t:.2f}" rx="{w/2:.2f}" fill="{accent if (accent and i==1) else lit}"/>'
    return out, W

# ---- designs: each returns svg body drawn around (0,0) plus its bbox (x0,y0,x1,y1) in a 1000-unit space
def A(fill='#fff', accent=None, trk='rgba(255,255,255,0.22)'):
    """horizontal: faders + KANAU LABS / LLC"""
    h = 120; f, fw = faders(0, 0, h, fill, trk, accent); gap = 44
    t1, w1 = text('KANAU LABS', fw + gap, 66, 50, 'SemiBold', 0.16, fill)
    t2, w2 = text('LLC', fw + gap, 122, 28, 'SemiBold', 0.3, fill)
    return f + t1 + t2, (0, 0, fw + gap + max(w1, w2), h)
def B(fill='#fff', accent=None, trk='rgba(255,255,255,0.22)'):
    """stacked: faders over KANAU LABS, LLC below"""
    h = 150; f, fw = faders(0, 0, h, fill, trk, accent)
    t1, w1 = text('KANAU LABS', fw / 2, h + 96, 46, 'SemiBold', 0.24, fill, 'c')
    t2, w2 = text('LLC', fw / 2, h + 154, 27, 'SemiBold', 0.45, fill, 'c')
    W = max(w1, fw); return f + t1 + t2, (fw / 2 - W / 2, 0, fw / 2 + W / 2, h + 154)
def C(fill='#fff', accent=None, trk=None):
    """wordmark only, the brand face in mixed case"""
    t1, w1 = text('Kanau Labs', 0, 80, 80, 'Bold', -0.01, fill)
    dot = f'<circle cx="{w1 + 22:.2f}" cy="{80 - 9:.2f}" r="9" fill="{accent or fill}"/>'
    t2, w2 = text('LLC', 0, 144, 32, 'SemiBold', 0.3, fill)
    return t1 + dot + t2, (0, 0, w1 + 31, 144)
def D(fill='#fff', accent=None, trk=None):
    """the app tile in one ink + Kanau Labs"""
    h = 112; f, S = faders(0, 0, h, fill, accent=accent, tile=True)
    pad = ICON['bar_x'][0] * h / (ICON['track_bottom'] - ICON['track_top']); top = -ICON['track_top'] * h / (ICON['track_bottom'] - ICON['track_top'])
    x = S - pad + 46; mid = top + S / 2
    t1, w1 = text('Kanau Labs', x, mid + 6, 62, 'Bold', -0.01, fill)
    t2, w2 = text('LLC', x, mid + 56, 28, 'SemiBold', 0.3, fill)
    return f + t1 + t2, (-pad, top, x + max(w1, w2), top + S)
DESIGNS = dict(A=A, B=B, C=C, D=D)

FADER = [('#cfcbc3', '#a29e96'), ('#fcc04a', '#dc7f14'), ('#acd8b4', '#84bb92'), ('#f3c3cc', '#d99ba9'), ('#98b8e2', '#82a4d4')]
GLOW = ['#d8d3ca', '#ffb53a', '#9fd3ab', '#f2b8c4', '#9dbdf0']
def appicon(ox, oy, S, rim=True, uid='i'):
    """the full-colour app icon, as the app draws it"""
    k = S / 180; w = ICON['bar_w'] * k; r = S * ICON['r']
    d = '<defs>' + ''.join(f'<linearGradient id="{uid}f{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>' for i, (a, b) in enumerate(FADER))
    d += (f'<linearGradient id="{uid}t" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#17171b"/><stop offset="1" stop-color="#09090b"/></linearGradient>'
          f'<clipPath id="{uid}c"><rect x="{ox:.2f}" y="{oy:.2f}" width="{S:.2f}" height="{S:.2f}" rx="{r:.2f}"/></clipPath>')
    for i in range(5):
        sd = S * (0.027 if i == 1 else 0.018)
        d += f'<filter id="{uid}g{i}" x="-1" y="-1" width="3" height="3"><feGaussianBlur stdDeviation="{sd:.2f}"/></filter>'
    d += '</defs>'
    o = d + f'<rect x="{ox:.2f}" y="{oy:.2f}" width="{S:.2f}" height="{S:.2f}" rx="{r:.2f}" fill="url(#{uid}t)"/><g clip-path="url(#{uid}c)">'
    for i in range(5):
        x = ox + ICON['bar_x'][i] * k; t0 = oy + ICON['track_top'] * k; b = oy + ICON['track_bottom'] * k
        o += f'<rect x="{x:.2f}" y="{t0:.2f}" width="{w:.2f}" height="{b-t0:.2f}" rx="{w/2:.2f}" fill="#1c1c21"/>'
    for i in range(5):
        x = ox + ICON['bar_x'][i] * k; t = oy + ICON['bar_top'][i] * k; b = oy + ICON['track_bottom'] * k
        o += f'<rect x="{x:.2f}" y="{t:.2f}" width="{w:.2f}" height="{b-t:.2f}" rx="{w/2:.2f}" fill="{GLOW[i]}" opacity="{0.75 if i == 1 else 0.42}" filter="url(#{uid}g{i})"/>'
    for i in range(5):
        x = ox + ICON['bar_x'][i] * k; t = oy + ICON['bar_top'][i] * k; b = oy + ICON['track_bottom'] * k
        o += f'<rect x="{x:.2f}" y="{t:.2f}" width="{w:.2f}" height="{b-t:.2f}" rx="{w/2:.2f}" fill="url(#{uid}f{i})"/>'
    o += '</g>'
    if rim:   # a hairline so the dark tile still has an edge on a black frame
        o += f'<rect x="{ox+S*0.004:.2f}" y="{oy+S*0.004:.2f}" width="{S*0.992:.2f}" height="{S*0.992:.2f}" rx="{r:.2f}" fill="none" stroke="#fff" stroke-opacity="0.16" stroke-width="{S*0.008:.2f}"/>'
    return o

def E(fill='#fff', accent=None, trk=None):
    """full-colour app icon + Kanau Labs, side by side"""
    S = 150; ic = appicon(0, 0, S, rim=(fill == '#fff')); x = S + 48; mid = S / 2
    t1, w1 = text('Kanau Labs', x, mid + 8, 64, 'Bold', -0.01, fill)
    t2, w2 = text('LLC', x, mid + 58, 28, 'SemiBold', 0.3, fill)
    return ic + t1 + t2, (0, 0, x + max(w1, w2), S)
def F(fill='#fff', accent=None, trk=None):
    """full-colour app icon over KANAU LABS, centred"""
    S = 170; ic = appicon(0, 0, S, rim=(fill == '#fff'))
    t1, w1 = text('KANAU LABS', S / 2, S + 92, 46, 'SemiBold', 0.24, fill, 'c')
    t2, w2 = text('LLC', S / 2, S + 150, 27, 'SemiBold', 0.45, fill, 'c')
    W = max(w1, S); return ic + t1 + t2, (S / 2 - W / 2, 0, S / 2 + W / 2, S + 150)
DESIGNS.update(E=E, F=F)

def svg(body, bb, pad, bg=None, W=None, H=None, scale=1.0):
    x0, y0, x1, y1 = bb; w, h = x1 - x0, y1 - y0
    if W:   # place centred in a frame of W x H, logo width = scale * W
        s = scale * W / w; tx = W / 2 - (x0 + w / 2) * s; ty = H / 2 - (y0 + h / 2) * s
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
                + (f'<rect width="{W}" height="{H}" fill="{bg}"/>' if bg else '') + f'<g transform="translate({tx:.2f} {ty:.2f}) scale({s:.5f})">{body}</g></svg>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0-pad:.2f} {y0-pad:.2f} {w+2*pad:.2f} {h+2*pad:.2f}">'
            + (f'<rect x="{x0-pad:.2f}" y="{y0-pad:.2f}" width="{w+2*pad:.2f}" height="{h+2*pad:.2f}" fill="{bg}"/>' if bg else '') + body + '</svg>')

def png(svgfile, out, width, transparent=True):
    js = f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();
    const fs=require('fs');const s=fs.readFileSync('{svgfile}','utf8');const m=s.match(/viewBox="([^"]+)"/)[1].split(' ').map(Number);
    const W={width},H=Math.round(W*m[3]/m[2]);await p.setViewportSize({{width:W,height:H}});
    await p.setContent(`<html><body style="margin:0;background:transparent">${{s.replace('<svg ','<svg width="'+W+'" height="'+H+'" ')}}</body></html>`);
    await p.screenshot({{path:'{out}',omitBackground:{str(transparent).lower()},clip:{{x:0,y:0,width:W,height:H}}}});await b.close();}})();"""
    subprocess.run(['node', '-e', js], check=True, cwd=HERE)

NAMES = dict(A='horizontal', B='stacked', C='wordmark', D='tile', E='appicon-horizontal', F='appicon-stacked')
INKS = dict(white=('#fff', None, 'rgba(255,255,255,0.22)'), color=('#fff', AMBER, 'rgba(255,255,255,0.22)'),
            black=('#000', None, 'rgba(0,0,0,0.18)'))
SCALE = dict(A=0.42, B=0.26, C=0.36, D=0.42, E=0.42, F=0.24)

def mock(n, ink, out):
    """a frame from a scrolling end roll, 1920x1080, logo at a typical company-card size"""
    fill, acc, trk = INKS[ink]; b, bb = DESIGNS[n](fill, acc, trk)
    x0, y0, x1, y1 = bb; lw = {'A': 330, 'B': 210, 'C': 270, 'D': 330, 'E': 330, 'F': 200}[n]; s = lw / (x1 - x0)
    cy = 560; tx = 960 - (x0 + (x1 - x0) / 2) * s; ty = cy - (y0 + (y1 - y0) / 2) * s
    jp = "font-family='Noto Sans CJK JP' fill='#e8e8e8'"
    rows = [(150, '撮影', '○○ ○○'), (196, '照明', '○○ ○○'), (242, '録音', '○○ ○○'), (288, '美術', '○○ ○○')]
    t = ''.join(f"<text x='930' y='{y}' {jp} font-size='26' text-anchor='end'>{a}</text><text x='990' y='{y}' {jp} font-size='26'>{b_}</text>" for y, a, b_ in rows)
    t += f"<text x='960' y='{cy - (y1 - y0) * s / 2 - 34:.0f}' {jp} font-size='22' text-anchor='middle' fill='#bdbdbd'>製作</text>"
    t += f"<text x='960' y='960' {jp} font-size='26' text-anchor='middle'>監督　○○ ○○</text>"
    sv = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080"><rect width="1920" height="1080" fill="#000"/>{t}'
          f'<g transform="translate({tx:.2f} {ty:.2f}) scale({s:.5f})">{b}</g></svg>')
    open(out + '.svg', 'w').write(sv); png(out + '.svg', out + '.png', 1920, False); os.remove(out + '.svg')

if __name__ == '__main__':
    R = sys.argv[1]; os.makedirs(R, exist_ok=True); jobs = []
    for n in DESIGNS:
        for ink, (fill, acc, trk) in INKS.items():
            if n in 'EF' and ink == 'color': continue
            b, bb = DESIGNS[n](fill, acc, trk); base = f'{R}/kanau-labs-{n}-{NAMES[n]}-{ink}'
            pad = (bb[3] - bb[1]) * 0.25
            open(base + '.svg', 'w').write(svg(b, bb, pad)); jobs.append((base + '.svg', base + '.png', 4000, True))
            if ink != 'black':
                fr = f'{R}/kanau-labs-{n}-{NAMES[n]}-{ink}-UHD-frame'
                open(fr + '.svg', 'w').write(svg(b, bb, 0, '#000', 3840, 2160, SCALE[n])); jobs.append((fr + '.svg', fr + '.png', 3840, False))
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(8) as ex: list(ex.map(lambda j: png(*j), jobs))
    for j in jobs:
        if 'frame' in j[0]: os.remove(j[0])
