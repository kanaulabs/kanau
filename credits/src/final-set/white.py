import sys, os, re; sys.dont_write_bytecode = True
exec(open('/tmp/claude-0/s/652924846033/scratchpad/cr/notrack.py').read().rsplit("if __name__", 1)[0])
I = m.ICON
def pills(mode, uid):
    b = I['bottom']; X = [I['x0'] + i * I['pitch'] for i in range(5)]; T = [b - (I['bottom'] - I['top']) * lv for lv in I['level']]; w = I['w']; o = '<defs>'
    for i, (a, c) in enumerate(m.FADER):
        if mode == 'color': top = tuple((p + q) / 2 for p, q in zip(a, c)); bot = tuple(q * 0.86 for q in c)
        elif mode == 'gray': g1 = int(m.gray(tuple((p + q) / 2 for p, q in zip(a, c)))[1:3], 16) * 0.62; g2 = int(m.gray(c)[1:3], 16) * 0.5; top = (g1,) * 3; bot = (g2,) * 3
        else: top = bot = (0, 0, 0)
        o += f'<linearGradient id="{uid}{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{m._hex(top)}"/><stop offset="1" stop-color="{m._hex(bot)}"/></linearGradient>'
    o += '</defs>'
    for i in range(5): o += f'<rect x="{X[i]:.3f}" y="{T[i]:.3f}" width="{w:.3f}" height="{b - T[i]:.3f}" rx="{w / 2:.3f}" fill="url(#{uid}{i})"/>'
    return o
def lockw(kind, tone):
    b, bb = credit_ang(rc=3.2, ink='#000'); li = m.icon_line(0, 0, '#000'); txt = b[len(li):]
    if kind == 'tile': ic = icon2(tone, f'w{tone}', False, True)
    else: ic = pills({'color': 'color', 'bw': 'gray', 'k': 'k'}[tone], f'p{kind}{tone}')
    return ic + txt, bb
rows = [('W1  黒い台あり（アプリアイコンの形）', 'tile', ('color', 'bw')), ('W2  台なし・棒だけ（色を少し濃く）', 'bare', ('color', 'bw')), ('W3  台なし・黒 1 色（1 色刷り用）', 'bare', ('k',))]
jobs = []
for i, (lab, kind, tones) in enumerate(rows):
    for tone in tones:
        b, bb = lockw(kind, tone); f = f'{O}wh-{i}-{tone}.svg'; open(f, 'w').write(m.svg(b, bb, 0.16, '#fff', None)); jobs.append((i, f, f[:-4] + '.png'))
m.png_many([(f, p, 900, False) for _, f, p in jobs])
from PIL import Image, ImageDraw, ImageFont
fnt = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', 26)
W, H = Image.open(jobs[0][2]).size; LB = 44
sh = Image.new('RGB', (W * 2 + 12, (H + LB + 8) * len(rows)), '#8a8a8a'); dr = ImageDraw.Draw(sh); cnt = {}
for i, f, p in jobs:
    j = cnt.get(i, 0); cnt[i] = j + 1; y = i * (H + LB + 8); dr.text((10, y + 6), rows[i][0], font=fnt, fill='#fff'); sh.paste(Image.open(p), (j * (W + 12), y + LB))
sh.save(O + 'white.jpg', quality=90)
