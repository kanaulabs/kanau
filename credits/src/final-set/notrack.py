import sys, os, re; sys.dont_write_bytecode = True
exec(open('/tmp/claude-0/s/652924846033/scratchpad/cr/angular.py').read().split("if __name__")[0])
def icon2(tone, uid, tracks=False, tile=True):
    o = m.icon(0, 0, tone, uid, '#fff')
    if not tracks: o = re.sub(r'<rect [^>]*stroke-opacity="[^"]*"[^>]*/>', '', o)      # the five unlit tracks carry the rim stroke
    if not tile: o = re.sub(r'</defs><path d="[^"]*" fill="[^"]*"/>', '</defs>', o, count=1)
    return o
def lock(tone, tracks, tile):
    b, bb = credit_ang(rc=3.2); li = m.icon_line(0, 0, '#fff')
    return icon2(tone, f'n{tone}{int(tracks)}{int(tile)}', tracks, tile) + b[len(li):], bb
if __name__ == '__main__':
    rows = [('いま（トラックあり）', True, True), ('A  トラックなし・黒い台はそのまま', False, True), ('B  トラックなし・台もなし', False, False)]
    jobs = []
    for i, (lab, tr, tl) in enumerate(rows):
        for tone in ('color', 'bw'):
            b, bb = lock(tone, tr, tl); f = f'{O}nt-{i}-{tone}.svg'; open(f, 'w').write(m.svg(b, bb, 0.16, '#000', None)); jobs.append((f, f[:-4] + '.png', 900, False))
    m.png_many(jobs)
    from PIL import Image, ImageDraw, ImageFont
    fnt = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', 26)
    W, H = Image.open(jobs[0][1]).size; LB = 44
    sh = Image.new('RGB', (W * 2 + 12, (H + LB + 8) * len(rows)), '#2a2a2a'); dr = ImageDraw.Draw(sh)
    for i, (lab, _, _) in enumerate(rows):
        y = i * (H + LB + 8); dr.text((10, y + 6), lab, font=fnt, fill='#fff')
        for j in range(2): sh.paste(Image.open(jobs[i * 2 + j][1]), (j * (W + 12), y + LB))
    sh.save(O + 'notrack.jpg', quality=90)
