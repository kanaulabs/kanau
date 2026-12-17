import sys, os; sys.dont_write_bytecode = True
exec(open('/tmp/claude-0/s/652924846033/scratchpad/cr/angular.py').read().split("if __name__")[0])
import uharfbuzz as hb
from fontTools.ttLib import TTFont
FD = '/tmp/claude-0/s/652924846033/scratchpad/fonts2/'; TT = FD + 'ttf/'; os.makedirs(TT, exist_ok=True)
def load(fam, w):
    key = f'{fam}-{w}'
    if key not in m._c:
        dst = f'{TT}{key}.ttf'
        if not os.path.exists(dst):
            f = TTFont(f'{FD}{fam}/package/files/{fam}-latin-{w}-normal.woff'); f.flavor = None
            if not getattr(f['OS/2'], 'sCapHeight', 0):
                from fontTools.pens.boundsPen import BoundsPen
                bp = BoundsPen(f.getGlyphSet()); f.getGlyphSet()['H'].draw(bp); f['OS/2'].version = max(f['OS/2'].version, 2); f['OS/2'].sCapHeight = int(bp.bounds[3]); f['OS/2'].sxHeight = 0
                for a in ('ulCodePageRange1', 'ulCodePageRange2', 'usDefaultChar', 'usBreakChar', 'usMaxContext'):
                    if not hasattr(f['OS/2'], a): setattr(f['OS/2'], a, 0)
            f.save(dst)
        m._c[key] = (hb.Font(hb.Face(hb.Blob.from_file_path(dst))), TTFont(dst))
    return key
def lock(fam, wn, wd, tone, ink='#fff', track=0.015, wg=0.38, dcap=18.9, C=54.0):
    kn, kd = load(fam, wn), load(fam, wd); x = S + 0.245 * S; base = m.ICON['bottom']
    a, l, r = m.set_ink('Kanau', x, base, C, kn, track, ink)
    b, _, r2 = m.set_ink('Labs', r + wg * C / 0.72, base, C, kn, track, ink)
    ph = 'LIGHTING CONTROL BY'; db = base - C - 0.135 * S
    tr = m.fit_track(ph, dcap, kd, r2 - l); d, _, _ = m.set_ink(ph, x, db, dcap, kd, tr, ink)
    return m.icon(0, 0, tone, 'f' + fam.replace('-', '') + tone, ink) + d + a + b, (0, 0, r2, S)
def custom(tone, ink='#fff'):
    b, bb = credit_ang(rc=3.2, ink=ink); li = m.icon_line(0, 0, ink)
    return m.icon(0, 0, tone, 'cu' + tone, ink) + b[len(li):], bb
FACES = [('0 いまの字（オリジナル）', None), ('1 Tomorrow', ('tomorrow', 600, 500)), ('2 Chakra Petch', ('chakra-petch', 600, 500)), ('3 Oxanium', ('oxanium', 600, 500)),
         ('4 Quantico', ('quantico', 700, 400)), ('5 Rajdhani', ('rajdhani', 600, 500)), ('6 Space Grotesk', ('space-grotesk', 600, 500)),
         ('7 Sora', ('sora', 600, 500)), ('8 Jost', ('jost', 600, 500)), ('9 Michroma', ('michroma', 400, 400, 'TONE', '#fff', 0.015, 0.38, 13.5, 37.0))]
if __name__ == '__main__':
    jobs = []
    for i, (lab, spec) in enumerate(FACES):
        for tone in ('color', 'bw'):
            b, bb = custom(tone) if spec is None else (lock(*spec, tone) if len(spec) == 3 else lock(*[tone if v == 'TONE' else v for v in spec]))
            f = f'{O}face-{i}-{tone}.svg'; open(f, 'w').write(m.svg(b, (0, 0, 640, S), 0.16, '#000', None)); jobs.append((f, f[:-4] + '.png', 900, False))
    m.png_many(jobs)
    from PIL import Image, ImageDraw, ImageFont
    fnt = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', 26)
    im0 = Image.open(jobs[0][1]); W, H = im0.size; LB = 44
    sh = Image.new('RGB', (W * 2 + 12, (H + LB + 8) * len(FACES)), '#2a2a2a'); dr = ImageDraw.Draw(sh)
    for i, (lab, _) in enumerate(FACES):
        y = i * (H + LB + 8); dr.text((10, y + 6), lab, font=fnt, fill='#fff')
        for j in range(2): sh.paste(Image.open(jobs[i * 2 + j][1]), (j * (W + 12), y + LB))
    h2 = (H + LB + 8) * 5
    sh.crop((0, 0, sh.width, h2)).save(O + 'faces-a.jpg', quality=88); sh.crop((0, h2, sh.width, sh.height)).save(O + 'faces-b.jpg', quality=88)
