"""Kanau iPhone wallpaper: the app icon, big and tilted, in a studio sweep. python3 make.py"""
import os, sys, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'stickers', 'src', 'kit'))
import kit
HERE = os.path.dirname(os.path.abspath(__file__))
I = kit.ICON_180
GLOW = ['#d8d3ca', '#ffb53a', '#9fd3ab', '#f2b8c4', '#9dbdf0']
W, H = 1320, 2868
THEMES = {
    'dark':  dict(bg=[('0', '#2c2c30'), ('0.5', '#141416'), ('1', '#060607')], halo=0.5, shadow=0.9, rim=0.18),
    'light': dict(bg=[('0', '#e6e5e2'), ('0.55', '#c8c7c4'), ('1', '#a3a29f')], halo=0.0, shadow=0.55, rim=0.25),
}

def svg(theme, S, ang, cx, cy):
    t = THEMES[theme]; k = S / 180; w = I['bar_w'] * k; r = S * I['corner_radius_ratio']; ox, oy = cx - S / 2, cy - S / 2
    rot = f'rotate({ang} {cx} {cy})'; big = f'filterUnits="userSpaceOnUse" x="-500" y="-500" width="{W + 1000}" height="{H + 1000}"'
    d = ''.join(f'<linearGradient id="fd{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'
                for i, (a, b) in enumerate(kit.FADER_COLORS))
    d += '<linearGradient id="bg" x1="0" y1="0" x2="0.6" y2="1">' + ''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in t['bg']) + '</linearGradient>'
    d += ('<linearGradient id="tf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1c1c20"/><stop offset="0.35" stop-color="#0d0d10"/>'
          '<stop offset="1" stop-color="#08080a"/></linearGradient>')
    d += (f'<linearGradient id="rim" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="{t["rim"]}"/>'
          '<stop offset="0.35" stop-color="#fff" stop-opacity="0.04"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
    d += ('<radialGradient id="halo" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#6a6a70" stop-opacity="1"/>'
          '<stop offset="1" stop-color="#6a6a70" stop-opacity="0"/></radialGradient>')
    d += f'<filter id="sh" {big}><feGaussianBlur stdDeviation="{S * 0.06:.1f}"/></filter><filter id="sh2" {big}><feGaussianBlur stdDeviation="{S * 0.015:.1f}"/></filter>'
    for i in range(5):
        d += f'<filter id="gl{i}" {big}><feGaussianBlur stdDeviation="{S * (0.024 if i == 1 else 0.015):.1f}"/></filter>'
    d += f'<filter id="grain" x="0" y="0" width="{W}" height="{H}" filterUnits="userSpaceOnUse"><feTurbulence type="fractalNoise" baseFrequency="0.9 0.75" numOctaves="2" seed="4"/><feColorMatrix values="0 0 0 0 0.5  0 0 0 0 0.5  0 0 0 0 0.5  0 0 0 0.05 0"/></filter>'
    tile = lambda e: f'<rect x="{ox}" y="{oy}" width="{S}" height="{S}" rx="{r}" {e}/>'
    d += f'<clipPath id="tile">{tile(f"transform=\"{rot}\"")}</clipPath>'
    a = f'<rect width="{W}" height="{H}" fill="url(#bg)"/>'
    if t['halo']: a += f'<ellipse cx="{cx - S * 0.25}" cy="{cy - S * 0.35}" rx="{S * 0.75}" ry="{S * 0.6}" fill="url(#halo)" opacity="{t["halo"]}"/>'
    a += f'<g transform="{rot}">'
    a += tile(f'fill="#000" opacity="{t["shadow"] * 0.55:.2f}" filter="url(#sh)" transform="translate({-S * 0.022:.1f} {S * 0.045:.1f})"')
    a += tile(f'fill="#000" opacity="{t["shadow"] * 0.6:.2f}" filter="url(#sh2)" transform="translate({-S * 0.005:.1f} {S * 0.012:.1f})"')
    a += tile('fill="url(#tf)"') + '</g>'
    a += f'<g clip-path="url(#tile)"><g transform="{rot}">'
    for i in range(5):
        x = ox + I['bar_x'][i] * k; t0 = oy + I['track_top'] * k; b = oy + I['track_bottom'] * k
        a += f'<rect x="{x}" y="{t0}" width="{w}" height="{b - t0}" rx="{w / 2}" fill="#1d1d22"/>'
    for i in range(5):
        x = ox + I['bar_x'][i] * k; tp = oy + I['bar_top'][i] * k; b = oy + I['track_bottom'] * k
        a += f'<rect x="{x}" y="{tp}" width="{w}" height="{b - tp}" rx="{w / 2}" fill="{GLOW[i]}" opacity="{0.8 if i == 1 else 0.45}" filter="url(#gl{i})"/>'
    for i in range(5):
        x = ox + I['bar_x'][i] * k; tp = oy + I['bar_top'][i] * k; b = oy + I['track_bottom'] * k
        a += f'<rect x="{x}" y="{tp}" width="{w}" height="{b - tp}" rx="{w / 2}" fill="url(#fd{i})"/>'
    a += tile(f'fill="none" stroke="url(#rim)" stroke-width="{S * 0.009:.1f}"') + '</g></g>'
    a += f'<rect width="{W}" height="{H}" filter="url(#grain)"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><defs>{d}</defs>{a}</svg>'

SHOT = """const {chromium}=require('playwright');(async()=>{const [,,html,out,w,h]=process.argv;const b=await chromium.launch();
const p=await b.newPage({viewport:{width:+w,height:+h}});await p.goto('file://'+html);await p.waitForTimeout(300);
await p.screenshot({path:out});await b.close();})();"""

if __name__ == '__main__':
    open(os.path.join(HERE, 'shot.js'), 'w').write(SHOT)
    for theme in ('dark', 'light'):
        html = os.path.join(HERE, f'{theme}.html')
        open(html, 'w').write(f'<html><body style="margin:0">{svg(theme, S=1500, ang=-16, cx=880, cy=2290)}</body></html>')
        out = os.path.join(HERE, f'kanau-wallpaper-{theme}.png')
        subprocess.run(['node', os.path.join(HERE, 'shot.js'), html, out, str(W), str(H)], check=True); print(out)
