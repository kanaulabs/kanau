"""Kanau sticker in the App Store share-card style: big tilted icon running off the bottom-right,
soft studio gradient, bold name top-left, QR card where a store badge would sit.
python3 make.py <light|dark>"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
import kit, cuteqr
from kit import P, L, CAN
from PIL import ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
I = kit.ICON_180
GLOW = ['#d8d3ca', '#ffb53a', '#9fd3ab', '#f2b8c4', '#9dbdf0']
MOD = 0.35
THEMES = {
    'light': dict(bg=[('0', '#e4e3e0'), ('0.55', '#c9c8c5'), ('1', '#a7a6a3')], text='#050505', sub='#050505',
                  shadow=0.55, rim=0.22),
    'cream': dict(bg=[('0', '#f3eee4'), ('0.55', '#e4dccc'), ('1', '#cdc2ad')], text='#050505', sub='#050505',
                  shadow=0.5, rim=0.22),
    'dark':  dict(bg=[('0', '#3a3a3d'), ('0.45', '#1c1c1f'), ('1', '#0a0a0b')], text='#f7f6f3', sub='#f7f6f3',
                  shadow=0.85, rim=0.16),
    'sand':  dict(bg=[('0', '#ece0ca'), ('0.55', '#d8c5a4'), ('1', '#bba383')], text='#050505', sub='#050505',
                  shadow=0.5, rim=0.22),
    'amber': dict(bg=[('0', '#fbe6c6'), ('0.55', '#f3cd96'), ('1', '#e0ac6a')], text='#050505', sub='#050505',
                  shadow=0.5, rim=0.22),
    'sage':  dict(bg=[('0', '#e6eadf'), ('0.55', '#d0d8c6'), ('1', '#adb9a2')], text='#050505', sub='#050505',
                  shadow=0.5, rim=0.22),
    'mist':  dict(bg=[('0', '#e7ecf1'), ('0.55', '#cfd8e1'), ('1', '#abb8c6')], text='#050505', sub='#050505',
                  shadow=0.5, rim=0.22),
    'blush': dict(bg=[('0', '#f5e5e1'), ('0.55', '#e8cdc7'), ('1', '#d1aca5')], text='#050505', sub='#050505',
                  shadow=0.5, rim=0.22),
}

def text(x, top, cap, s, font, weight, fill, family):
    f = ImageFont.truetype(font, 1000); x0, y0, x1, y1 = f.getbbox(s, anchor='ls'); size = cap / (-y0 / 1000)
    return (f'<text x="{P(x - x0 / 1000 * size):.3f}" y="{P(top + cap):.3f}" font-family="{family}" font-weight="{weight}" '
            f'font-size="{L(size):.3f}" fill="{fill}">{s}</text>'), (x1 - x0) / 1000 * size

VARIANTS = {
    'v1': dict(),
    'v2': dict(sub='Light, as you imagined it.'),
    'v3': dict(sub='思い描いた光を。', subfont='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', subfam='Noto Sans CJK JP', subcap=2.3),
    'v4': dict(qpos='bl', cx=51.5, cy=50.5),
    'v5': dict(S=60.0, ang=-28, cx=40.0, cy=57.0, sub='Light, as you imagined it.'),
}

def build(theme, o=None):
    o = o or {}
    t = THEMES[theme]
    S = o.get('S', 54.0); ang = o.get('ang', -16); cx, cy = o.get('cx', 46.0), o.get('cy', 53.0)               # tile size, tilt, centre (mm)
    ox, oy = cx - S / 2, cy - S / 2; k = S / 180; w = I['bar_w'] * k; r = S * I['corner_radius_ratio']
    rot = f'rotate({ang} {P(cx):.3f} {P(cy):.3f})'
    defs = kit.fader_defs('fd')
    defs += '<linearGradient id="bg" x1="0" y1="0" x2="0.85" y2="1">' + ''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in t['bg']) + '</linearGradient>'
    defs += ('<linearGradient id="tilefill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1b1b1f"/>'
             '<stop offset="0.35" stop-color="#0d0d10"/><stop offset="1" stop-color="#08080a"/></linearGradient>')
    defs += (f'<linearGradient id="rim" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity="{t["rim"]}"/>'
             '<stop offset="0.35" stop-color="#ffffff" stop-opacity="0.04"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></linearGradient>')
    big = f'filterUnits="userSpaceOnUse" x="-80" y="-80" width="{CAN + 160:g}" height="{CAN + 160:g}"'
    defs += f'<filter id="shadow" {big}><feGaussianBlur stdDeviation="{L(3.2):.2f}"/></filter>'
    defs += f'<filter id="shadow2" {big}><feGaussianBlur stdDeviation="{L(0.8):.2f}"/></filter>'
    for i in range(5):
        sd = 1.3 if i == 1 else 0.8
        defs += f'<filter id="gl{i}" {big}><feGaussianBlur stdDeviation="{L(sd):.3f}"/></filter>'
    defs += f'<filter id="cardsh" {big}><feGaussianBlur stdDeviation="{L(0.9):.2f}"/></filter>'
    defs += (f'<clipPath id="tile"><rect x="{P(ox):.3f}" y="{P(oy):.3f}" width="{L(S):.3f}" height="{L(S):.3f}" rx="{L(r):.3f}" transform="{rot}"/></clipPath>')

    art = f'<rect width="{CAN:g}" height="{CAN:g}" fill="url(#bg)"/>'
    if theme == 'dark':   # a soft studio light behind the tile, like the store card
        defs += ('<radialGradient id="halo" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#5a5a5e" stop-opacity="0.55"/>'
                 '<stop offset="1" stop-color="#5a5a5e" stop-opacity="0"/></radialGradient>')
        art += f'<circle cx="{P(cx - 12):.3f}" cy="{P(cy - 16):.3f}" r="{L(30):.3f}" fill="url(#halo)"/>'
    # a soft pool of light behind the upper-left of the tile, as in a studio sweep
    tile = lambda extra: f'<rect x="{P(ox):.3f}" y="{P(oy):.3f}" width="{L(S):.3f}" height="{L(S):.3f}" rx="{L(r):.3f}" {extra}/>'
    art += f'<g transform="{rot}">'
    art += tile(f'fill="#000" opacity="{t["shadow"] * 0.55:.2f}" filter="url(#shadow)" transform="translate({L(-1.2):.2f} {L(2.4):.2f})"')
    art += tile(f'fill="#000" opacity="{t["shadow"] * 0.6:.2f}" filter="url(#shadow2)" transform="translate({L(-0.3):.2f} {L(0.7):.2f})"')
    art += tile('fill="url(#tilefill)"')
    art += '</g>'
    art += f'<g clip-path="url(#tile)"><g transform="{rot}">'
    for i in range(5):
        x = ox + I['bar_x'][i] * k; t0 = oy + I['track_top'] * k; b = oy + I['track_bottom'] * k
        art += f'<rect x="{P(x):.3f}" y="{P(t0):.3f}" width="{L(w):.3f}" height="{L(b - t0):.3f}" rx="{L(w / 2):.3f}" fill="#1d1d22"/>'
    for i in range(5):
        x = ox + I['bar_x'][i] * k; tp = oy + I['bar_top'][i] * k; b = oy + I['track_bottom'] * k
        op = 0.8 if i == 1 else 0.45
        art += (f'<rect x="{P(x):.3f}" y="{P(tp):.3f}" width="{L(w):.3f}" height="{L(b - tp):.3f}" rx="{L(w / 2):.3f}" '
                f'fill="{GLOW[i]}" opacity="{op}" filter="url(#gl{i})"/>')
    for i in range(5):
        x = ox + I['bar_x'][i] * k; tp = oy + I['bar_top'][i] * k; b = oy + I['track_bottom'] * k
        art += f'<rect x="{P(x):.3f}" y="{P(tp):.3f}" width="{L(w):.3f}" height="{L(b - tp):.3f}" rx="{L(w / 2):.3f}" fill="url(#fd{i})"/>'
    # bevel: light catching the top-left edge of the tile
    art += tile(f'fill="none" stroke="url(#rim)" stroke-width="{L(0.5):.3f}"')
    art += '</g></g>'

    # type, top-left
    X = 5.6
    t1, wid = text(X, 6.2, 6.0, 'Kanau', '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf', 700, t['text'], 'Inter Display')
    sub = o.get('sub', 'DMX Lighting Console')
    t2, _ = text(X, 14.6, o.get('subcap', 1.95), sub, o.get('subfont', '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'), 600, t['sub'], o.get('subfam', 'Inter Display'))
    if sub.endswith('.'):     # the brand's amber full stop, as on the website
        t2 = t2.replace(sub + '</text>', sub[:-1] + '<tspan fill="#f4a424">.</tspan></text>')
    # QR card where a store badge would sit
    C = 13.6; qx, qy = (X, 60 - 5.6 - 13.6) if o.get('qpos') == 'bl' else (X, 19.6); rc = 2.6
    art += (f'<rect x="{P(qx):.3f}" y="{P(qy):.3f}" width="{L(C):.3f}" height="{L(C):.3f}" rx="{L(rc):.3f}" fill="#000" '
            f'opacity="0.18" filter="url(#cardsh)" transform="translate(0 {L(0.5):.2f})"/>')
    art += f'<rect x="{P(qx):.3f}" y="{P(qy):.3f}" width="{L(C):.3f}" height="{L(C):.3f}" rx="{L(rc):.3f}" fill="#fbfaf7"/>'
    q, _, n = cuteqr.draw(qx + C / 2, qy + C / 2, MOD, ec='m', modules='liquid', eyes='soft')
    fg = t1 + t2 + q
    return art, fg, defs

if __name__ == '__main__':
    v = sys.argv[1]; theme, _, var = v.partition('-'); out = os.path.join(HERE, v); os.makedirs(out, exist_ok=True)
    a, f, d = build(theme, VARIANTS.get(var, {}))
    # text colours: dark text must be K, light text stays as is
    kit.save(out, a, f, d); print(v, kit.preview(out)['must_pass_all'])
