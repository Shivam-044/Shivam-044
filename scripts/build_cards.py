"""Write assets/card-*.svg from one source of truth.

Standard library only. Run from the repository root:
    python scripts/build_cards.py
"""
import textwrap
from xml.sax.saxutils import escape

FONT = 'ui-monospace, "JetBrains Mono", Consolas, monospace'
WRAP = 30
MAX_LINES = 3
MAX_TAGS = 3
TAG_CHAR = 7.2
TAG_RIGHT = 240

CARDS = {
    "gridsentinel": {
        "title": "GridSentinel-Edge",
        "sub": "Smart-grid · IoT security",
        "line": "Prototype for anomaly detection in smart-grid and IoT telemetry.",
        "tags": ["Python", "FastAPI", "ESP32"],
        "phase": 0,
        "glyph": ('<g fill="none" stroke="#22D3EE" stroke-width="1.6" stroke-linecap="round">'
                  '<path d="M232 56a24 24 0 0 1 24 -24"/><path d="M232 56a16 16 0 0 1 16 -16"/>'
                  '<path d="M232 56a8 8 0 0 1 8 -8"/></g><circle cx="260" cy="28" r="3" fill="#22D3EE"/>'),
    },
    "minisiem": {
        "title": "Mini-SIEM",
        "sub": "SSH logs · CLI alerts",
        "line": "Monitors local SSH logs and alerts on repeated failed logins by IP.",
        "tags": ["Python", "IPv4", "CLI"],
        "phase": 1,
        "glyph": ('<g stroke-width="1.6" stroke-linecap="round"><path d="M232 30h30" stroke="#075985"/>'
                  '<path d="M232 42h30" stroke="#22D3EE"/><path d="M232 54h30" stroke="#075985"/></g>'
                  '<circle cx="268" cy="42" r="3" fill="#22D3EE"/>'),
    },
    "careerforge": {
        "title": "CareerForge",
        "sub": "Career tracking · Desktop",
        "line": "Desktop tracker for skills, opportunities, applications and interviews.",
        "tags": ["Java", "JavaFX", "MySQL"],
        "phase": 2,
        "glyph": ('<polyline points="232,56 232,48 244,48 244,40 256,40 256,32 268,32" fill="none" '
                  'stroke="#22D3EE" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'),
    },
}


def render_card(card):
    """Render a project card and fail early if text or tags exceed its layout."""
    lines = textwrap.wrap(card["line"], WRAP)
    if len(lines) > MAX_LINES:
        raise ValueError(f'{card["title"]}: description wraps to {len(lines)} lines')
    if len(card["tags"]) > MAX_TAGS:
        raise ValueError(f'{card["title"]}: use at most {MAX_TAGS} technology tags')

    desc = "".join(
        f'<text x="24" y="{88 + i * 16}" class="desc">{escape(line)}</text>'
        for i, line in enumerate(lines)
    )

    tags, x = [], 24.0
    for tag in card["tags"]:
        width = len(tag) * TAG_CHAR + 18
        tags.append(
            f'<rect x="{x:.1f}" y="136" width="{width:.1f}" height="24" rx="6" '
            f'fill="none" stroke="#075985"/>'
            f'<text x="{x + 9:.1f}" y="152" class="tag">{escape(tag)}</text>'
        )
        x += width + 8
    if x - 8 > TAG_RIGHT:
        raise ValueError(f'{card["title"]}: technology tags exceed the card width')

    delay = f'-{card["phase"] * 1.3:.1f}s'
    title = escape(card["title"])
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 264 170" width="264" height="170" role="img" aria-label="{title}: {escape(card["line"])}">
<title>{title}</title>
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0B1B31"/><stop offset="1" stop-color="#070B14"/></linearGradient>
<linearGradient id="top" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="#22D3EE" stop-opacity="0"/><stop offset=".5" stop-color="#22D3EE"/><stop offset="1" stop-color="#22D3EE" stop-opacity="0"/></linearGradient>
</defs>
<style>
text{{font-family:{FONT}}}
.title{{font-size:17px;font-weight:700;fill:#F8FAFC}}
.sub{{font-size:12px;fill:#22D3EE}}
.desc{{font-size:12px;fill:#BAE6FD}}
.tag{{font-size:12px;fill:#94A3B8}}
.pulse{{stroke:#22D3EE;stroke-opacity:.45;animation:pulse 4s ease-in-out infinite}}
@keyframes pulse{{0%,100%{{stroke-opacity:.2}}50%{{stroke-opacity:.85}}}}
@media (prefers-reduced-motion:reduce){{.pulse{{animation:none}}}}
</style>
<rect x=".5" y=".5" width="263" height="169" rx="12" fill="url(#bg)" stroke="#075985"/>
<rect class="pulse" x=".5" y=".5" width="263" height="169" rx="12" fill="none" style="animation-delay:{delay}"/>
<rect x="24" y="0" width="216" height="2" fill="url(#top)"/>
<g transform="translate(-16 0)">{card["glyph"]}</g>
<text x="24" y="46" class="title">{title}</text>
<text x="24" y="66" class="sub">{escape(card["sub"])}</text>
{desc}
{"".join(tags)}
</svg>
'''


def main():
    for slug, card in CARDS.items():
        with open(f"assets/card-{slug}.svg", "w", encoding="utf-8") as output:
            output.write(render_card(card))


if __name__ == "__main__":
    main()
