"""Rebuild enemy-ai.svg and blocks.svg. Standard library only: python docs/diagrams/build_diagrams.py
game-loop.svg and module-map.svg are hand-written and not generated here."""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).parent
INK, GREY, ACCENT, BG, PANEL = "#1f2230", "#8a8d9b", "#bf4520", "#f5f5f5", "#ffffff"
FONT = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"


def svg(name, w, h, title, desc, body):
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-labelledby="{name}-t {name}-d" font-family="{FONT}">\n'
            f'<title id="{name}-t">{escape(title)}</title>\n<desc id="{name}-d">{escape(desc)}</desc>\n'
            f'<rect width="{w}" height="{h}" fill="{BG}"/>\n{body}</svg>\n')
    (OUT / f"{name}.svg").write_text(head, encoding="utf-8")


def text(x, y, s, size=14, fill=INK, anchor="middle", weight="400"):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}">{escape(s)}</text>\n'


def rect(x, y, w, h, fill=PANEL, stroke=GREY, sw=1.4):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>\n'


# --- enemy-ai.svg: what each enemy and the boss does, by distance from the player -------------
def enemy_ai():
    W, H = 900, 330
    b = text(450, 30, "What the AI does as the player gets closer", 16, weight="600")
    b += text(450, 50, "Bands are ordered by distance only; they are not drawn to scale.", 12, GREY)
    lanes = [
        ("Enemy (8 in level 1)", 80, [("Shoots arrows", "far"), ("Runs at you", "near"), ("Swings sword", "adjacent")]),
        ("Mace knight (boss)", 205, [("Throws mace", "far"), ("Chain grab", "middle"), ("Walks toward you", "near"), ("Hits you", "adjacent")]),
    ]
    x0, x1 = 190, 860
    for label, y, bands in lanes:
        b += text(20, y + 38, label, 14, anchor="start", weight="600")
        n = len(bands)
        bw = (x1 - x0) / n
        for i, (what, dist) in enumerate(bands):
            x = x0 + i * bw
            focal = i == n - 1
            b += rect(x + 4, y, bw - 8, 60, PANEL, ACCENT if focal else GREY, 2 if focal else 1.4)
            b += text(x + bw / 2, y + 27, what, 14, ACCENT if focal else INK, weight="600" if focal else "400")
            b += text(x + bw / 2, y + 46, dist, 12, GREY)
    b += text(x0, 300, "far from the player", 12, GREY, "start")
    b += text(x1, 300, "right next to the player", 12, GREY, "end")
    b += f'<path d="M{x0+130},296 H{x1-170}" stroke="{GREY}" stroke-width="1.4" marker-end="url(#a)"/>\n'
    defs = (f'<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
            f'<path d="M0,1 L9,5 L0,9 z" fill="{GREY}"/></marker></defs>\n')
    svg("enemy-ai", W, H, "Enemy and boss behaviour by distance",
        "The enemy shoots arrows when far, runs at the player when near and swings a sword when adjacent. "
        "The boss throws a mace when far, grabs with a chain at middle range, walks toward the player when near and hits when adjacent.",
        defs + b)


# --- blocks.svg: the three block types and what each does ---------------------------------------
def blocks():
    W, H = 900, 200
    cards = [("Normal wall", "Walk on top of it", "No climbing, no going through"),
             ("Vine wall", "Climb up, down and sideways", "Works while you touch it"),
             ("Spikes", "Hurt you on touch", "No other fall damage")]
    b = text(450, 30, "The three block types, the same on all four sides", 16, weight="600")
    cw = 280
    for i, (name, main, sub) in enumerate(cards):
        x = 20 + i * (cw + 10)
        focal = i == 1
        b += rect(x, 55, cw, 110, PANEL, ACCENT if focal else GREY, 2 if focal else 1.4)
        b += text(x + cw / 2, 87, name, 15, ACCENT if focal else INK, weight="600")
        b += text(x + cw / 2, 117, main, 14)
        b += text(x + cw / 2, 141, sub, 12, GREY)
    svg("blocks", W, H, "Block types",
        "Normal walls can be walked on but not climbed or passed. Vine walls can be climbed up, down and sideways. "
        "Spikes hurt the player on touch; there is no other fall damage.", b)


if __name__ == "__main__":
    enemy_ai()
    blocks()
