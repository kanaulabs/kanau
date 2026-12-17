import sys, os, re; sys.dont_write_bytecode = True
exec(open('/tmp/claude-0/s/652924846033/scratchpad/cr/faces.py').read().rsplit("if __name__", 1)[0])
src = open('/tmp/claude-0/s/652924846033/scratchpad/cr/white.py').read()
exec(src[src.index('I = m.ICON'):src.index('def lockw')])
src2 = open('/tmp/claude-0/s/652924846033/scratchpad/cr/notrack.py').read()
exec(src2[src2.index('def icon2'):src2.index('def lock(')])
def text(ink, track=0.01, wg=0.36, dcap=18.9, C=54.0):
    kn, kd = load('sora', 600), load('sora', 500); x = S + 0.245 * S; base = m.ICON['bottom']
    a, l, r = m.set_ink('Kanau', x, base, C, kn, track, ink)
    b, _, r2 = m.set_ink('Labs', r + wg * C / 0.72, base, C, kn, track, ink)
    ph = 'LIGHTING CONTROL BY'; db = base - C - 0.135 * S
    tr = m.fit_track(ph, dcap, kd, r2 - l); d, _, _ = m.set_ink(ph, x, db, dcap, kd, tr, ink)
    return d + a + b, (0, 0, r2, S)
def make(kind):
    if kind == 'color-for-black': ic, ink = icon2('color', 'sc', False, False), '#fff'
    elif kind == 'bw-for-black': ic, ink = icon2('bw', 'sb', False, False), '#fff'
    elif kind == 'color-for-white': ic, ink = icon2('color', 'sw', False, True), '#000'
    elif kind == 'bw-for-white': ic, ink = pills('k', 'sk'), '#000'
    t, bb = text(ink); return ic + t, bb
if __name__ == '__main__':
    F = O + 'sora/'; os.makedirs(F + 'frames', exist_ok=True); jobs = []; tmp = []; prev = []
    for k in ('color-for-black', 'bw-for-black', 'color-for-white', 'bw-for-white'):
        b, bb = make(k); f = f'{F}kanau-labs-credit-{k}.svg'; open(f, 'w').write(m.svg(b, bb, 0.12)); jobs.append((f, f[:-4] + '.png', 4000, True))
        pv = f'{O}sora-pv-{k}.svg'; open(pv, 'w').write(m.svg(b, bb, 0.16, '#000' if 'black' in k else '#fff')); jobs.append((pv, pv[:-4] + '.png', 900, False)); prev.append(pv[:-4] + '.png'); tmp.append(pv)
        if 'black' in k:
            for tag, W_, H_, px in (('HD', 1920, 1080, 220), ('UHD', 3840, 2160, 440)):
                ff = f'{F}frames/_{k}-{tag}.svg'; open(ff, 'w').write(m.svg(b, bb, 0, '#000', W_, H_, icon_px=px)); tmp.append(ff)
                jobs.append((ff, f'{F}frames/kanau-labs-credit-{k.replace("-for-black", "")}-{tag}.png', W_, False))
    m.png_many(jobs)
    for f in tmp: os.remove(f)
    from PIL import Image
    ims = [Image.open(p) for p in prev]; W, H = ims[0].size; sh = Image.new('RGB', (W * 2 + 12, H * 2 + 12), '#777')
    for i, im in enumerate(ims): sh.paste(im, ((i % 2) * (W + 12), (i // 2) * (H + 12)))
    sh.save(O + 'sora-sheet.jpg', quality=90)
