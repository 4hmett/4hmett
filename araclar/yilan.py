"""Profildeki yılan animasyonunu üretir: python araclar/yilan.py"""
import math
import re
import urllib.request

IKON = "https://raw.githubusercontent.com/tandpfun/skill-icons/7f7e691e71aec64e8354bf697835e009d1ad80f8/icons/"
SURE = 26  # bir turun saniyesi
FONT = "ui-monospace,'Cascadia Code',Consolas,Menlo,monospace"
# (ad, ikon dosyası, renk, sütun, satır)
YEMLER = [
    ("Python", "Python-Dark", "#ffd43b", 7, 3),
    ("C#", "CS", "#c06be0", 11, 0),
    ("Java", "Java-Dark", "#f89820", 15, 2),
    ("TypeScript", "TypeScript", "#3b9fe8", 21, 1),
    ("Next.js", "NextJS-Dark", "#ffffff", 28, 3),
    ("Node.js", "NodeJS-Dark", "#8cc84b", 22, 5),
    ("PostgreSQL", "PostgreSQL-Dark", "#6ea3d8", 14, 4),
    ("Unity", "Unity-Dark", "#cbd5e1", 9, 6),
    ("kahve molası", None, "#f0b27a", 5, 5),
]
KOSELER = [(1, 1), (5, 1), (5, 3), (9, 3), (9, 0), (13, 0), (13, 2), (17, 2), (17, 0), (21, 0),
           (21, 3), (25, 3), (25, 1), (28, 1), (28, 6), (24, 6), (24, 5), (20, 5), (20, 7), (16, 7),
           (16, 4), (12, 4), (12, 6), (8, 6), (8, 5), (4, 5), (4, 7), (1, 7)]


def piksel(x, y):
    return x * 30 + 15, y * 30 + 72


def kaydir(a, b, d):
    k = d / math.dist(a, b)
    return a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k


# Yılanın izlediği, köşeleri yuvarlatılmış kapalı yol
P = [piksel(*k) for k in KOSELER]
nokta = [(P[0][0], P[0][1] + 90)]
yol = "M%g %g" % nokta[0]
for i, p in enumerate(P):
    u, v = kaydir(p, P[i - 1], 11), kaydir(p, P[(i + 1) % len(P)], 11)
    yol += "L%g %gQ%g %g %g %g" % (*u, *p, *v)
    for k in range(21):
        t = k / 20
        nokta.append(tuple((1 - t) ** 2 * u[j] + 2 * t * (1 - t) * p[j] + t * t * v[j] for j in (0, 1)))
yol += "Z"
nokta.append(nokta[0])
uzunluk = [0]
for a, b in zip(nokta, nokta[1:]):
    uzunluk.append(uzunluk[-1] + math.dist(a, b))
L = uzunluk[-1]


def yoldaki_yer(q):
    aday = []
    for a, b, s in zip(nokta, nokta[1:], uzunluk):
        for d in range(int(math.dist(a, b)) + 1):
            aday.append((math.dist(q, kaydir(a, b, d)) if d else math.dist(q, a), s + d))
    return min(aday)[1]


def anim(ad, zaman, deger, ek=""):
    return (f'<animate attributeName="{ad}" dur="{SURE}s" repeatCount="indefinite" {ek}'
            f'keyTimes="{";".join("%.4g" % z for z in zaman)}" values="{";".join(map(str, deger))}"/>')


def ikon(dosya, no):
    if not dosya:
        return ('<g fill="none" stroke="#f0b27a" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">'
                '<path d="M8-1h3a5 5 0 0 1 0 10h-4M-6-8q-3-3 0-6M1-8q-3-3 0-6"/><path d="M-13-4h21v11a6 6 0 0 1-6 6h-9a6 6 0 0 1-6-6z" fill="#6b3f1d"/></g>')
    ham = urllib.request.urlopen(IKON + dosya + ".svg").read().decode()
    ic = re.search(r"<svg[^>]*>(.*)</svg>", ham, re.S)[1]
    ic = re.sub(r'\bid="', f'id="i{no}', ic).replace("url(#", f"url(#i{no}").replace('href="#', f'href="#i{no}')
    return f'<svg x="-19" y="-19" width="38" height="38" viewBox="0 0 256 256" fill="none">{ic}</svg>'


KESIK = 'calcMode="discrete" '
yemler = seritler = yazilar = skor = ""
zaman, boy, simdi, anlar = [0], [84], 84, []
for i, (ad, dosya, renk, x, y) in enumerate(YEMLER):
    X, Y = piksel(x, y)
    t = (yoldaki_yer((X, Y)) - 16) / L
    anlar.append(t)
    zaman += [t, t + 24 / L]
    boy += [simdi, simdi + 24]
    simdi += 24
    yemler += (f'<g transform="translate({X} {Y})"><circle r="27" fill="{renk}" opacity=".13">'
               f'{anim("r", [0, t, t + .001, .98, 1], [27, 27, 0, 0, 27])}</circle><g>{ikon(dosya, i)}'
               f'<animateTransform attributeName="transform" type="scale" dur="{SURE}s" repeatCount="indefinite" '
               f'keyTimes="0;{t:.4f};{t + .012:.4f};.965;.985;1" values="1;1;0;0;1.15;1"/></g></g>')
    ust = Y + 6 if x == 21 else Y - 26 if y else Y + 40
    yazilar += (f'<text x="{X + 85 if x == 21 else min(X, 835)}" y="{ust}" fill="{renk}" opacity="0">+ {ad}'
                f'{anim("opacity", [0, t, t + .01, t + .05, t + .07, 1], [0, 0, 1, 1, 0, 0])}'
                f'{anim("y", [0, t, t + .07, 1], [ust + 8, ust + 8, ust - 8, ust - 8])}</text>')
    if dosya:
        geri = 42 + 24 * i
        seritler += (f'<path d="{yol}" stroke="{renk}" stroke-width="18" stroke-dasharray="9 {L - 9:.1f}" opacity="0">'
                     f'{anim("stroke-dashoffset", [0, 1], [geri, round(geri - L, 1)])}'
                     f'{anim("opacity", [0, t + .012, .955], [0, 1, 0], KESIK)}</path>')
zaman += [.955, 1]
boy += [simdi, 84]
sinir = [0] + anlar[:8] + [1]
for i in range(9):
    a, b = sinir[i], sinir[i + 1]
    z, d = ([0, b], [1, 0]) if i == 0 else ([0, a, .98], [0, 1, 0]) if i == 8 else ([0, a, b], [0, 1, 0])
    skor += f'<text x="850" y="33" text-anchor="end" opacity="{int(i == 0)}">{i}/8{anim("opacity", z, d, KESIK)}</text>'

kod = "".join(f'<text x="{x}" y="{y}">{s}</text>' for x, y, s in
              [(195, 95, "&lt;/&gt;"), (470, 85, "{ }"), (690, 90, "=&gt;"), (75, 185, "( )"), (345, 200, "git"), (555, 215, "[ ]"), (780, 215, "&amp;&amp;"), (195, 275, "01"), (690, 290, "npm")])

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 312" role="img" aria-label="Python, C#, Java, TypeScript, Next.js, Node.js, PostgreSQL ve Unity ikonlarını toplayan yılan animasyonu">
<defs><linearGradient id="zemin" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#0c2a2c"/><stop offset=".45" stop-color="#0d1520"/><stop offset="1" stop-color="#0b2233"/></linearGradient>
<linearGradient id="govde" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="900" y2="300"><stop stop-color="#2dd4bf"/><stop offset="1" stop-color="#22d3ee"/></linearGradient>
<pattern id="izgara" width="30" height="30" y="57" patternUnits="userSpaceOnUse"><circle cx="15" cy="15" r="1.4" fill="#2dd4bf" opacity=".2"/></pattern><clipPath id="kart"><rect width="900" height="312" rx="16"/></clipPath></defs>
<g clip-path="url(#kart)"><rect width="900" height="312" fill="url(#zemin)"/><rect y="50" width="900" height="262" fill="url(#izgara)"/><rect width="900" height="48" fill="#0a111a" opacity=".75"/></g>
<g font-family="{FONT}" font-size="18" font-weight="600"><circle cx="28" cy="27" r="6" fill="#f87171"/><circle cx="48" cy="27" r="6" fill="#fbbf24"/><circle cx="68" cy="27" r="6" fill="#4ade80"/>
<text x="92" y="33" fill="#9fb0c3">ahmet@github: ~</text><text x="450" y="33" fill="#5eead4" opacity="0">full stack tamamlandı ✓{anim("opacity", [0, anlar[7] + .01, .98], [0, 1, 0], KESIK)}</text><g fill="#e8eef7">{skor}</g></g>
<g font-family="{FONT}" font-size="17" fill="#5eead4" opacity=".16" text-anchor="middle">{kod}</g>
{yemler}
<g fill="none"><path id="yol" d="{yol}" stroke="url(#govde)" stroke-width="18" stroke-linecap="round" stroke-dasharray="84 {L - 84:.1f}" stroke-dashoffset="84">{anim("stroke-dasharray", zaman, [f"{b} {L - b:.1f}" for b in boy])}{anim("stroke-dashoffset", zaman, [round(b - z * L, 1) for b, z in zip(boy, zaman)])}</path>{seritler}</g>
<g><animateMotion dur="{SURE}s" repeatCount="indefinite" calcMode="linear" rotate="auto"><mpath href="#yol"/></animateMotion><path d="M12 0h8l4-3m-4 3l4 3" stroke="#f472b6" stroke-width="2" fill="none"/><circle r="13" fill="#5eead4"/><g fill="#0d1520"><circle cx="4" cy="-5.5" r="3"/><circle cx="4" cy="5.5" r="3"/></g><g fill="#fff"><circle cx="5" cy="-6.3" r="1"/><circle cx="5" cy="4.7" r="1"/></g></g>
<g font-family="{FONT}" font-size="17" font-weight="700" text-anchor="middle" stroke="#0d1520" stroke-width="4" paint-order="stroke">{yazilar}</g></svg>'''
with open("assets/yilan.svg", "w", encoding="utf-8") as f:
    f.write(svg)
