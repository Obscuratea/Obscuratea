"""Build the animated SVGs used by README.md into assets/.

Run: python3 -I build.py   (needs fonttools and brotli)
Animation is plain CSS inside each SVG, which GitHub plays in an <img>.
It stops for people who have "reduce motion" turned on.
"""
import re
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = Path(__file__).resolve().parent
SRC, OUT = HERE / "assets/src", HERE / "assets"
STILL = "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"


def text_path(text, size, x, y, weight=700, tracking=-0.03):
    """Text as an outline, because an SVG in an <img> can't load web fonts."""
    font = instantiateVariableFont(TTFont(SRC / "fonts/space-grotesk.woff2"), {"wght": weight})
    glyphs, cmap, k = font.getGlyphSet(), font.getBestCmap(), size / font["head"].unitsPerEm
    pen = SVGPathPen(glyphs, ntos=lambda n: f"{n:.1f}".rstrip("0").rstrip("."))
    for ch in text:
        g = glyphs[cmap[ord(ch)]]
        g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += g.width * k + tracking * size
    return pen.getCommands(), x


def save(name, svg):
    svg = re.sub(r">\s+<", "><", svg.strip())
    (OUT / name).write_text(svg + "\n")
    print(f"{name}: {len(svg) / 1024:.1f} KB")


def icon(name, css, body, bg=("#25164a", "#0f0a22")):
    save(f"{name}.svg", f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><style>{css}{STILL}</style>
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{bg[0]}"/><stop offset="1" stop-color="{bg[1]}"/></linearGradient></defs>
<rect width="512" height="512" rx="112" fill="url(#bg)"/>{body}</svg>""")


def header():
    name, end = text_path("Obscuratea", 74, 142, 73)
    loop = "M32 32C38 22 51 22 51 32C51 42 38 42 32 32C26 22 13 22 13 32C13 42 26 42 32 32Z"
    at = 'transform="translate(-25 -39.2) scale(2.8)"'
    w = round(end + 52)
    save("header.svg", f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 100" role="img" aria-label="Obscuratea"><style>
.flow{{animation:flow 9s linear infinite}}@keyframes flow{{to{{transform:translateX(-600px)}}}}
.run{{animation:run 4.5s linear infinite}}@keyframes run{{to{{stroke-dashoffset:-100}}}}
.caret{{animation:blink 1.1s steps(1) infinite}}@keyframes blink{{50%{{opacity:0}}}}{STILL}</style>
<defs><linearGradient id="g" gradientUnits="userSpaceOnUse" x1="0" x2="600" spreadMethod="repeat"><stop stop-color="#8f74ff"/><stop offset=".5" stop-color="#f062a6"/><stop offset="1" stop-color="#8f74ff"/></linearGradient>
<mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="100"><path {at} d="{loop}" fill="none" stroke="#fff" stroke-width="6" stroke-linejoin="round"/><path d="{name}" fill="#fff"/></mask></defs>
<g mask="url(#m)"><rect class="flow" width="{w + 600}" height="100" fill="url(#g)"/></g>
<path class="run" {at} d="{loop}" pathLength="100" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-dasharray="9 91" opacity=".9"/>
<rect class="caret" x="{end + 12:.1f}" y="66" width="36" height="7" rx="2" fill="#f062a6"/></svg>""")


def vox():
    pink, violet = "#ff4fd8", "#8b5cff"
    css, body = "", ""
    for i, (y, c, move, t) in enumerate([(144, pink, (120, 40), 2.3), (206, violet, (-70, 90), 2.9), (296, pink, (-130, -40), 2.1),
                                         (206, violet, (100, -50), 2.6), (144, pink, (60, 170), 3.1)]):
        x = 77 + 84 * i
        css += f".f{i}{{animation:k{i} {t}s ease-in-out infinite}}@keyframes k{i}{{35%{{transform:translateY({move[0]}px)}}70%{{transform:translateY({move[1]}px)}}}}"
        body += (f'<clipPath id="c{i}"><rect x="{x}" y="76" width="22" height="360" rx="11"/></clipPath>'
                 f'<rect x="{x}" y="76" width="22" height="360" rx="11" fill="#33245c"/>'
                 f'<g clip-path="url(#c{i})"><rect class="f{i}" x="{x}" y="{y - 374}" width="22" height="400" fill="{c}" opacity=".55"/></g>'
                 f'<g class="f{i}"><rect x="{x - 21}" y="{y}" width="64" height="52" rx="16" fill="{c}"/>'
                 f'<rect x="{x - 8}" y="{y + 22}" width="38" height="8" rx="4" fill="#1a1030"/></g>')
    icon("vox-obscurus", css, body)


def cuniculus():
    # Rings fly outwards from the end of the tunnel. Negative delays start them spread out.
    css = (".r{transform-origin:290px 226px;animation:fly 4s linear infinite}"
           "@keyframes fly{from{transform:scale(.12);opacity:0}25%{opacity:1}80%{opacity:.9}to{transform:scale(1.15);opacity:0}}"
           "@media(prefers-reduced-motion:reduce){.r1{transform:scale(.75)}.r2{transform:scale(.5)}.r3{transform:scale(.25)}}")
    rings = "".join(f'<circle class="r r{i}" style="animation-delay:-{i}s" cx="290" cy="226" r="205" stroke="{c}"/>'
                    for i, c in enumerate(["#c77dff", "#7df9ff", "#ff7ad9", "#fff6c9"]))
    icon("cuniculus", css, f"""<defs><radialGradient id="t" cx="57%" cy="44%" r="70%"><stop stop-color="#fff6c9"/><stop offset=".12" stop-color="#ff7ad9"/><stop offset=".45" stop-color="#5b2a9d"/><stop offset="1" stop-color="#0c0a14"/></radialGradient>
<clipPath id="c"><rect width="512" height="512" rx="112"/></clipPath></defs><rect width="512" height="512" rx="112" fill="url(#t)"/><g clip-path="url(#c)" fill="none" stroke-width="20">{rings}</g>""")


def from_source(name, css, edits):
    """Take an app's own icon and add classes to some of its shapes."""
    svg = (SRC / f"{name}.svg").read_text()
    for old, new in edits:
        assert svg.count(old) >= 1, f"{name}: {old!r} not found"
        svg = svg.replace(old, new)
    save(f"{name}.svg", svg.replace("<defs>", f"<style>{css}{STILL}</style><defs>", 1))


def animus():
    from_source("animus-obscurus",
                ".s{animation:tw 2.4s ease-in-out infinite;transform-box:fill-box;transform-origin:center}"
                ".s:nth-of-type(even){animation-delay:-1.2s}@keyframes tw{50%{transform:scale(.35);opacity:.4}}"
                ".p{animation:beat 1.8s ease-in-out infinite;transform-origin:274px 232px}@keyframes beat{50%{transform:scale(1.18)}}",
                [('<polygon fill=', '<polygon class="s" fill='),
                 ('<rect x="214" y="172"', '<g class="p"><rect x="214" y="172"'),
                 ('300,232" fill="#fff1f8"/>', '300,232" fill="#fff1f8"/></g>')])


def solocups():
    paper = ('<clipPath id="slot"><rect x="150" y="249" width="212" height="230"/></clipPath><g clip-path="url(#slot)"><g class="page">'
             '<rect x="178" y="249" width="156" height="170" rx="8" fill="#fff4f4"/>'
             '<path d="M202 300h108M202 334h108M202 368h64" stroke="#d62839" stroke-width="14" stroke-linecap="round"/></g></g>')
    from_source("solocups",
                ".page{animation:feed 4s ease-in-out infinite}@keyframes feed{0%,12%{transform:translateY(-176px);opacity:1}55%,80%{transform:none;opacity:1}"
                "92%{transform:translateY(40px);opacity:0}93%,to{transform:translateY(-176px);opacity:0}}"
                "@media(prefers-reduced-motion:reduce){.page{display:none}}",
                [("</svg>", paper + "</svg>")])


def drive():
    icon("drive", ".c{animation:b 1.1s steps(1) infinite}@keyframes b{50%{opacity:0}}"
                  ".p{animation:go 2.2s linear infinite}@keyframes go{from{transform:scaleX(0)}}.p{transform-origin:96px 0}",
         '<path d="M112 130l84 76-84 76" fill="none" stroke="#ff4fd8" stroke-width="40" stroke-linecap="round" stroke-linejoin="round"/>'
         '<rect class="c" x="256" y="134" width="84" height="148" rx="12" fill="#f1edff"/>'
         '<rect x="96" y="370" width="320" height="28" rx="14" fill="#4a3580"/><rect class="p" x="96" y="370" width="320" height="28" rx="14" fill="#ff4fd8"/>')


def neuglade():
    icon("neuglade", ".a{animation:a 5s ease-in-out infinite}.b{animation:b 5s ease-in-out infinite}"
                     "@keyframes a{50%{transform:translate(52px,40px)}}@keyframes b{50%{transform:translate(-52px,-40px)}}",
         '<g class="a"><rect x="84" y="104" width="250" height="196" rx="30" fill="#6aa8ff"/><circle cx="122" cy="140" r="13" fill="#0b1a33"/><circle cx="162" cy="140" r="13" fill="#0b1a33"/></g>'
         '<g class="b"><rect x="178" y="212" width="250" height="196" rx="30" fill="#dbe9ff" fill-opacity=".5" stroke="#fff" stroke-width="10"/><circle cx="218" cy="250" r="13" fill="#fff"/><circle cx="258" cy="250" r="13" fill="#fff"/></g>',
         bg=("#1c3a66", "#0a1222"))


for make in (header, vox, cuniculus, animus, solocups, drive, neuglade):
    make()
