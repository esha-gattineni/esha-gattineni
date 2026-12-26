"""Draws the profile's cards. Edit the text below, then:

    pip install fonttools brotli uharfbuzz && python assets/build.py

Letters are drawn as shapes, so the cards look the same on every computer. Each card comes
in dark and light, and in a wide and a phone layout.
"""

import random
from html import escape
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).parent

HELLO = "Hi, I'm Esha Gattineni"
ROLE = ["Software Engineer | Payments & Fintech", "Java, Spring Boot, Python & AI Agents"]
ROLE_PHONE = ["Software Engineer", "Payments & Fintech", "Java, Python, AI Agents"]
PITCH = "I build systems that move money correctly."
SUB = "3 years' experience · San Francisco"

PROOF = [
    ("20/20", ["payments recovered", "after a forced crash"]),
    ("1,000", ["swipes at once in the", "demo's stress test"]),
    ("5", ["kinds of mismatch", "found and explained"]),
    ("200+", ["Java tests on a real", "PostgreSQL database"]),
]

FLOW_TITLE = ["The same payment can arrive twice.", "The money only moves"]
FLOW_END = "once."
FLOW = [
    ("Check", ["Card, limits, fraud", "and balance, decided", "in milliseconds"]),
    ("Hold", ["Set the money aside,", "so two cards can't", "spend it at once"]),
    ("Charge", ["Move it in a ledger", "where every debit", "has its credit"]),
    ("Reconcile", ["Compare with the", "card network and", "explain differences"]),
]

WORK = {
    "investigator": (
        "Mismatch Investigator",
        "AI agent",
        "Finds out why a payment doesn't match. It can read the records, but never move money.",
        "LangGraph · Python · FastAPI",
    ),
    "router": (
        "LLM Router",
        "AI backend",
        "Sends each request to one of two AI models, with automatic fallback and cost tracking.",
        "FastAPI · LangChain · Docker",
    ),
    "ranking": (
        "Offer Ranking",
        "Machine learning",
        "Predicts which offer gets the click, trained on 1M rows of public ad data.",
        "TensorFlow · FastAPI · scikit-learn",
    ),
}

THEMES = {
    "dark": dict(card="#141a2a", tile="#1c2438", line="#2b3652", text="#f1f4fa", soft="#a7b2c8",
                 accent="#8fb0ff", ok="#4cc38a", no="#f0716a", cell="#232d45", on="#101626"),
    "light": dict(card="#f4f6fb", tile="#ffffff", line="#d3dae8", text="#161d2e", soft="#525e78",
                  accent="#2447b5", ok="#1f8a55", no="#cf3f36", cell="#dde3ef", on="#ffffff"),
}


class Font:
    def __init__(self, name):
        font = TTFont(HERE / "fonts" / f"{name}.woff2")
        self.glyphs, self.order = font.getGlyphSet(), font.getGlyphOrder()
        self.em = font["head"].unitsPerEm
        font.flavor = None
        plain = HERE / f".{name}.ttf"
        font.save(plain)
        self.hb = hb.Font(hb.Face(hb.Blob(plain.read_bytes())))
        plain.unlink()

    def shape(self, text):
        buffer = hb.Buffer()
        buffer.add_str(text)
        buffer.guess_segment_properties()
        hb.shape(self.hb, buffer)
        return list(zip(buffer.glyph_infos, buffer.glyph_positions))

    def width(self, text, size):
        return sum(p.x_advance for _, p in self.shape(text)) * size / self.em

    def path(self, text, x, y, size):
        scale, pen = size / self.em, SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for info, pos in self.shape(text):
            assert info.codepoint, f"no letter shape for something in {text!r}"
            move = (scale, 0, 0, -scale, x + pos.x_offset * scale, y - pos.y_offset * scale)
            self.glyphs[self.order[info.codepoint]].draw(TransformPen(pen, move))
            x += pos.x_advance * scale
        return pen.getCommands()


SERIF, ITALIC = Font("source-serif-4-latin-600-normal"), Font("source-serif-4-latin-600-italic")
SANS, BOLD = Font("schibsted-grotesk-latin-400-normal"), Font("schibsted-grotesk-latin-600-normal")


def text(font, words, x, y, size, color):
    return f'<path fill="{color}" d="{font.path(words, x, y, size)}"/>'


def fits(font, words, size, room):
    assert font.width(words, size) <= room, f"{words!r} is too long for its box"


def box(x, y, w, h, fill, line="none", r=10, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{line}" {extra}/>'


def wrap(font, words, size, width):
    lines = [""]
    for word in words.split():
        trial = f"{lines[-1]} {word}".strip()
        if font.width(trial, size) > width:
            lines.append(word)
        else:
            lines[-1] = trial
    return lines


def card(w, h, c, body, title, css=""):
    still = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
        f"<title>{escape(title)}</title><style>{css}{still}</style>"
        + box(0.5, 0.5, w - 1, h - 1, c["card"], c["line"], 14) + "".join(body) + "</svg>"
    )


def hero(c, phone):
    w, pad = (400, 24) if phone else (846, 40)
    roles, size, step = (ROLE_PHONE, 30, 37) if phone else (ROLE, 35, 45)
    out = [text(SANS, HELLO, pad, 48 if phone else 54, 17, c["soft"])]
    y = 90 if phone else 102
    for line in roles:
        out.append(text(SERIF, line, pad, y, size, c["text"]))
        y += step
    out.append(text(ITALIC, PITCH, pad, y - 2, 18.5 if phone else 26, c["accent"]))
    out.append(text(SANS, SUB, pad, y + 30, 16, c["soft"]))
    # Each square is a payment. A wave runs across, and each one lands approved or declined.
    top, gap, cell = y + 58, 20, 14
    columns, rows = (w - 2 * pad + gap - cell) // gap, 5 if phone else 6
    left = (w - (columns * gap - (gap - cell))) / 2
    rng, css = random.Random(11), "@keyframes p{0%,100%{opacity:0}8%{opacity:1}55%{opacity:.75}80%{opacity:0}}"
    css += ".a{animation:p 7s infinite both}"
    for col in range(columns):
        for row in range(rows):
            x, cy = left + col * gap, top + row * gap
            out.append(box(round(x, 1), cy, cell, cell, c["cell"], r=3))
            if rng.random() < 0.36:
                color = rng.choices([c["accent"], c["ok"], c["no"]], [5, 3, 1])[0]
                delay = -7 + col * 4.2 / columns + rng.random() * 1.6
                out.append(box(round(x, 1), cy, cell, cell, color, r=3,
                               extra=f'class="a" style="animation-delay:{delay:.2f}s"'))
    return card(w, top + rows * gap + 24, c, out, f"{HELLO}. {' '.join(roles)}. {PITCH}", css)


def heading(c, pad, title, sub):
    return [f'<circle cx="{pad + 4}" cy="38" r="4.5" fill="{c["accent"]}"/>',
            text(SERIF, title, pad + 18, 46, 24, c["text"]), text(SANS, sub, pad, 74, 16, c["soft"])]


def grid(phone, count, height, top):
    w, pad = (400, 20) if phone else (846, 28)
    across = 2 if phone else 4
    tile = (w - 2 * pad - 14 * (across - 1)) / across
    spots = [(round(pad + i % across * (tile + 14), 1), top + i // across * (height + 14)) for i in range(count)]
    return w, pad, round(tile, 1), spots, spots[-1][1] + height + 26


def proof(c, phone):
    w, pad, tile, spots, bottom = grid(phone, len(PROOF), 124, 96)
    out = heading(c, pad, "Proof", "Tested on my card payment engine")
    for (x, y), (number, label) in zip(spots, PROOF):
        for line in label:
            fits(SANS, line, 14.5, tile - 28)
        out += [box(x, y, tile, 124, c["tile"], c["line"]), text(SERIF, number, x + 16, y + 50, 38, c["accent"])]
        out += [text(SANS, line, x + 16, y + 80 + i * 20, 14.5, c["text"]) for i, line in enumerate(label)]
    return card(w, bottom, c, out, "Proof: " + "; ".join(f"{n} {' '.join(t)}" for n, t in PROOF))


def flow(c, phone):
    w, pad, tile, spots, bottom = grid(phone, len(FLOW), 136, 118)
    size = 21 if phone else 27
    out = [text(ITALIC, FLOW_TITLE[0], pad, 50, size, c["text"]),
           text(ITALIC, FLOW_TITLE[1], pad, 86, size, c["text"]),
           text(ITALIC, FLOW_END, pad + ITALIC.width(FLOW_TITLE[1] + " ", size), 86, size, c["accent"])]
    css = "@keyframes s{0%{opacity:0}4%,24%{opacity:1}28%,100%{opacity:0}}.s{opacity:0;animation:s 8s infinite}"
    for i, ((x, y), (name, lines)) in enumerate(zip(spots, FLOW)):
        for line in lines:
            fits(SANS, line, 14.5, tile - 28)
        out += [box(x, y, tile, 136, c["tile"], c["line"]),
                box(x, y, tile, 136, "none", c["accent"], extra=f'stroke-width="2.5" class="s" style="animation-delay:{i * 2 - 8}s"'),
                f'<circle cx="{x + 28}" cy="{y + 31}" r="14" fill="{c["accent"]}"/>',
                text(BOLD, str(i + 1), x + 28 - BOLD.width(str(i + 1), 14) / 2, y + 36, 14, c["on"]),
                text(SERIF, name, x + 51, y + 38, 20.5, c["text"])]
        out += [text(SANS, line, x + 16, y + 73 + j * 20, 14.5, c["soft"]) for j, line in enumerate(lines)]
    return card(w, bottom, c, out, f"{' '.join(FLOW_TITLE)} {FLOW_END} Check, hold, charge, reconcile.", css)


def work(key):
    name, tag, about, stack = WORK[key]

    def draw(c, phone):
        w, pad = (400, 22) if phone else (846, 28)
        out = [text(SERIF, name, pad, 46, 24, c["text"])]
        tag_w = BOLD.width(tag, 13) + 24
        x, y = (pad, 60) if phone else (pad + SERIF.width(name, 24) + 16, 26)
        out += [box(round(x, 1), y, round(tag_w, 1), 26, c["tile"], c["line"], 13), text(BOLD, tag, x + 12, y + 17.5, 13, c["accent"])]
        y = 114 if phone else 82
        for line in wrap(SANS, about, 16.5, w - 2 * pad):
            out.append(text(SANS, line, pad, y, 16.5, c["text"]))
            y += 25
        out.append(text(BOLD, stack, pad, y + 7, 14.5, c["soft"]))
        out.append(f'<path d="M{w - pad - 16} 38h14m-6-6 6 6-6 6" fill="none" stroke="{c["accent"]}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>')
        return card(w, y + 32, c, out, f"{name}: {about} {stack}")

    return draw


CARDS = {"hero": hero, "proof": proof, "flow": flow, **{key: work(key) for key in WORK}}

if __name__ == "__main__":
    for name, draw in CARDS.items():
        for theme, colors in THEMES.items():
            for phone in (False, True):
                file = HERE / f"{name}-{theme}{'-phone' if phone else ''}.svg"
                file.write_text(draw(colors, phone))
    print(f"Drew {len(CARDS) * 4} files in {HERE}")
