"""Paints the Bambi den art as SVG files (all original, drawn from code).

    python3 make_art.py      # writes art/*.svg next to this file
    # then screenshot each SVG at 1.5-2x and save as art/<name>.webp (the CSS uses the WebPs)

The look borrows the soft, misty spring-forest mood of the old storybook
paintings: tall trunks fading into fog, light shafts, blossom clouds, a fawn.
"""
import math
import random
from pathlib import Path

OUT = Path(__file__).with_name('art')

# ---------------------------------------------------------------- helpers

def f(n):
    return f'{n:.1f}'.rstrip('0').rstrip('.')


def defs_common():
    return '''
  <filter id="b1" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="1.2"/></filter>
  <filter id="b3" x="-30%" y="-10%" width="160%" height="120%"><feGaussianBlur stdDeviation="3"/></filter>
  <filter id="b6" x="-40%" y="-10%" width="180%" height="120%"><feGaussianBlur stdDeviation="6"/></filter>
  <filter id="b12" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="12"/></filter>
  <filter id="b30" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="30"/></filter>
  <filter id="paper" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="7"/>
    <feColorMatrix values="0 0 0 0 .35  0 0 0 0 .3  0 0 0 0 .25  0 0 0 .55 0"/>
  </filter>
  <filter id="bark" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency=".02 .35" numOctaves="2" seed="3"/>
    <feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .9 -.35"/>
    <feComposite in2="SourceGraphic" operator="in"/>
  </filter>
  <linearGradient id="shaft" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fffaf0" stop-opacity=".85"/>
    <stop offset=".7" stop-color="#fff6e4" stop-opacity=".25"/>
    <stop offset="1" stop-color="#fff6e4" stop-opacity="0"/>
  </linearGradient>'''


def trunk(x, top, bottom, w, color, taper=.55, lean=0.0, blur=None, opacity=1, bark=False, rng=None):
    """A tree trunk: slightly tapered, slightly bowed, flared at the root."""
    wt = w * taper
    bx = x + lean
    flare = w * .9
    d = (f'M{f(bx - wt / 2)},{f(top)} '
         f'C{f(bx - wt / 2)},{f(top + (bottom - top) * .4)} {f(x - w / 2)},{f(bottom - (bottom - top) * .3)} {f(x - w / 2)},{f(bottom - 30)} '
         f'Q{f(x - w / 2 - 2)},{f(bottom - 6)} {f(x - w / 2 - flare)},{f(bottom + 4)} '
         f'L{f(x + w / 2 + flare)},{f(bottom + 4)} '
         f'Q{f(x + w / 2 + 2)},{f(bottom - 6)} {f(x + w / 2)},{f(bottom - 30)} '
         f'C{f(x + w / 2)},{f(bottom - (bottom - top) * .3)} {f(bx + wt / 2)},{f(top + (bottom - top) * .4)} {f(bx + wt / 2)},{f(top)} Z')
    attrs = f' filter="url(#{blur})"' if blur else ''
    out = f'<path d="{d}" fill="{color}" opacity="{opacity}"{attrs}/>'
    if bark:
        out += f'<path d="{d}" fill="#fff" opacity=".10" filter="url(#bark)"/>'
        # lit edge
        out += (f'<path d="M{f(bx + wt * .12)},{f(top)} C{f(bx + wt * .12)},{f(top + (bottom - top) * .4)} '
                f'{f(x + w * .18)},{f(bottom - (bottom - top) * .3)} {f(x + w * .2)},{f(bottom - 20)}" '
                f'stroke="#f6ead6" stroke-opacity=".22" stroke-width="{f(w * .12)}" fill="none" filter="url(#b3)"/>')
    return out


def branch(x0, y0, x1, y1, bend, width, color, blur=None):
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2 + bend
    attrs = f' filter="url(#{blur})"' if blur else ''
    return (f'<path d="M{f(x0)},{f(y0)} Q{f(mx)},{f(my)} {f(x1)},{f(y1)}" stroke="{color}" '
            f'stroke-width="{f(width)}" stroke-linecap="round" fill="none"{attrs}/>')


def blossom_branch(rng, x, y, ang, length, width, color, colors, depth=0, out=None, blooms=None):
    """A tapered, wandering branch that forks into twigs with blossom clusters."""
    top = out is None
    if top:
        out, blooms = [], []
    steps = max(4, int(length / 18))
    left, right = [], []
    a = math.radians(ang)
    for i in range(steps + 1):
        t = i / steps
        w = width * (1 - t * .8) / 2
        nx, ny = -math.sin(a), math.cos(a)
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
        if i < steps:
            x += math.cos(a) * length / steps
            y += math.sin(a) * length / steps
            a += math.radians(rng.uniform(-9, 9))
            if depth < 3 and i > 1 and rng.random() < .32:
                d = rng.choice((-1, 1))
                blossom_branch(rng, x, y, math.degrees(a) + d * rng.uniform(25, 55), length * rng.uniform(.3, .55),
                               width * (1 - t * .8) * .6, color, colors, depth + 1, out, blooms)
    pts = left + right[::-1]
    out.append('<path d="M' + ' L'.join(f'{f(px)},{f(py)}' for px, py in pts) + f' Z" fill="{color}"/>')
    # blossoms gather toward the tip
    for _ in range(int(6 + length / 10)):
        k = rng.uniform(.35, 1.0) ** .5
        bx = left[int(k * steps)][0] + rng.uniform(-14, 14)
        by = left[int(k * steps)][1] + rng.uniform(-14, 12)
        r = rng.uniform(3.5, 7.5)
        blooms.append(flower(bx, by, r, rng.choice(colors), '#e9a0a0' if rng.random() < .6 else '#f3e2a6', rng.uniform(0, 72)))
    if top:
        return ('<g>' + ''.join(out) + '</g><g opacity=".96">' + ''.join(blooms) + '</g>')


def blossom_cloud(rng, cx, cy, rx, ry, n, colors, rmin, rmax, blur='b3', opacity=.8):
    parts = []
    for _ in range(n):
        a = rng.random() * math.tau
        r = math.sqrt(rng.random())
        x = cx + math.cos(a) * rx * r
        y = cy + math.sin(a) * ry * r
        parts.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(rng.uniform(rmin, rmax))}" fill="{rng.choice(colors)}"/>')
    return f'<g filter="url(#{blur})" opacity="{opacity}">' + ''.join(parts) + '</g>'


def flower(x, y, r, petal, centre, rot=0):
    """Five-petal flower."""
    ps = []
    for i in range(5):
        a = math.radians(rot + i * 72)
        ps.append(f'<ellipse cx="{f(x + math.cos(a) * r * .55)}" cy="{f(y + math.sin(a) * r * .55)}" rx="{f(r * .5)}" ry="{f(r * .36)}" '
                  f'transform="rotate({f(math.degrees(a))} {f(x + math.cos(a) * r * .55)} {f(y + math.sin(a) * r * .55)})" fill="{petal}"/>')
    ps.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r * .22)}" fill="{centre}"/>')
    return ''.join(ps)


def grass(rng, x0, x1, base, n, hmin, hmax, colors, width=2.2, blur=None, opacity=1):
    blades = []
    for _ in range(n):
        x = rng.uniform(x0, x1)
        h = rng.uniform(hmin, hmax)
        lean = rng.uniform(-.45, .45) * h
        w = width * rng.uniform(.7, 1.3)
        blades.append(f'<path d="M{f(x - w)},{f(base)} Q{f(x + lean * .3)},{f(base - h * .6)} {f(x + lean)},{f(base - h)} '
                      f'Q{f(x + lean * .3 + w)},{f(base - h * .55)} {f(x + w)},{f(base)} Z" fill="{rng.choice(colors)}"/>')
    attrs = f' filter="url(#{blur})"' if blur else ''
    return f'<g opacity="{opacity}"{attrs}>' + ''.join(blades) + '</g>'


def fog(cx, cy, rx, ry, opacity, color='#fbf7ee', blur='b30'):
    return f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}" fill="{color}" opacity="{opacity}" filter="url(#{blur})"/>'


def shafts(sx, sy, angles, length, spread, opacity):
    out = []
    for a, w in angles:
        r = math.radians(a)
        ex, ey = sx + math.cos(r) * length, sy + math.sin(r) * length
        nx, ny = -math.sin(r), math.cos(r)
        out.append(f'<polygon points="{f(sx + nx * 6)},{f(sy + ny * 6)} {f(sx - nx * 6)},{f(sy - ny * 6)} '
                   f'{f(ex - nx * w * spread)},{f(ey - ny * w * spread)} {f(ex + nx * w * spread)},{f(ey + ny * w * spread)}" '
                   f'fill="url(#shaft)"/>')
    return f'<g opacity="{opacity}" filter="url(#b12)" style="mix-blend-mode:screen">' + ''.join(out) + '</g>'


# ---------------------------------------------------------------- the fawn

FAWN_DEFS = '''
  <linearGradient id="fawnBody" gradientUnits="userSpaceOnUse" x1="0" y1="70" x2="0" y2="122">
    <stop offset="0" stop-color="#a8673a"/><stop offset=".55" stop-color="#c88a55"/><stop offset="1" stop-color="#f1d9b4"/>
  </linearGradient>
  <linearGradient id="fawnNeck" gradientUnits="userSpaceOnUse" x1="56" y1="0" x2="90" y2="0">
    <stop offset="0" stop-color="#c88a55"/><stop offset="1" stop-color="#a8673a"/>
  </linearGradient>
  <linearGradient id="fawnLeg" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#c38450"/><stop offset=".8" stop-color="#9c6238"/><stop offset="1" stop-color="#5b3a26"/>
  </linearGradient>
  <linearGradient id="fawnLegFar" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#9a5f36"/><stop offset=".8" stop-color="#7d4c2d"/><stop offset="1" stop-color="#4a2f20"/>
  </linearGradient>
  <radialGradient id="fawnHead" cx=".55" cy=".35" r=".75">
    <stop offset="0" stop-color="#d59a62"/><stop offset=".7" stop-color="#b8763f"/><stop offset="1" stop-color="#9c5f34"/>
  </radialGradient>
  <radialGradient id="fawnEar" cx=".5" cy=".6" r=".6">
    <stop offset="0" stop-color="#f2c9b4"/><stop offset="1" stop-color="#b9774a"/>
  </radialGradient>
  <clipPath id="fawnClip"><path d="M62,100 C60,85 75,78 95,79 C115,80 130,75 143,83 C154,91 152,108 141,114 C128,121 102,121 82,118 C69,116 63,110 62,100 Z"/>
    <path d="M64,102 C58,88 56,72 59,58 L74,55 C75,68 79,80 88,90 Z"/></clipPath>'''


def fawn(x, y, s=1.0, flip=False):
    """A spotted fawn standing in profile, facing left (flip -> right).
    (x, y) is the point between the hooves on the ground. Drawn in a 200-unit box."""
    sx = -s if flip else s
    g = []
    # soft ground shadow
    g.append('<ellipse cx="108" cy="171" rx="62" ry="7" fill="#3d4a36" opacity=".28" filter="url(#b3)"/>')
    # far legs (behind the body)
    g.append('<path d="M82,108 C84,126 84,146 83,166 L78,167 C78,150 77,130 74,112 Z" fill="url(#fawnLegFar)"/>')
    g.append('<path d="M120,104 C134,112 136,126 131,138 C129,148 129,158 130,166 L125,167 C123,156 123,146 123,138 C125,128 120,120 112,114 Z" fill="url(#fawnLegFar)"/>')
    # tail
    g.append('<path d="M146,86 C151,79 157,79 157,85 C157,90 152,92 147,91 Z" fill="#b8763f"/>')
    g.append('<path d="M150,88 C153,86 156,86 156,89 C155,91 152,92 150,91 Z" fill="#fbf1e2"/>')
    # body
    g.append('<path d="M62,100 C60,85 75,78 95,79 C115,80 130,75 143,83 C154,91 152,108 141,114 '
             'C128,121 102,121 82,118 C69,116 63,110 62,100 Z" fill="url(#fawnBody)"/>')
    # neck
    g.append('<path d="M64,102 C58,88 56,72 59,58 L74,55 C75,68 79,80 88,90 Z" fill="url(#fawnBody)"/>')
    # soft painted shading, kept inside the body + neck
    g.append('<g clip-path="url(#fawnClip)">'
             '<ellipse cx="60" cy="80" rx="7" ry="26" fill="#f4e2c6" opacity=".95" filter="url(#b3)"/>'
             '<ellipse cx="66" cy="104" rx="9" ry="9" fill="#f4e2c6" opacity=".8" filter="url(#b3)"/>'
             '<ellipse cx="105" cy="121" rx="44" ry="6" fill="#f8ead2" opacity=".9" filter="url(#b3)"/>'
             '<ellipse cx="108" cy="78" rx="40" ry="5" fill="#8a5230" opacity=".55" filter="url(#b3)"/>'
             '<ellipse cx="84" cy="92" rx="10" ry="14" fill="#8a5230" opacity=".25" filter="url(#b3)"/>'
             '</g>')
    # near legs
    g.append('<path d="M68,108 L77,109 C77,128 76,148 75,165 L69,166 C70,148 70,128 68,108 Z" fill="url(#fawnLeg)"/>')
    g.append('<path d="M126,104 C143,111 145,126 139,139 C137,149 137,158 138,165 L132,166 C130,156 130,146 131,139 '
             'C133,128 127,120 116,115 Z" fill="url(#fawnLeg)"/>')
    # hooves
    for hx in (72, 135, 80.5, 127.5):
        g.append(f'<path d="M{hx - 3.5},165 L{hx + 3.5},165 L{hx + 4},170 L{hx - 4.5},170 Z" fill="#3b2a20"/>')
    # rump highlight + belly light
    g.append('<ellipse cx="132" cy="96" rx="16" ry="11" fill="#d9a06a" opacity=".45" filter="url(#b1)"/>')
    # spots
    spots = [(92, 87, 2.6), (101, 85, 2.3), (110, 84.5, 2.5), (119, 85.5, 2.2), (128, 87, 2.4), (136, 90, 2),
             (97, 94, 2), (106, 92.5, 2.2), (115, 92, 2), (124, 93.5, 2.1), (132, 97, 1.8), (86, 93, 1.8),
             (102, 100, 1.6), (111, 99.5, 1.7), (120, 100.5, 1.6)]
    for (px, py, r) in spots:
        g.append(f'<ellipse cx="{px}" cy="{py}" rx="{r}" ry="{r * .8}" fill="#fbf1e2" opacity=".92"/>')
    # ears (far ear first)
    g.append('<path d="M57,44 C51,33 50,22 54,14 C61,20 64,31 62,43 Z" fill="#9c5f34"/>')
    g.append('<path d="M63,42 C62,29 68,17 80,13 C83,23 78,35 69,44 Z" fill="#b8763f"/>')
    g.append('<path d="M66,39 C66,30 70,22 77,18 C78,25 75,33 69,40 Z" fill="url(#fawnEar)"/>')
    # head (big, round forehead, small muzzle)
    g.append('<path d="M47,42 C52,32 66,33 72,41 C76,47 75,56 70,60 C66,63 59,63 52,63 '
             'C45,63 37,65 33,62 C29,59 31,53 36,51 C40,49 44,47 47,42 Z" fill="url(#fawnHead)"/>')
    # muzzle cream
    g.append('<path d="M34,56 C38,53 46,54 52,58 C49,62 42,64 36,63 C32,62 31,59 34,56 Z" fill="#f4e2c6"/>')
    # nose
    g.append('<ellipse cx="33.2" cy="56.5" rx="2.6" ry="2.1" fill="#2d211b"/>')
    # eye: big, dark, with lashes + catchlight
    g.append('<ellipse cx="53" cy="47.5" rx="4.4" ry="5" fill="#2a1d17"/>')
    g.append('<ellipse cx="54.4" cy="45.8" rx="1.5" ry="1.7" fill="#fff" opacity=".95"/>')
    g.append('<circle cx="51.6" cy="49.6" r=".7" fill="#fff" opacity=".6"/>')
    g.append('<path d="M48.3,44 C50,41.5 54,40.8 57.5,42.6" stroke="#2a1d17" stroke-width="1.1" fill="none" stroke-linecap="round"/>')
    g.append('<path d="M49,43.2 l-2,-2.2 M51,42 l-1.2,-2.6 M53.2,41.5 l-.3,-2.7" stroke="#2a1d17" stroke-width=".8" stroke-linecap="round"/>')
    # cheek blush
    g.append('<ellipse cx="60" cy="55" rx="5" ry="3" fill="#e9a58f" opacity=".35" filter="url(#b1)"/>')
    tx = x - 108 * sx
    ty = y - 170 * s
    return f'<g transform="translate({f(tx)},{f(ty)}) scale({f(sx)},{f(s)})">' + ''.join(g) + '</g>'


def butterfly(x, y, s, wing='#f7d9a8', edge='#c9875a', rot=0):
    return (f'<g transform="translate({f(x)},{f(y)}) rotate({rot}) scale({f(s)})">'
            f'<path d="M0,0 C-8,-14 -22,-12 -18,-2 C-15,4 -6,3 0,0 Z" fill="{wing}" stroke="{edge}" stroke-width=".8"/>'
            f'<path d="M0,0 C8,-14 22,-12 18,-2 C15,4 6,3 0,0 Z" fill="{wing}" stroke="{edge}" stroke-width=".8"/>'
            f'<path d="M0,0 C-6,4 -14,10 -9,13 C-5,15 -2,8 0,0 Z" fill="{wing}" stroke="{edge}" stroke-width=".8"/>'
            f'<path d="M0,0 C6,4 14,10 9,13 C5,15 2,8 0,0 Z" fill="{wing}" stroke="{edge}" stroke-width=".8"/>'
            f'<ellipse cx="0" cy="2" rx="1.1" ry="5" fill="#5b3f2c"/></g>')


def svg(w, h, body, extra_defs=''):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'preserveAspectRatio="xMidYMid slice"><defs>{defs_common()}{extra_defs}</defs>{body}'
            f'<rect width="{w}" height="{h}" filter="url(#paper)" opacity=".16" style="mix-blend-mode:multiply"/></svg>\n')


# ---------------------------------------------------------------- palettes

SPRING = dict(
    sky=[(0, '#f7e9df'), (.35, '#eee8dd'), (.62, '#d7e2da'), (1, '#e6dfc8')],
    far='#c2d0c8', mid=['#9fb3a8', '#93a89d', '#a9bbb0'], near='#34433d', near2='#46564e',
    canopy=['#f3cdca', '#f7dcd6', '#eebdbb', '#fbe9e2', '#e8c4c8'], canopy_dark=['#d9a3a8', '#e3b2b4'],
    ground=('#d3dcbc', '#a7b98f'), grass=['#7f9a72', '#93ad84', '#6b8763', '#a6bd92'],
    flowers=[('#fbf6ee', '#e9c46a'), ('#f6cfd0', '#f2e2a0'), ('#fff8e8', '#e8a87c'), ('#e9dff2', '#f2d27a')],
    sun='#fff4e2', fogc='#fbf7ee', petals=['#f6cfd0', '#fbe3df', '#f1bcc0'])
SUMMER = dict(
    sky=[(0, '#fbedc8'), (.4, '#f1e6c2'), (.7, '#cfdcb4'), (1, '#e3d79f')],
    far='#b9c9a0', mid=['#87a17a', '#7c9670', '#93ab84'], near='#2f3d2e', near2='#3e4e3a',
    canopy=['#9fb987', '#b4c995', '#8aa877', '#c9d6a2'], canopy_dark=['#6f8f62', '#7d9b6c'],
    ground=('#e7dc9e', '#c3bd73'), grass=['#8ea25e', '#a8b36a', '#77904f', '#c4bf72'],
    flowers=[('#fff6dc', '#e9a93a'), ('#f6c46a', '#a0622a'), ('#fbf3e6', '#e9c46a')],
    sun='#fff1c4', fogc='#fff7dc', petals=['#fff3b8', '#ffe28a'])
AUTUMN = dict(
    sky=[(0, '#f6e1c8'), (.4, '#efd5b6'), (.7, '#dcc5a4'), (1, '#d9b88c')],
    far='#d9c0a4', mid=['#a98c74', '#9b7f69', '#b49880'], near='#3b2f29', near2='#4c3c33',
    canopy=['#e7a35e', '#d9824b', '#f0bf74', '#c96b43', '#e9b27a'], canopy_dark=['#b85a38', '#c87444'],
    ground=('#e2c089', '#c39a62'), grass=['#b48a52', '#c99c5c', '#9c7444', '#d7b071'],
    flowers=[('#f5d39a', '#a65a2e'), ('#e9a46a', '#7a3f22')],
    sun='#ffe9c8', fogc='#fbefe0', petals=['#e58c4c', '#f1b05e', '#cf6a3e', '#e9c06a'])
WINTER = dict(
    sky=[(0, '#e6ebf1'), (.45, '#dde4ea'), (.75, '#cdd8df'), (1, '#eef2f4')],
    far='#c6d1d9', mid=['#9aa9b4', '#8e9eaa', '#a7b4be'], near='#37404a', near2='#48525c',
    canopy=['#f4f7fa', '#e8eef3', '#ffffff'], canopy_dark=['#dfe7ee'],
    ground=('#f7f9fb', '#dfe7ed'), grass=['#c9d3da', '#b8c4cc'],
    flowers=[], sun='#ffffff', fogc='#f7fafc', petals=['#ffffff', '#f2f6fa'])


def sky(w, h, pal, sunx, suny, sunr):
    stops = ''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in pal['sky'])
    return (f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">{stops}</linearGradient>'
            f'<radialGradient id="sun" cx="{sunx / w}" cy="{suny / h}" r="{sunr / max(w, h)}" gradientUnits="objectBoundingBox">'
            f'<stop offset="0" stop-color="{pal["sun"]}" stop-opacity="1"/><stop offset=".35" stop-color="{pal["sun"]}" stop-opacity=".6"/>'
            f'<stop offset="1" stop-color="{pal["sun"]}" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="ground" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{pal["ground"][0]}"/>'
            f'<stop offset="1" stop-color="{pal["ground"][1]}"/></linearGradient></defs>'
            f'<rect width="{w}" height="{h}" fill="url(#sky)"/>'
            f'<rect width="{w}" height="{h}" fill="url(#sun)"/>')


def forest(w, h, pal, seed, horizon, sun, density=1.0, near=True, fawns=(), snow=False, extra_front=''):
    rng = random.Random(seed)
    sunx, suny = sun
    b = [sky(w, h, pal, sunx, suny, max(w, h) * .55)]
    # far haze trunks + canopy
    for _ in range(int(46 * density * w / 1600)):
        x = rng.uniform(0, w)
        b.append(trunk(x, -20, horizon + rng.uniform(-10, 30), rng.uniform(6, 15), pal['far'], blur='b6', opacity=rng.uniform(.45, .8)))
    for i in range(int(9 * w / 1600) + 2):
        b.append(blossom_cloud(rng, rng.uniform(0, w), rng.uniform(-20, h * .18), rng.uniform(120, 220), rng.uniform(40, 90),
                               40, pal['canopy'], 14, 34, blur='b12', opacity=.55))
    for _ in range(int(5 * w / 1600) + 2):
        b.append(fog(rng.uniform(0, w), rng.uniform(0, h * .15), rng.uniform(200, 380), rng.uniform(70, 140), .55,
                     rng.choice(pal['canopy']), 'b30'))
    b.append(fog(w * .5, horizon - 20, w * .7, h * .09, .75, pal['fogc']))
    # mid trunks
    for _ in range(int(20 * density * w / 1600)):
        x = rng.uniform(0, w)
        wd = rng.uniform(14, 28)
        b.append(trunk(x, -20, horizon + rng.uniform(25, 60), wd, rng.choice(pal['mid']), blur='b3', opacity=.9))
        if rng.random() < .5:
            y0 = rng.uniform(h * .1, horizon * .55)
            d = rng.choice((-1, 1))
            b.append(branch(x, y0, x + d * rng.uniform(40, 110), y0 - rng.uniform(30, 70), rng.uniform(-12, 4), wd * .25,
                            rng.choice(pal['mid']), blur='b3'))
    # mid canopy clouds
    for _ in range(int(12 * w / 1600) + 2):
        b.append(blossom_cloud(rng, rng.uniform(0, w), rng.uniform(-30, h * .22), rng.uniform(90, 170), rng.uniform(30, 70),
                               55, pal['canopy'] + pal['canopy_dark'], 8, 24, blur='b3', opacity=.75))
    b.append(shafts(sunx, suny - 60, [(100, 1.0), (112, .8), (124, 1.2), (136, .7), (88, .9), (148, .6), (76, .6)], h * 1.25, 70, .8))
    # meadow
    gy = horizon + 40
    b.append(f'<path d="M0,{gy + 10} C{w * .2},{gy - 20} {w * .35},{gy + 18} {w * .55},{gy} S{w * .85},{gy - 14} {w},{gy + 6} L{w},{h} L0,{h} Z" fill="url(#ground)"/>')
    # soft shrubs along the far edge of the meadow
    for _ in range(int(14 * w / 1600) + 3):
        b.append(blossom_cloud(rng, rng.uniform(0, w), gy - 2, rng.uniform(40, 110), rng.uniform(12, 26), 26,
                               pal['grass'] + pal['canopy_dark'], 8, 20, blur='b3', opacity=.55))
    b.append(fog(w * .3, gy + 10, w * .45, 50, .6, pal['fogc']))
    b.append(fog(w * .78, gy + 6, w * .4, 40, .5, pal['fogc']))
    # meadow flowers, scattered with perspective (small far, bigger near)
    if pal['flowers']:
        fl = []
        for _ in range(int(160 * w / 1600)):
            t = rng.random() ** 1.6
            y = gy + 8 + t * (h - gy)
            r = 1.6 + t * 7
            p, c = rng.choice(pal['flowers'])
            fl.append(flower(rng.uniform(0, w), y, r, p, c, rng.uniform(0, 72)))
        b.append('<g opacity=".95">' + ''.join(fl) + '</g>')
    if snow:
        for _ in range(int(40 * w / 1600)):
            b.append(fog(rng.uniform(0, w), rng.uniform(gy + 10, h), rng.uniform(40, 120), rng.uniform(6, 14), .7, '#ffffff', 'b6'))
    b.append(grass(rng, 0, w, h + 4, int(220 * w / 1600), 20 * min(1, h / 700), 60 * min(1, h / 700), pal['grass'], 2.0, opacity=.55, blur='b1'))
    for fx, fy, fs, flip in fawns:
        b.append(fawn(fx, fy, fs, flip))
    # near trunks framing the edges
    if near:
        b.append(trunk(w * .02, -20, h + 10, w * .055, pal['near'], bark=True, lean=6))
        b.append(trunk(w * .115, -20, h - 6, w * .028, pal['near2'], bark=True, lean=-3, blur='b1'))
        b.append(trunk(w * .965, -20, h + 10, w * .07, pal['near'], bark=True, lean=-8))
        b.append(trunk(w * .88, -20, h - 2, w * .022, pal['near2'], bark=True, lean=4, blur='b1'))
        # overhanging branches with crisp blossoms
        bc = pal['canopy'] + pal['canopy_dark']
        sc = min(w, h) / 1000
        b.append(f'<g filter="url(#b1)" opacity=".9">{blossom_branch(rng, w * .05, h * .2, -32, 360 * sc, 15 * sc, pal["near2"], bc)}</g>')
        b.append(blossom_branch(rng, w * .02, h * .15, 4, 470 * sc, 20 * sc, pal['near'], bc))
        b.append(blossom_branch(rng, w * .96, h * .16, 192, 480 * sc, 22 * sc, pal['near'], bc))
        b.append(f'<g filter="url(#b1)" opacity=".9">{blossom_branch(rng, w * .94, h * .28, 212, 330 * sc, 14 * sc, pal["near2"], bc)}</g>')
    # foreground grass + big out-of-focus blooms
    gs = min(1, h / 700)
    b.append(grass(rng, 0, w, h + 6, int(160 * w / 1600), 30 * gs, 110 * gs, pal['grass'], 3.2 * max(gs, .6)))
    if pal['flowers']:
        for _ in range(int(10 * w / 1600) + 3):
            p, c = rng.choice(pal['flowers'])
            x = rng.choice((rng.uniform(0, w * .25), rng.uniform(w * .75, w)))
            b.append(f'<g filter="url(#b3)" opacity=".9">{flower(x, h - rng.uniform(10, 50), rng.uniform(14, 24), p, c, rng.uniform(0, 72))}</g>')
    b.append(extra_front)
    # drifting petals / leaves / snow, frozen mid-air
    pt = []
    for _ in range(int(40 * w / 1600)):
        x, y = rng.uniform(0, w), rng.uniform(0, h * .9)
        r = rng.uniform(2.5, 6)
        pt.append(f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(r)}" ry="{f(r * .55)}" transform="rotate({rng.randint(0, 180)} {f(x)} {f(y)})" fill="{rng.choice(pal["petals"])}"/>')
    b.append('<g opacity=".85">' + ''.join(pt) + '</g>')
    return b


# ---------------------------------------------------------------- scenes

def main():
    OUT.mkdir(exist_ok=True)
    # page backdrop
    (OUT / 'forest.svg').write_text(svg(1600, 1000, ''.join(forest(1600, 1000, SPRING, 11, 640, (1060, 120)))))

    # hero glade with the fawn
    W, H = 1200, 560
    rng = random.Random(5)
    front = (grass(rng, 380, 760, H - 108, 60, 10, 34, SPRING['grass'], 1.8)
             + butterfly(560, 300, 1.25, rot=-12) + butterfly(800, 200, .9, '#fbe3df', '#d79a9a', rot=18))
    (OUT / 'glade.svg').write_text(svg(W, H, ''.join(
        forest(W, H, SPRING, 23, 330, (610, 40), density=.9, fawns=[(560, H - 102, 1.85, False)], extra_front=front)),
        FAWN_DEFS))

    # portrait: the fawn close up in a blossom meadow
    W, H = 520, 640
    (OUT / 'portrait.svg').write_text(svg(W, H, ''.join(
        forest(W, H, SPRING, 41, 380, (330, 60), density=1.4, near=False, fawns=[(300, 560, 2.55, True)],
               extra_front=butterfly(150, 230, 1.6, rot=-20))), FAWN_DEFS))

    # the four seasons
    for name, pal, seed, kw in (
            ('spring', SPRING, 3, dict(fawns=[(150, 228, .72, False)])),
            ('summer', SUMMER, 4, dict(fawns=[(250, 232, .66, True)])),
            ('autumn', AUTUMN, 5, dict()),
            ('winter', WINTER, 6, dict(snow=True, fawns=[(210, 236, .6, False)]))):
        (OUT / f'{name}.svg').write_text(svg(420, 280, ''.join(forest(420, 280, pal, seed, 150, (250, 20), density=1.6, **kw)), FAWN_DEFS))
    for p in sorted(OUT.glob('*.svg')):
        print(p.name, p.stat().st_size)


if __name__ == '__main__':
    main()
