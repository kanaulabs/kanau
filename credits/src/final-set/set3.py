import sys, os, shutil, subprocess; sys.dont_write_bytecode = True
exec(open('/tmp/claude-0/s/652924846033/scratchpad/cr/nm.py').read().rsplit("if __name__", 1)[0])
import cairosvg
F = O + 'set3/'; shutil.rmtree(F, ignore_errors=True); jobs = []; tmp = []; bodies = {}
V = {'1-with-tagline': lambda ink: text(ink), '2-name-only': lambda ink: name_only(ink)}
for vk, tf in V.items():
    tag = 'credit' if vk[0] == '1' else 'name'
    for k, ic, ink in (('white-for-black', wpills(False), '#fff'), ('color-for-white', icon2('color', 'sw' + vk[0], False, True), '#000')):
        d = f'{F}{vk}/{k}/'; os.makedirs(d, exist_ok=True)
        t, bb = tf(ink); b = ic + t; bodies[(vk, k)] = (b, bb)
        f = f'{d}kanau-labs-{tag}-{k}.svg'; s = m.svg(b, bb, 0.12); open(f, 'w').write(s); jobs.append((f, f[:-4] + '.png', 4000, True))
        cairosvg.svg2pdf(bytestring=s.encode(), write_to=f[:-4] + '.pdf'); cairosvg.svg2eps(bytestring=s.encode(), write_to=f[:-4] + '.eps')
        if k == 'white-for-black':
            os.makedirs(F + 'frames', exist_ok=True)
            for tg, W_, H_, px in (('HD', 1920, 1080, 220), ('UHD', 3840, 2160, 440)):
                ff = f'{F}frames/_{tag}{tg}.svg'; open(ff, 'w').write(m.svg(b, bb, 0, '#000', W_, H_, icon_px=px)); tmp.append(ff)
                jobs.append((ff, f'{F}frames/kanau-labs-{tag}-white-{tg}.png', W_, False))
# small-size test on an HD frame: icon heights in px
SZ = (24, 32, 40, 54, 72, 100)
for vk in V:
    b, bb = bodies[(vk, 'white-for-black')]; g = ''; y = 30
    for px in SZ:
        s = px / S; g += f'<g transform="translate(40 {y}) scale({s:.5f})">{b}</g>'; y += px + 34
    ff = f'{O}small-{vk}.svg'; open(ff, 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="{y}" viewBox="0 0 960 {y}"><rect width="960" height="{y}" fill="#000"/>{g}</svg>')
    jobs.append((ff, ff[:-4] + '.png', 960, False))
m.png_many(jobs)
for f in tmp: os.remove(f)
