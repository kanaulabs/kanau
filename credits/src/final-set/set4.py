import sys, os, shutil; sys.dont_write_bytecode = True
exec(open('/tmp/claude-0/s/652924846033/scratchpad/cr/nm.py').read().rsplit("if __name__", 1)[0])
import cairosvg
F = O + 'set3/'; jobs = []; tmp = []; x = S + 0.245 * S; base = m.ICON['bottom']; C = 54.0; top_tag = base - C - 0.135 * S - 18.9
for vk, tf, top, tag in (('3-text-with-tagline', text, top_tag, 'text-credit'), ('4-text-name-only', name_only, base - C, 'text-name')):
    shutil.rmtree(F + vk, ignore_errors=True)
    for k, ink in (('white-for-black', '#fff'), ('black-for-white', '#000')):
        d = f'{F}{vk}/{k}/'; os.makedirs(d, exist_ok=True)
        t, bb = tf(ink); bb = (x, top, bb[2], base)
        f = f'{d}kanau-labs-{tag}-{k}.svg'; s = m.svg(t, bb, 0.25); open(f, 'w').write(s); jobs.append((f, f[:-4] + '.png', 4000, True))
        cairosvg.svg2pdf(bytestring=s.encode(), write_to=f[:-4] + '.pdf'); cairosvg.svg2eps(bytestring=s.encode(), write_to=f[:-4] + '.eps')
        pv = f'{O}t-{vk}-{k}.svg'; open(pv, 'w').write(m.svg(t, bb, 0.6, '#000' if ink == '#fff' else '#fff')); jobs.append((pv, pv[:-4] + '.png', 800, False)); tmp.append(pv[:-4] + '.png')
        if ink == '#fff':
            ff = f'{F}frames/_{tag}.svg'; open(ff, 'w').write(m.svg(t, bb, 0, '#000', 1920, 1080, icon_px=220)); jobs.append((ff, f'{F}frames/kanau-labs-{tag}-white-HD.png', 1920, False))
m.png_many(jobs)
for f in os.listdir(F + 'frames'):
    if f.startswith('_'): os.remove(F + 'frames/' + f)
from PIL import Image
ims = [Image.open(p) for p in tmp]; W = 800; Hs = [i.size[1] for i in ims]
sh = Image.new('RGB', (W * 2 + 10, Hs[0] + Hs[2] + 10), '#777')
sh.paste(ims[0], (0, 0)); sh.paste(ims[1], (W + 10, 0)); sh.paste(ims[2], (0, Hs[0] + 10)); sh.paste(ims[3], (W + 10, Hs[0] + 10)); sh.save(O + 'text-sheet.jpg', quality=90)
r = open(F + 'README.txt').read().replace("frames/ ", "3-text-with-tagline/  lettering only, no icon: \"LIGHTING CONTROL BY\" + Kanau Labs\n4-text-name-only/     lettering only, no icon: Kanau Labs\n  (3 and 4 come as white-for-black and black-for-white)\nframes/ ")
open(F + 'README.txt', 'w').write(r)
