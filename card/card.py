"""Draws assets/card.svg and assets/card-mobile.svg from public GitHub data. Needs only Python 3 and GH_TOKEN."""
import base64, datetime as dt, json, os, re, urllib.request
from html import escape
from pathlib import Path

LOGIN = "dungkhoai"
YEARS = "10"
ABOUT = [("clock", "10 years of experience"), ("phone", "Mobile, web, backend"), ("tool", "Developer tools"), ("link", f"github.com/{LOGIN}")]
TILES = [("kotlin", "#7F52FF", "#fff"), ("swift", "#F05138", "#fff"), ("react", "#242938", "#61DAFB"),
         ("javascript", "#F0DB4F", "#323330"), ("rust", "#242938", "#DEA584"), ("python", "#3776AB", "#fff")]

HERE = Path(__file__).parent
SANS = "Inter,-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
TXT, DIM, GREEN, BLUE, LINE = "#e6edf3", "#8b949e", "#3fb950", "#6189e0", "#30363d"
HEAT = ["#0d1117", "#0e4429", "#006d32", "#26a641", "#39d353"]

QUERY = """query($login:String!){user(login:$login){avatarUrl(size:280)
 repositories(ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,first:100){nodes{name stargazerCount
  releases(first:1,orderBy:{field:CREATED_AT,direction:DESC}){totalCount nodes{tagName createdAt}}
  languages(first:20,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}}}}}"""
COMMITS = """query($login:String!,$name:String!,$since:GitTimestamp!,$after:String){repository(owner:$login,name:$name){
 defaultBranchRef{target{... on Commit{history(first:100,since:$since,after:$after){pageInfo{hasNextPage endCursor}
  nodes{authoredDate author{name}}}}}}}}"""


def ask(query, **v):
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": query, "variables": v}).encode(),
                                 {"Authorization": "bearer " + os.environ["GH_TOKEN"], "User-Agent": "profile-card"})
    res = json.load(urllib.request.urlopen(req, timeout=30))
    if res.get("errors"):
        raise SystemExit(res["errors"])
    return res["data"]


def load(start):
    since = f"{start}T00:00:00Z"
    user = ask(QUERY, login=LOGIN)["user"]
    repos = [r for r in user["repositories"]["nodes"] if r["name"] != LOGIN]  # this profile repo does not count
    days = {}
    for r in repos:
        after = None
        while True:
            ref = ask(COMMITS, login=LOGIN, name=r["name"], since=since, after=after)["repository"]["defaultBranchRef"]
            if not ref:
                break
            h = ref["target"]["history"]
            for c in h["nodes"]:
                if not (c["author"]["name"] or "").endswith("[bot]"):
                    d = c["authoredDate"][:10]
                    days[d] = days.get(d, 0) + 1
            if not h["pageInfo"]["hasNextPage"]:
                break
            after = h["pageInfo"]["endCursor"]
    avatar = urllib.request.urlopen(user["avatarUrl"], timeout=30)
    return repos, days, f"data:{avatar.headers.get_content_type()};base64,{base64.b64encode(avatar.read()).decode()}"


def streaks(days, today):
    day = lambda n: str(today - dt.timedelta(n))
    now, i = 0, 0 if day(0) in days else 1
    while day(i + now) in days:
        now += 1
    best = run = 0
    for n in range(371, -1, -1):
        run = run + 1 if day(n) in days else 0
        best = max(best, run)
    return now, best


def text(x, y, s, size=13, fill=TXT, weight=500, anchor="start", font=SANS, extra=""):
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{extra}>{escape(str(s))}</text>'


def rect(x, y, w, h, fill, rx=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"/>'


def brand(name, x, y, size, fill):
    d = re.search(r' d="([^"]+)"', (HERE / f"icons/{name}.svg").read_text())[1]
    return f'<path transform="translate({x} {y}) scale({size / 24:.4f})" fill="{fill}" d="{d}"/>'


# 16x16 line icons
LINES = {
    "clock": '<circle cx="8" cy="8" r="6"/><path d="M8 4.500V8l2.500 1.500"/>',
    "phone": '<rect x="4" y="1.500" width="8" height="13" rx="1.800"/><path d="M7 12.200h2"/>',
    "tool": '<rect x="1.500" y="2.500" width="13" height="11" rx="1.800"/><path d="M4.500 6l2 2-2 2M8.500 10.200h3"/>',
    "link": '<path d="M7 4.500H5a3.500 3.500 0 0 0 0 7h2M9 4.500h2a3.500 3.500 0 0 1 0 7H9M5.500 8h5"/>',
    "star": '<path d="M8 1.800l1.900 3.900 4.300.600-3.100 3 .700 4.300L8 11.600l-3.800 2 .700-4.300-3.100-3 4.300-.600z"/>',
    "box": '<path d="M8 1.500l5.700 3.200v6.600L8 14.500l-5.700-3.200V4.700zM2.300 4.700L8 8l5.700-3.300M8 8v6.500"/>',
    "tag": '<path d="M2 2.500v5l6.500 6.500 5-5L7 2.500zM5 5.500h.01"/>',
    "up": '<path d="M8 13.500V6M4.800 9L8 5.800 11.200 9M3 2.500h10"/>',
    "code": '<path d="M5 4L1.500 8 5 12M11 4l3.500 4L11 12"/>',
}


def icon(name, x, y, color, size=16):
    return f'<g transform="translate({x} {y}) scale({size / 16})" fill="none" stroke="{color}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">{LINES[name]}</g>'


def show(cls, delay, body):
    """Wraps body in an entrance animation. Without animation support the final state is what you see."""
    return f'<g class="{cls}" style="animation-delay:{delay:.2f}s">{body}</g>'


CSS = """
.cur{animation:type .9s steps(6) .5s both,blink 1.1s steps(1) 1.6s infinite}
.cmd{animation:cmd .9s steps(6) .5s both}
.in{animation:in .5s ease-out both}
.pop{animation:pop .55s cubic-bezier(.3,1.5,.5,1) both;transform-box:fill-box;transform-origin:center}
.wk{animation:fade .35s ease-out both}
.ring{stroke-dasharray:1;animation:ring 1.6s ease-in-out both}
.comet{stroke-dasharray:.1 .9;opacity:0;animation:comet 4s linear 3.4s infinite}
.grow{animation:grow 1.1s ease-out 2.4s both;transform-origin:60px 0}
.flame{animation:flame 1.3s ease-in-out infinite;transform-box:fill-box;transform-origin:50% 100%}
.bob{animation:bob 3.6s ease-in-out infinite}
.hot{animation:hot 2.4s ease-in-out infinite}
@keyframes type{from{transform:translateX(-82.8px)}}
@keyframes cmd{from{transform:translateX(-82.8px)}}
@keyframes blink{50%{opacity:0}}
@keyframes in{from{opacity:0;transform:translateX(-14px)}}
@keyframes pop{from{opacity:0;transform:scale(.4)}}
@keyframes fade{from{opacity:0}}
@keyframes ring{from{stroke-dashoffset:1}}
@keyframes comet{from{stroke-dashoffset:1;opacity:.9}to{stroke-dashoffset:0;opacity:.9}}
@keyframes grow{from{transform:scaleX(0)}}
@keyframes flame{0%,100%{transform:scale(1)}35%{transform:scale(.9,1.14) rotate(-3deg)}70%{transform:scale(1.06,.93) rotate(3deg)}}
@keyframes bob{0%,60%,100%{transform:none}30%{transform:translateY(-6px)}}
@keyframes hot{50%{opacity:.45}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}.comet{display:none}}
"""


# Where each part goes on the narrow card for phones: x, y, scale
NARROW = {"who": (-30, -28, 1), "stats": (-610, 136, 1), "ring": (-394, 194.5, .72), "streak": (0, 110, 1),
          "langs": (-40.6, 18.7, 1.176), "tiles": (-305.1, 491.7, .677), "heat": (-449, 347, 1), "legend": (-675, 347, 1)}


def draw(repos, days, avatar, today, narrow=False):
    o = []

    def part(name):
        x, y, k = NARROW[name] if narrow else (0, 0, 1)
        o.append(("</g>" if o else "") + f'<g transform="translate({x} {y}) scale({k})">')

    part("who")
    # who
    o.append('<g clip-path="url(#cmd)">' + text(70, 78, "~ $ whoami", 23, GREEN, 700, font=MONO, extra=' textLength="138" lengthAdjust="spacingAndGlyphs" xml:space="preserve"') + "</g>")
    o.append(f'<rect class="cur" x="220" y="59" width="12" height="23" fill="{GREEN}"/>')
    o.append(brand("github", *((428, 58, 32) if narrow else (1100, 28, 40)), "#fff"))
    o.append(show("pop", 1.4, f'<image href="{avatar}" x="60" y="100" width="140" height="140" clip-path="url(#av)"/><circle cx="130" cy="170" r="70" fill="none" stroke="{LINE}"/>'))
    for i, (ic, s) in enumerate(ABOUT):
        o.append(show("in", 1.6 + i * .15, icon(ic, 236, 112 + i * 34, DIM, 20) + text(268, 128.5 + i * 34, s, 19)))

    # stats
    stars = sum(r["stargazerCount"] for r in repos)
    rel = sorted((n for r in repos for n in r["releases"]["nodes"]), key=lambda n: n["createdAt"])
    size, color = {}, {}
    for r in repos:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            size[n], color[n] = size.get(n, 0) + e["size"], e["node"]["color"] or DIM
    rows = [("star", "#fbbf24", "Total stars:", stars)] if stars else []
    rows += [("box", "#34d399", "Public projects:", len(repos)), ("up", "#60a5fa", "Releases:", sum(r["releases"]["totalCount"] for r in repos))]
    rows += [("tag", "#a78bfa", "Latest release:", rel[-1]["tagName"])] if rel else []
    rows += [("code", "#f87171", "Languages used:", len(size))]
    part("stats")
    o.append(show("in", 1.8, text(640, 124, f"{LOGIN}'s GitHub Stats", 19, weight=600)))
    step = 123 / (len(rows) - 1)
    for i, (ic, col, k, v) in enumerate(rows):
        y = round(163 + i * step, 1)
        o.append(show("in", 1.95 + i * .15, icon(ic, 640, y - 14.5, col, 18) + text(668, y, k, 17) + text(890, y, v, 17, anchor="end")))
    part("ring")
    ring = 'cx="1050" cy="209" r="87.500" fill="none" stroke-width="12" pathLength="1" transform="rotate(-90 1050 209)"'
    o.append(f'<circle class="ring" style="animation-delay:1.6s" {ring} stroke="{BLUE}"/><circle class="comet" {ring} stroke="#b9cdff"/>')
    o.append(show("pop", 2.4, text(1050, 220, YEARS, 50, weight=700, anchor="middle") + text(1050, 246, "years", 15, DIM, anchor="middle")))

    # streak
    total, (now, best) = sum(days.values()), streaks(days, today)
    part("streak")
    for i, (x, v, k) in enumerate([(117, total, "Commits"), (230, now, "Current streak"), (343, best, "Longest streak")]):
        o.append(show("pop", 2.2 + i * .15, text(x, 412, v, 28, weight=600, anchor="middle") + text(x, 460, k, 15, DIM, anchor="middle")))
    o.append(show("wk", 2.2, f'<path d="M173.500 376v72M286.500 376v72" stroke="{LINE}"/>'))
    o.append(f'<path class="ring" pathLength="1" style="animation-delay:2.2s" d="M212 373.500A34 34 0 1 0 248 373.500" fill="none" stroke="{GREEN}" stroke-width="4" stroke-linecap="round"/>')
    o.append(show("pop", 2.9, f'<g class="flame"><path transform="translate(219 352)" fill="{GREEN}" d="M12 0c1 4 7 7 7 14a8 8 0 0 1-16 0c0-3 1.500-5 3-6.500 0 2 .8 3 2 3.500C7.500 7 9 3 12 0z"/></g>'))

    # languages
    top = sorted(size.items(), key=lambda s: -s[1])[:5]
    x, sum_ = 60.0, sum(v for _, v in top) or 1
    part("langs")
    o.append('<g class="grow"><g clip-path="url(#bar)">')
    for n, v in top:
        w = 340 * v / sum_
        o.append(rect(round(x, 2), 496, round(w + .5, 2), 10, color[n]))
        x += w
    o.append("</g></g>")
    for i, (n, v) in enumerate(top):
        cx, y = 64 + (i % 2) * 150, 533 + (i // 2) * 24
        o.append(show("in", 2.7 + i * .12, f'<circle cx="{cx}" cy="{y - 5}" r="5" fill="{color[n]}"/>' + text(cx + 11, y, n, 15)))

    # tiles
    part("tiles")
    for i, (n, bg, fg) in enumerate(TILES):
        x = 495 + i * 101
        o.append(show("pop", 2.2 + i * .1, show("bob", 4 + i * .18, rect(x, 352, 86, 86, bg, 20) + brand(n, x + 18, 370, 50, fg))))

    # heat map
    part("heat")
    o.append(show("in", 2.3, text(479, 479, f"{total:,} commits to public projects in the last year", 16, weight=600)))
    first = today - dt.timedelta((today.weekday() + 1) % 7 + (32 if narrow else 52) * 7)
    peak, month, last, weeks = max(days.values(), default=1), None, -9, {}
    for n in range((today - first).days + 1):
        d = first + dt.timedelta(n)
        wk, c = n // 7, days.get(str(d), 0)
        if n % 7 == 0 and d.month != month:
            month = d.month
            if wk - last > 2 and (first + dt.timedelta(21)).month == month or wk > 2:
                o.append(show("wk", 2.4 + wk * .03, text(479 + wk * 12, 498, d.strftime("%b"), 11)))
                last = wk
        cell = rect(479 + wk * 12, 502 + n % 7 * 12, 10, 10, HEAT[0 if not c else 1 + min(3, (c - 1) * 4 // peak)], 2)
        weeks.setdefault(wk, []).append(show("hot", 4.5 + n % 7 * .2, cell) if c else cell)
    o += [show("wk", 2.4 + wk * .03, "".join(cells)) for wk, cells in weeks.items()]
    part("legend")
    o.append(show("wk", 4, text(1020, 598, "Less", 11, anchor="end") + "".join(rect(1028 + i * 9, 591, 7, 7, h, 1.5) for i, h in enumerate(HEAT)) + text(1077, 598, "More", 11)) + "</g>")
    w, h = (460, 975) if narrow else (1200, 630)

    label = f"{LOGIN}: developer with {YEARS} years of experience in mobile, web, backend and developer tools. {total} commits to {len(repos)} public projects in the last year."
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(label)}">
<title>{escape(label)}</title>
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#0d1117"/><stop offset="1" stop-color="#21262d"/></linearGradient>
<clipPath id="cmd"><rect class="cmd" x="66" y="52" width="142.500" height="40"/></clipPath>
<clipPath id="av"><circle cx="130" cy="170" r="70"/></clipPath><clipPath id="bar"><rect x="60" y="496" width="340" height="10" rx="5"/></clipPath></defs>
<style>{CSS}</style>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="16" fill="url(#bg)" stroke="{LINE}"/>
{chr(10).join(o)}
</svg>
'''


if __name__ == "__main__":
    today = dt.datetime.now(dt.timezone.utc).date()
    data = load(today - dt.timedelta(371))
    for name, narrow in [("card", False), ("card-mobile", True)]:
        (HERE.parent / f"assets/{name}.svg").write_text(draw(*data, today, narrow))
