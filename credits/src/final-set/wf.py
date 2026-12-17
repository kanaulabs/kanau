import sys, os, re; sys.dont_write_bytecode = True
exec(open('/tmp/claude-0/s/652924846033/scratchpad/cr/sora.py').read().rsplit("if __name__", 1)[0])
def wpills(glow):
    b = I['bottom']; X = [I['x0'] + i * I['pitch'] for i in range(5)]; T = [b - (I['bottom'] - I['top']) * lv for lv in I['level']]; w = I['w']
    r = lambda i, ex='': f'<rect x="{X[i]:.3f}" y="{T[i]:.3f}" width="{w:.3f}" height="{b - T[i]:.3f}" rx="{w / 2:.3f}" fill="#fff"{ex}/>'
    o = '<defs><filter id="wg" filterUnits="userSpaceOnUse" x="-90" y="-90" width="360" height="360"><feGaussianBlur stdDeviation="7"/></filter></defs>'
    if glow: o += '<g opacity="0.45" filter="url(#wg)">' + ''.join(r(i) for i in range(5)) + '</g>'
    return o + ''.join(r(i) for i in range(5))
if __name__ == '__main__':
    rows = [('いま（グレー階調）', lambda: icon2('bw', 'q0', False, False)), ('白のフェーダー（平ら）', lambda: wpills(False)), ('白のフェーダー（淡い光つき）', lambda: wpills(True))]
    jobs = []
    for i, (lab, fn) in enumerate(rows):
        t, bb = text('#fff'); f = f'{O}wf-{i}.svg'; open(f, 'w').write(m.svg(fn() + t, bb, 0.16, '#000')); jobs.append((f, f[:-4] + '.png', 900, False))
        ff = f'{O}wf-{i}-HD.svg'; open(ff, 'w').write(m.svg(fn() + t, bb, 0, '#000', 1920, 1080, icon_px=220)); jobs.append((ff, ff[:-4] + '.png', 1920, False))
    m.png_many(jobs)
    from PIL import Image, ImageDraw, ImageFont
    fnt = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', 26)
    W, H = Image.open(jobs[0][1]).size; LB = 44; sh = Image.new('RGB', (W * 2 + 12, (H + LB + 8) * 3), '#2a2a2a'); dr = ImageDraw.Draw(sh)
    for i, (lab, _) in enumerate(rows):
        y = i * (H + LB + 8); dr.text((10, y + 6), lab + '　／　右は HD 画面での実寸の切り抜き', font=fnt, fill='#fff'); sh.paste(Image.open(jobs[i * 2][1]), (0, y + LB))
        hd = Image.open(jobs[i * 2 + 1][1]); cx, cy = 960, 540; sh.paste(hd.crop((cx - W // 2, cy - H // 2, cx - W // 2 + W, cy - H // 2 + H)), (W + 12, y + LB))
    sh.save(O + 'wf.jpg', quality=90)
