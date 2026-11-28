"""Build assets/pulse.svg: a live consistency strip from GitHub contribution data.

Standard library only. Run by .github/workflows/pulse.yml with GITHUB_TOKEN + USERNAME.
"""
import json
import os
import sys
import urllib.request
from dataclasses import dataclass
from datetime import date, timedelta
from xml.sax.saxutils import escape

FONT = 'ui-monospace, "JetBrains Mono", Consolas, monospace'
QUERY = (
    "query($login:String!){user(login:$login){contributionsCollection{"
    "contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"
)
WEEKS = 12
MAX_BAR = 70
MIN_BAR = 2


@dataclass
class Metrics:
    total: "int | None"
    streak: "int | None"
    active_30: "int | None"


def parse_days(payload):
    """Flatten a GraphQL payload to [(date, count)], oldest first."""
    if not isinstance(payload, dict) or payload.get("errors"):
        raise ValueError("GraphQL returned errors")
    try:
        weeks = payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
        return [(d["date"], int(d["contributionCount"]))
                for w in weeks for d in w["contributionDays"]]
    except (KeyError, TypeError) as exc:
        raise ValueError("unexpected payload shape") from exc


def compute_metrics(days, today):
    by_date = dict(days)
    today_d = date.fromisoformat(today)

    year_start = today_d - timedelta(days=364)
    total = sum(c for d, c in days if year_start <= date.fromisoformat(d) <= today_d)

    cursor = today_d if by_date.get(today_d.isoformat(), 0) > 0 else today_d - timedelta(days=1)
    streak = 0
    while by_date.get(cursor.isoformat(), 0) > 0:
        streak += 1
        cursor -= timedelta(days=1)

    window_start = today_d - timedelta(days=29)
    active_30 = sum(1 for d, c in days
                    if window_start <= date.fromisoformat(d) <= today_d and c > 0)
    return Metrics(total, streak, active_30)


def _weekly_totals(days):
    counts = [c for _, c in days][-WEEKS * 7:]
    counts = [0] * (WEEKS * 7 - len(counts)) + counts
    return [sum(counts[i * 7:(i + 1) * 7]) for i in range(WEEKS)]


def _fmt(value):
    return "\u2014" if value is None else f"{value:,}"


def render_svg(metrics, days, username):
    weeks = _weekly_totals(days)
    peak = max(weeks)
    bars = []
    for i, w in enumerate(weeks):
        h = MIN_BAR if peak == 0 else max(MIN_BAR, round(w / peak * MAX_BAR))
        x = 28 + i * 34
        y = 112 - h
        bars.append(
            f'<rect class="bar" x="{x}" y="{y}" width="22" height="{h}" rx="3" '
            f'fill="url(#g)" style="animation-delay:{i * 0.06:.2f}s"/>'
        )

    stats = [(476, metrics.total, "contributions / year"),
             (650, metrics.streak, "day streak"),
             (760, metrics.active_30, "active / 30 days")]
    stat_svg = "".join(
        f'<text x="{x}" y="78" class="num">{_fmt(v)}</text>'
        f'<text x="{x}" y="100" class="lab">{escape(label)}</text>'
        for x, v, label in stats
    )
    user = escape(username)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 150" width="900" height="150" role="img" aria-label="GitHub activity for {user}: contributions, streak and active days">
<defs>
<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#22D3EE"/><stop offset="1" stop-color="#075985"/></linearGradient>
</defs>
<style>
text{{font-family:{FONT}}}
.title{{font-size:13px;fill:#94A3B8}}
.num{{font-size:34px;font-weight:700;fill:#F8FAFC}}
.lab{{font-size:12px;fill:#BAE6FD}}
.axis{{font-size:12px;fill:#94A3B8}}
.bar{{transform-box:fill-box;transform-origin:50% 100%;animation:rise .8s ease-out both}}
.live{{animation:blink 2.4s ease-in-out infinite}}
@keyframes rise{{from{{transform:scaleY(0)}}to{{transform:scaleY(1)}}}}
@keyframes blink{{0%,100%{{opacity:1}}50%{{opacity:.25}}}}
@media (prefers-reduced-motion:reduce){{.bar,.live{{animation:none}}}}
</style>
<rect width="900" height="150" rx="12" fill="#070B14" stroke="#075985"/>
<circle class="live" cx="32" cy="29" r="4" fill="#22D3EE"/>
<text x="46" y="34" class="title">~/{user}/pulse</text>
{"".join(bars)}
<line x1="28" y1="114" x2="436" y2="114" stroke="#075985"/>
<text x="28" y="136" class="axis">12 weeks ago</text>
<text x="436" y="136" class="axis" text-anchor="end">now</text>
{stat_svg}
</svg>
'''


def fetch_payload(token, username):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": username}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "profile-pulse"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def main(argv):
    out = os.environ.get("PULSE_OUT", "assets/pulse.svg")
    try:
        token, username = os.environ["GITHUB_TOKEN"], os.environ["USERNAME"]
        days = parse_days(fetch_payload(token, username))
        svg = render_svg(compute_metrics(days, date.today().isoformat()), days, username)
    except (OSError, ValueError, KeyError) as exc:
        print(f"pulse: not updated ({exc})", file=sys.stderr)
        return 1
    tmp = out + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(svg)
    os.replace(tmp, out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
