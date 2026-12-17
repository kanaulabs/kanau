import sys, os; sys.dont_write_bytecode = True
exec(open('/tmp/claude-0/s/652924846033/scratchpad/cr/wf.py').read().rsplit("if __name__", 1)[0])
def name_only(ink, C=54.0, mode='base', track=0.01, wg=0.36):
    kn = load('sora', 600); x = S + 0.245 * S
    base = m.ICON['bottom'] if mode == 'base' else (m.ICON['top'] + m.ICON['bottom']) / 2 + C / 2
    a, l, r = m.set_ink('Kanau', x, base, C, kn, track, ink)
    b, _, r2 = m.set_ink('Labs', r + wg * C / 0.72, base, C, kn, track, ink)
    return a + b, (0, 0, r2, S)
if __name__ == '__main__':
    jobs = []
    for i, (C, mode) in enumerate(((54, 'base'), (54, 'mid'), (66, 'mid'), (66, 'base'))):
        t, bb = name_only('#fff', C, mode); f = f'{O}nm-{i}.svg'; open(f, 'w').write(m.svg(wpills(False) + t, bb, 0.16, '#000')); jobs.append((f, f[:-4] + '.png', 900, False))
    t, bb = text('#fff'); f = f'{O}nm-4.svg'; open(f, 'w').write(m.svg(wpills(False) + t, bb, 0.16, '#000')); jobs.append((f, f[:-4] + '.png', 900, False))
    m.png_many(jobs)
    from PIL import Image
    ims = [Image.open(j[1]) for j in jobs]; H = sum(i.size[1] for i in ims) + 40; sh = Image.new('RGB', (900, H), '#555'); y = 0
    for im in ims: sh.paste(im, (0, y)); y += im.size[1] + 10
    sh.save(O + 'nm.jpg', quality=88)
