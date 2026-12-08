#!/usr/bin/env python3
"""Génère les cartes SVG animées du profil GitHub de Nihad Chliyah.

- Avec une variable d'environnement GH_TOKEN, les données sont récupérées
  en direct via l'API GraphQL de GitHub puis enregistrées dans data.json.
- Sans jeton (ou si l'API échoue), le dernier data.json est réutilisé.

Pour modifier les textes (accroche, discussion, technos, projets),
il suffit d'éditer le bloc CONFIG ci-dessous.
"""
import json
import math
import os
import random
import urllib.request
from datetime import date, timedelta
from html import escape

LOGIN = "nihadchliyah"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "assets")

# --------------------------------------------------------------------------
# CONFIG — textes du profil
# --------------------------------------------------------------------------
CONFIG = {
    "name": "Nihad Chliyah",
    "taglines": [
        "Développeuse Fullstack",
        "Passionnée d'IA & de cybersécurité",
        "Alternante chez SNCF",
    ],
    "meta": [
        ("Alternance Développeuse Fullstack — SNCF", "#9b7bff"),
        ("IT Akademy — Développeur Full Stack (RNCP 38606, niv. 6)", "#5eead4"),
        ("En veille : IA · Cybersécurité · Nouvelles technos", "#fbbf24"),
    ],
    "chat": [
        ("q", "Salut ! Tu te présentes ?"),
        ("a", "Moi c'est Nihad, développeuse fullstack en alternance chez SNCF."),
        ("q", "Tu construis quoi ?"),
        ("a", "Des applis web de bout en bout : API, front et bases de données."),
        ("q", "Et ce qui te fait vibrer ?"),
        ("a", "L'IA et la cybersécurité. Mon Snake apprend à jouer tout seul !"),
        ("q", "Ta devise ?"),
        ("a", "La meilleure façon d'apprendre, c'est de faire."),
    ],
    "stack": [
        ("LANGAGES & FRONTEND", "#9b7bff", [
            ("JS", "JavaScript", "#f7df1e", "#111"), ("TS", "TypeScript", "#3178c6", "#fff"),
            ("H5", "HTML5", "#e34f26", "#fff"), ("C3", "CSS3", "#1572b6", "#fff"),
            ("PHP", "PHP", "#777bb4", "#fff"), ("Py", "Python", "#3776ab", "#ffd43b"),
            ("Jv", "Java", "#ed8b00", "#fff"), ("C#", "C#", "#239120", "#fff"),
        ]),
        ("BACKEND & FRAMEWORKS", "#5eead4", [
            ("N", "Node.js", "#5fa04e", "#fff"), (".NET", "ASP.NET", "#512bd4", "#fff"),
            ("SB", "Spring Boot", "#6db33f", "#fff"), ("Lv", "Laravel", "#ff2d20", "#fff"),
            ("WP", "WordPress", "#21759b", "#fff"),
        ]),
        ("BASES DE DONNÉES", "#f472b6", [
            ("SQL", "SQL", "#4479a1", "#fff"), ("My", "MySQL", "#00758f", "#f29111"),
            ("DV", "Dataverse", "#0b8a6f", "#fff"), ("MSS", "SQL Server", "#cc2927", "#fff"),
            ("PG", "PostgreSQL", "#336791", "#fff"), ("Mo", "MongoDB", "#47a248", "#fff"),
        ]),
        ("OUTILS & POWER PLATFORM", "#fbbf24", [
            ("Git", "Git", "#f05032", "#fff"), ("GH", "GitHub", "#2b3137", "#fff"),
            ("Ans", "Ansible", "#ee0000", "#fff"), ("BI", "Power BI", "#f2c811", "#111"),
            ("PA", "Power Apps", "#742774", "#fff"), ("PAu", "Power Automate", "#0066ff", "#fff"),
            ("XL", "Excel", "#217346", "#fff"), ("UML", "UML", "#fabd14", "#111"),
            ("Ag", "Agile", "#0052cc", "#fff"),
        ]),
    ],
    "projects": [
        ("snake-genetic-ai", "Snake joué par une IA : réseau de neurones entraîné par algorithme génétique, vision 8×8.", "JavaScript", ["IA", "Neuroévolution"]),
        ("TaskFlow-Laravel", "Gestionnaire de tâches avec catégories, construit avec Laravel.", "Blade", ["Laravel", "CRUD"]),
        ("mediatheque-api", "API de gestion de médiathèque écrite en TypeScript.", "TypeScript", ["API REST", "Node.js"]),
        ("Lyon_Local_food", "Application web autour de l'alimentation locale à Lyon.", "JavaScript", ["Web", "Front-end"]),
    ],
    "sections": {
        "projets": ("Projets phares", "CLIQUEZ SUR UNE CARTE POUR L'OUVRIR"),
        "formations": ("Formations", "PARCOURS"),
        "contact": ("Me contacter", "RÉPONSE RAPIDE"),
    },
    "formations": [
        ("Développeur Full Stack — RNCP 38606 (niveau 6)", "IT Akademy", "En cours", "Alternance chez SNCF"),
        ("POEC Développeuse Cybersécurité", "EPSI Lyon", "2025", "Sécurité des applications et des systèmes"),
        ("DUT Développement Informatique", "ISTA — Maroc", "2012 – 2014", "Bases de la programmation et des bases de données"),
    ],
    "contacts": [
        ("linkedin", "LinkedIn", "Nihad Chliyah", "#0a66c2", "in"),
        ("github", "GitHub", "@nihadchliyah", "#9b7bff", "</>"),
    ],
    "quote": "La meilleure façon d'apprendre, c'est de faire.",
}

LANG_COLORS = {
    "JavaScript": "#f1e05a", "TypeScript": "#3178c6", "PHP": "#7c82d6", "HTML": "#e34c26",
    "CSS": "#663399", "Python": "#3572a5", "Java": "#b07219", "C#": "#178600",
    "Blade": "#f7523f", "Jinja": "#a52a22", "Shell": "#89e051", "Vue": "#41b883",
}
PALETTE = ["#9b7bff", "#5eead4", "#fbbf24", "#f472b6", "#60a5fa", "#fb923c", "#a3e635"]

BG = "#0e0f13"
BORDER = "#24262d"
MUTED = "#8b8f9a"
SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, Inter, Helvetica, Arial, sans-serif"
MONO = "'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"
W = 840

# --------------------------------------------------------------------------
# Données
# --------------------------------------------------------------------------
QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    repositories(ownerAffiliations: OWNER, first: 100, privacy: PUBLIC) {
      totalCount
      nodes {
        name isFork stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
    contributionsCollection {
      contributionCalendar {
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}"""


def fetch_live(token):
    body = json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql", data=body,
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "profile-cards"})
    with urllib.request.urlopen(req, timeout=30) as r:
        res = json.load(r)
    u = res["data"]["user"]
    langs = {}
    stars = 0
    for repo in u["repositories"]["nodes"]:
        stars += repo["stargazerCount"]
        if repo["isFork"] or repo["name"].lower() == LOGIN:
            continue
        for e in repo["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    cal = [[d["date"], d["contributionCount"]]
           for w in u["contributionsCollection"]["contributionCalendar"]["weeks"]
           for d in w["contributionDays"]]
    return {"login": LOGIN, "followers": u["followers"]["totalCount"],
            "public_repos": u["repositories"]["totalCount"], "stars": stars,
            "languages": langs, "calendar": cal, "snapshot": date.today().isoformat()}


def load_data():
    path = os.path.join(HERE, "data.json")
    token = os.environ.get("GH_TOKEN")
    if token:
        try:
            data = fetch_live(token)
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=1, ensure_ascii=False)
            print("Données récupérées en direct.")
            return data
        except Exception as exc:  # noqa: BLE001
            print(f"API indisponible ({exc}), utilisation de data.json")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def streaks(cal):
    longest = cur = 0
    best_end = None
    for d, c in cal:
        cur = cur + 1 if c > 0 else 0
        if cur > longest:
            longest, best_end = cur, d
    # série en cours (aujourd'hui sans contribution ne casse pas la série d'hier)
    current = 0
    days = cal[:]
    if days and days[-1][1] == 0:
        days = days[:-1]
    for d, c in reversed(days):
        if c > 0:
            current += 1
        else:
            break
    best_start = None
    if best_end:
        best_start = (date.fromisoformat(best_end) - timedelta(days=longest - 1)).isoformat()
    return longest, best_start, best_end, current


MOIS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]


def fr_date(iso, year=False):
    d = date.fromisoformat(iso)
    s = f"{d.day} {MOIS[d.month - 1]}"
    return s + (f" {d.year}" if year else "")


# --------------------------------------------------------------------------
# Outils SVG
# --------------------------------------------------------------------------
def svg(h, body, style="", w=W):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'fill="none" role="img">\n<style>{style}</style>\n'
            f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="16" fill="{BG}" stroke="{BORDER}"/>\n'
            f'{body}\n</svg>\n')


def t(x, y, s, size=14, fill="#e8e9ee", weight=400, family=SANS, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}" {extra}>{escape(s)}</text>')


def header(title, right):
    return (t(24, 38, title, 17, "#f2f3f7", 700) +
            t(W - 24, 38, right, 10, "#5c606b", 500, MONO, "end", 'letter-spacing="1.5"'))


def write(name, content):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(content)


# --------------------------------------------------------------------------
# 1. Bannière
# --------------------------------------------------------------------------
def hero(data, total):
    rnd = random.Random(7)
    cx, cy, H = 175, 160, 320
    parts = []
    for ring, (rmin, rmax, n, dur, rev) in enumerate([(38, 80, 70, 70, False), (80, 125, 90, 110, True), (125, 150, 45, 160, False)]):
        g = []
        for _ in range(n):
            a = rnd.random() * 2 * math.pi
            r = rnd.uniform(rmin, rmax)
            x, y = cx + r * math.cos(a), cy + r * math.sin(a)
            s = rnd.choice([2, 2.5, 3, 3.5, 4.5])
            col = rnd.choice(PALETTE + ["#e8e9ee", "#e8e9ee"])
            op = rnd.uniform(0.35, 0.95)
            tw = ""
            if rnd.random() < 0.25:
                d = rnd.uniform(2, 5)
                tw = f'<animate attributeName="opacity" values="{op:.2f};0.1;{op:.2f}" dur="{d:.1f}s" begin="{rnd.uniform(0, 4):.1f}s" repeatCount="indefinite"/>'
            g.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{s}" height="{s}" rx="0.6" fill="{col}" opacity="{op:.2f}">{tw}</rect>')
        frm, to = (360, 0) if rev else (0, 360)
        parts.append(f'<g>{"".join(g)}<animateTransform attributeName="transform" type="rotate" '
                     f'values="{frm} {cx} {cy};{to} {cx} {cy}" dur="{dur}s" repeatCount="indefinite"/></g>')
    # anneau lumineux
    ring = (f'<circle cx="{cx}" cy="{cy}" r="82" stroke="url(#ringGrad)" stroke-width="2.5" stroke-linecap="round" '
            f'stroke-dasharray="300 215" filter="url(#glow)"><animateTransform attributeName="transform" type="rotate" '
            f'values="0 {cx} {cy};360 {cx} {cy}" dur="9s" repeatCount="indefinite"/></circle>'
            f'<circle cx="{cx}" cy="{cy}" r="82" stroke="#ffffff" stroke-opacity="0.06"/>')
    # badges de technos en orbite
    orb = []
    for i, (lab, col) in enumerate([("JS", "#f7df1e"), ("PHP", "#777bb4"), ("C#", "#239120"), ("Py", "#3776ab"), ("SQL", "#4479a1")]):
        a = i * 2 * math.pi / 5
        x, y = cx + 138 * math.cos(a), cy + 138 * math.sin(a)
        fg = "#111" if col == "#f7df1e" else "#fff"
        orb.append(f'<g transform="translate({x:.1f} {y:.1f})"><g><circle r="13" fill="{col}" stroke="{BG}" stroke-width="3"/>'
                   + t(0, 3.5, lab, 9 if len(lab) < 3 else 8, fg, 700, SANS, "middle")
                   + f'<animateTransform attributeName="transform" type="rotate" values="0;-360" dur="40s" repeatCount="indefinite"/></g></g>')
    orbit = (f'<g>{"".join(orb)}<animateTransform attributeName="transform" type="rotate" '
             f'values="0 {cx} {cy};360 {cx} {cy}" dur="40s" repeatCount="indefinite"/></g>')
    glow_bg = f'<circle cx="{cx}" cy="{cy}" r="160" fill="url(#halo)"/>'
    center = (f'<circle cx="{cx}" cy="{cy}" r="30" fill="#15161c" stroke="#2c2f38"/>'
              + t(cx, cy + 6, "NC", 17, "url(#nameGrad)", 800, SANS, "middle"))

    # texte
    X = 345
    tx = [t(X, 70, "~/github $ whoami", 13, MUTED, 400, MONO),
          t(X, 116, CONFIG["name"], 42, "url(#nameGrad)", 800)]
    # machine à écrire
    size, cw = 17, 17 * 0.6
    seg, cycle = 5.0, 5.0 * len(CONFIG["taglines"])
    clips, lines, cur_vals, cur_keys = [], [], [], []
    for i, line in enumerate(CONFIG["taglines"]):
        wd = len(line) * cw
        s = i * seg
        keys = [0, s, s + 1.6, s + 3.8, s + 4.5, cycle]
        vals = [0, 0, wd, wd, 0, 0]
        if s == 0:
            keys, vals = keys[1:], vals[1:]
        kt = ";".join(f"{k / cycle:.4f}" for k in keys)
        clips.append(f'<clipPath id="tl{i}"><rect x="{X}" y="132" height="28" width="0">'
                     f'<animate attributeName="width" values="{";".join(f"{v:.1f}" for v in vals)}" keyTimes="{kt}" '
                     f'dur="{cycle}s" repeatCount="indefinite"/></rect></clipPath>')
        lines.append(t(X, 152, line, size, "#5eead4" if i % 2 else "#9b7bff", 600, MONO, extra=f'clip-path="url(#tl{i})"'))
        for k, v in zip([s, s + 1.6, s + 3.8, s + 4.5], [0, wd, wd, 0]):
            cur_keys.append(k)
            cur_vals.append(X + v + 2)
    cur_keys.append(cycle)
    cur_vals.append(X + 2)
    cursor = (f'<rect y="137" width="9" height="19" fill="#e8e9ee" x="{X + 2}">'
              f'<animate attributeName="x" values="{";".join(f"{v:.1f}" for v in cur_vals)}" '
              f'keyTimes="{";".join(f"{k / cycle:.4f}" for k in cur_keys)}" dur="{cycle}s" repeatCount="indefinite"/>'
              f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1s" repeatCount="indefinite"/></rect>')
    meta = []
    for j, (txt, col) in enumerate(CONFIG["meta"]):
        y = 186 + j * 22
        meta.append(f'<rect x="{X}" y="{y - 8}" width="7" height="7" rx="1.5" fill="{col}" transform="rotate(45 {X + 3.5} {y - 4.5})"/>'
                    + t(X + 16, y, txt, 12.5, "#c9ccd4", 500))
    stats = [(total, "contributions"), (data["public_repos"], "dépôts publics"),
             (len(data["languages"]), "langages"), (data["followers"], "followers")]
    st = [f'<line x1="{X}" y1="252" x2="{W - 30}" y2="252" stroke="{BORDER}"/>']
    for k, (v, lab) in enumerate(stats):
        x = X + k * 120
        st.append(f'<g class="fade" style="animation-delay:{0.3 + k * 0.15:.2f}s">'
                  + t(x, 285, str(v), 26, "#f2f3f7", 700) + t(x, 303, lab, 10.5, MUTED, 400, MONO) + '</g>')

    defs = (f'<defs><linearGradient id="nameGrad" x1="0" x2="1"><stop offset="0" stop-color="#ffffff"/>'
            f'<stop offset="0.55" stop-color="#d8ccff"/><stop offset="1" stop-color="#5eead4"/></linearGradient>'
            f'<linearGradient id="ringGrad" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="#9b7bff"/>'
            f'<stop offset="0.5" stop-color="#5eead4"/><stop offset="1" stop-color="#fbbf24"/></linearGradient>'
            f'<radialGradient id="halo"><stop offset="0" stop-color="#9b7bff" stop-opacity="0.22"/>'
            f'<stop offset="1" stop-color="#9b7bff" stop-opacity="0"/></radialGradient>'
            f'<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3" result="b"/>'
            f'<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>{"".join(clips)}</defs>')
    style = ".fade{opacity:0;animation:fi .8s ease forwards}@keyframes fi{to{opacity:1}}"
    body = defs + glow_bg + "".join(parts) + ring + orbit + center + "".join(tx) + "".join(lines) + cursor + "".join(meta) + "".join(st)
    write("hero.svg", svg(H, body, style))


# --------------------------------------------------------------------------
# 2. Discussion « À propos »
# --------------------------------------------------------------------------
def chat():
    msgs = CONFIG["chat"]
    step, gap, H = 1.6, 46, 96 + len(msgs) * 46 + 20
    cycle = len(msgs) * step + 6
    css = [f".m{{opacity:0;animation-duration:{cycle}s;animation-iteration-count:infinite}}"]
    out = []
    for i, (who, txt) in enumerate(msgs):
        y = 92 + i * gap
        start = i * step + (0.7 if who == "a" else 0)
        p0, p1 = start / cycle * 100, (start + 0.35) / cycle * 100
        pe = (cycle - 0.8) / cycle * 100
        css.append(f"@keyframes k{i}{{0%,{p0:.2f}%{{opacity:0;transform:translateY(8px)}}"
                   f"{p1:.2f}%,{pe:.2f}%{{opacity:1;transform:translateY(0)}}100%{{opacity:0}}}}"
                   f".m{i}{{animation-name:k{i}}}")
        wd = len(txt) * 7.1 + 28
        if who == "q":
            x, fill, col = 24, "#1d1f26", "#e8e9ee"
            bub = f'<rect x="{x}" y="{y}" width="{wd:.0f}" height="32" rx="10" fill="{fill}"/>'
            out.append(f'<g class="m m{i}">{bub}{t(x + 14, y + 21, txt, 13, col, 600)}</g>')
        else:
            x = W - 24 - wd
            bub = (f'<rect x="{x:.0f}" y="{y}" width="{wd:.0f}" height="32" rx="10" fill="url(#ans)"/>'
                   f'<path d="M{W - 36} {y + 26} L{W - 18} {y + 36} L{W - 30} {y + 22} Z" fill="#7c5cf0"/>')
            out.append(f'<g class="m m{i}">{bub}{t(x + 14, y + 21, txt, 13, "#ffffff", 600)}</g>')
            # indicateur de saisie
            ts, te = (start - 0.7) / cycle * 100, start / cycle * 100
            css.append(f"@keyframes d{i}{{0%,{ts:.2f}%{{opacity:0}}{ts + 0.5:.2f}%,{te - 0.3:.2f}%{{opacity:1}}{te:.2f}%,100%{{opacity:0}}}}"
                       f".d{i}{{opacity:0;animation:d{i} {cycle}s infinite}}")
            dots = "".join(f'<circle cx="{W - 58 + k * 10}" cy="{y + 16}" r="3" fill="#fff">'
                           f'<animate attributeName="cy" values="{y + 16};{y + 12};{y + 16}" dur="0.8s" begin="{k * 0.15}s" repeatCount="indefinite"/></circle>'
                           for k in range(3))
            out.append(f'<g class="d{i}"><rect x="{W - 72}" y="{y}" width="48" height="32" rx="16" fill="#7c5cf0"/>{dots}</g>')
    head = (f'<path d="M0.5 16.5a16 16 0 0 1 16-16h807a16 16 0 0 1 16 16V62H0.5Z" fill="#14151b"/>'
            f'<line x1="0" y1="62" x2="{W}" y2="62" stroke="{BORDER}"/>'
            f'<circle cx="44" cy="31" r="17" fill="url(#ans)"/>' + t(44, 36, "NC", 12, "#fff", 800, SANS, "middle") +
            f'<circle cx="57" cy="43" r="5" fill="#22c55e" stroke="#14151b" stroke-width="2"/>' +
            t(72, 28, CONFIG["name"], 14, "#f2f3f7", 700) +
            t(72, 45, "en ligne · répond en un commit", 11, "#4ade80", 400, MONO) +
            t(W - 24, 35, "À PROPOS", 10, "#5c606b", 500, MONO, "end", 'letter-spacing="1.5"'))
    defs = ('<defs><linearGradient id="ans" x1="0" x2="1"><stop offset="0" stop-color="#7c5cf0"/>'
            '<stop offset="1" stop-color="#9b7bff"/></linearGradient></defs>')
    write("chat.svg", svg(H, defs + head + "".join(out), "".join(css)))


# --------------------------------------------------------------------------
# 3. Tech stack en orbite
# --------------------------------------------------------------------------
def stack():
    rows = CONFIG["stack"]
    n_tools = sum(len(r[2]) for r in rows)
    H, out = 100 + len(rows) * 135, []
    for ri, (label, col, items) in enumerate(rows):
        cy = 130 + ri * 135
        rx, ry = 340, 30
        out.append(t(W / 2, cy - 50, label, 10, col, 700, MONO, "middle", 'letter-spacing="2"'))
        out.append(f'<ellipse cx="{W / 2}" cy="{cy}" rx="{rx}" ry="{ry}" stroke="#ffffff" stroke-opacity="0.07" stroke-dasharray="2 5"/>')
        out.append(f'<ellipse cx="{W / 2}" cy="{cy + 4}" rx="70" ry="7" fill="{col}" opacity="0.13"/>')
        path = f"M{W / 2 + rx} {cy} A{rx} {ry} 0 1 1 {W / 2 - rx} {cy} A{rx} {ry} 0 1 1 {W / 2 + rx} {cy}"
        dur = 34 + ri * 6
        for k, (short, name, bg, fg) in enumerate(items):
            off = -dur * k / len(items)
            fs = 11 if len(short) <= 2 else (9.5 if len(short) == 3 else 8.5)
            anim = f'dur="{dur}s" begin="{off:.2f}s" repeatCount="indefinite"'
            # effet de profondeur : grand et net devant, petit et estompé derrière
            out.append(f'<g><animateMotion {anim} path="{path}"/><g>'
                       f'<animateTransform attributeName="transform" type="scale" values="0.85;1.12;0.85;0.6;0.85" {anim}/>'
                       f'<animate attributeName="opacity" values="0.85;1;0.85;0.4;0.85" {anim}/>'
                       f'<circle r="19" fill="{bg}" stroke="#0e0f13" stroke-width="3"/>'
                       f'<circle r="19" fill="url(#shine)"/>'
                       + t(0, fs / 2.8, short, fs, fg, 800, SANS, "middle")
                       + f'<text x="0" y="34" font-family="{SANS}" font-size="9.5" font-weight="500" fill="#9ca0ab" '
                       f'text-anchor="middle" opacity="0.5">{escape(name)}<animate attributeName="opacity" '
                       f'values="0.5;1;0.5;0;0;0.5" keyTimes="0;0.25;0.45;0.55;0.95;1" {anim}/></text>'
                       + '</g></g>')
    defs = ('<defs><radialGradient id="shine" cx="0.35" cy="0.3" r="0.8"><stop offset="0" stop-color="#fff" stop-opacity="0.35"/>'
            '<stop offset="0.5" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.25"/></radialGradient></defs>')
    write("stack.svg", svg(H, defs + header("Tech Stack", f"{n_tools} OUTILS · TOUJOURS EN MOUVEMENT") + "".join(out)))


# --------------------------------------------------------------------------
# 4. Statistiques + langages
# --------------------------------------------------------------------------
def stats(data, total):
    H = 280
    out = [f'<line x1="{W / 2}" y1="20" x2="{W / 2}" y2="{H - 20}" stroke="{BORDER}"/>',
           t(24, 38, "Statistiques GitHub", 16, "#f2f3f7", 700),
           t(W / 2 + 24, 38, "Langages les plus utilisés", 16, "#f2f3f7", 700)]
    bars = [("Contributions", total, "#9b7bff"), ("Dépôts", data["public_repos"], "#5eead4"),
            ("Langages", len(data["languages"]), "#fbbf24"), ("Followers", data["followers"], "#f472b6"),
            ("Stars", data["stars"], "#60a5fa")]
    mx = max(v for _, v, _ in bars) or 1
    base, css = 232, []
    for i, (lab, v, col) in enumerate(bars):
        x = 40 + i * 72
        h = 8 + 140 * math.sqrt(v / mx)
        bw, dpt = 34, 9
        top = base - h
        g = (f'<rect x="{x}" y="{top:.1f}" width="{bw}" height="{h:.1f}" fill="{col}"/>'
             f'<path d="M{x} {top:.1f} l{dpt} -{dpt} h{bw} l-{dpt} {dpt} Z" fill="{col}" opacity="0.75"/>'
             f'<path d="M{x + bw} {top:.1f} l{dpt} -{dpt} V{base - dpt} l-{dpt} {dpt} Z" fill="#000" opacity="0.35"/>'
             f'<path d="M{x + bw} {top:.1f} l{dpt} -{dpt} V{base - dpt} l-{dpt} {dpt} Z" fill="{col}" opacity="0.45"/>')
        css.append(f".b{i}{{transform-origin:{x + bw / 2}px {base}px;transform:scaleY(0);animation:grow .9s cubic-bezier(.2,.8,.2,1) {0.15 * i:.2f}s forwards}}")
        out.append(f'<g class="b{i}">{g}</g>')
        out.append(f'<g class="fade" style="animation-delay:{0.6 + 0.15 * i:.2f}s">{t(x + bw / 2 + 4, top - 16, str(v), 13, "#f2f3f7", 700, SANS, "middle")}</g>')
        out.append(t(x + bw / 2, base + 20, lab, 9.5, MUTED, 500, MONO, "middle"))
    out.append(f'<line x1="30" y1="{base}" x2="{W / 2 - 30}" y2="{base}" stroke="#2c2f38"/>')

    # donut
    langs = sorted(data["languages"].items(), key=lambda kv: -kv[1])
    tot = sum(v for _, v in langs) or 1
    top6 = langs[:6]
    if len(langs) > 6:
        top6.append(("Autres", sum(v for _, v in langs[6:])))
    cx, cy, r = W / 2 + 120, 152, 62
    C = 2 * math.pi * r
    acc = 0.0
    for i, (name, v) in enumerate(top6):
        frac = v / tot
        col = LANG_COLORS.get(name, PALETTE[i % len(PALETTE)])
        seg = max(frac * C - 2, 0.5)
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke="{col}" stroke-width="22" '
                   f'stroke-dasharray="0 {C:.1f}" stroke-dashoffset="{-acc:.1f}" transform="rotate(-90 {cx} {cy})">'
                   f'<animate attributeName="stroke-dasharray" from="0 {C:.1f}" to="{seg:.1f} {C:.1f}" dur="0.6s" '
                   f'begin="{0.2 + 0.15 * i:.2f}s" fill="freeze"/></circle>')
        acc += frac * C
        ly = 82 + i * 24
        lx = W / 2 + 220
        out.append(f'<g class="fade" style="animation-delay:{0.3 + 0.12 * i:.2f}s"><rect x="{lx}" y="{ly - 9}" width="10" height="10" rx="2.5" fill="{col}"/>'
                   + t(lx + 18, ly, name, 12.5, "#e8e9ee", 600) + t(W - 28, ly, f"{frac * 100:.1f} %", 11.5, MUTED, 500, MONO, "end") + "</g>")
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{r - 11}" fill="none" stroke="#000" stroke-opacity="0.25"/>')
    out.append(t(cx, cy - 2, str(len(langs)), 24, "#f2f3f7", 800, SANS, "middle"))
    out.append(t(cx, cy + 15, "langages", 10, MUTED, 500, MONO, "middle"))
    style = ("@keyframes grow{to{transform:scaleY(1)}}.fade{opacity:0;animation:fi .6s ease forwards}"
             "@keyframes fi{to{opacity:1}}" + "".join(css))
    write("stats.svg", svg(H, "".join(out), style))


# --------------------------------------------------------------------------
# 5. Résumé des contributions
# --------------------------------------------------------------------------
def streak_card(data, total):
    cal = data["calendar"]
    longest, s0, s1, current = streaks(cal)
    active = sum(1 for _, c in cal if c > 0)
    H, cw = 170, W / 3
    out = [f'<line x1="{cw}" y1="30" x2="{cw}" y2="{H - 30}" stroke="{BORDER}"/>',
           f'<line x1="{2 * cw}" y1="30" x2="{2 * cw}" y2="{H - 30}" stroke="{BORDER}"/>']
    period = f"{fr_date(cal[0][0], True)} – aujourd'hui"
    out += [t(cw / 2, 82, str(total), 38, "#f2f3f7", 800, SANS, "middle"),
            t(cw / 2, 108, "Contributions totales", 13, "#e8e9ee", 700, SANS, "middle"),
            t(cw / 2, 128, period, 10.5, "#5c606b", 400, MONO, "middle")]
    # anneau central
    cx, cy, r = W / 2, 70, 34
    C = 2 * math.pi * r
    frac = min(active / max(len(cal), 1) * 4, 1)  # remplissage visuel
    if current > 0:
        mid_val, mid_lab, mid_sub = current, "Série en cours", "jours d'affilée"
    else:
        mid_val, mid_lab, mid_sub = active, "Jours actifs", "sur les 12 derniers mois"
    out += [f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke="#23252d" stroke-width="6"/>',
            f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke="url(#sg)" stroke-width="6" stroke-linecap="round" '
            f'stroke-dasharray="0 {C:.1f}" transform="rotate(-90 {cx} {cy})"><animate attributeName="stroke-dasharray" '
            f'from="0 {C:.1f}" to="{frac * C:.1f} {C:.1f}" dur="1.2s" begin="0.2s" fill="freeze"/></circle>',
            t(cx, cy + 9, str(mid_val), 26, "#f2f3f7", 800, SANS, "middle"),
            t(cx, 128, mid_lab, 13, "#9b7bff", 700, SANS, "middle"),
            t(cx, 146, mid_sub, 10.5, "#5c606b", 400, MONO, "middle")]
    sub = f"{fr_date(s0)} – {fr_date(s1)}" if s0 else "—"
    out += [t(2.5 * cw, 82, str(longest), 38, "#f2f3f7", 800, SANS, "middle"),
            t(2.5 * cw, 108, "Plus longue série", 13, "#e8e9ee", 700, SANS, "middle"),
            t(2.5 * cw, 128, f"{'jour' if longest == 1 else 'jours'} · {sub}", 10.5, "#5c606b", 400, MONO, "middle")]
    defs = ('<defs><linearGradient id="sg" x1="0" x2="1"><stop offset="0" stop-color="#9b7bff"/>'
            '<stop offset="1" stop-color="#5eead4"/></linearGradient></defs>')
    write("streak.svg", svg(H, defs + "".join(out)))


# --------------------------------------------------------------------------
# 6. Calendrier de contributions animé
# --------------------------------------------------------------------------
def heatmap(data, total):
    cal = data["calendar"]
    first = date.fromisoformat(cal[0][0])
    pad = (first.weekday() + 1) % 7  # semaine qui commence le dimanche
    cells = [(None, 0)] * pad + [(date.fromisoformat(d), c) for d, c in cal]
    weeks = math.ceil(len(cells) / 7)
    nz = sorted(c for _, c in cal if c > 0) or [1]
    q = [nz[int(len(nz) * p)] for p in (0.25, 0.5, 0.75)]
    shades = ["#1a1c23", "#3b2f6e", "#5b45b0", "#8b6ff0", "#5eead4"]
    size, gapc = 11, 3
    x0, y0 = 54, 78
    H = y0 + 7 * (size + gapc) + 58
    out, css = [], []
    cycle = 9
    for w in range(weeks):
        delay = w * 0.06
        col_cells = []
        for dd in range(7):
            idx = w * 7 + dd
            if idx >= len(cells) or cells[idx][0] is None:
                continue
            d, c = cells[idx]
            lvl = 0 if c == 0 else 1 + sum(c > v for v in q)
            col_cells.append(f'<rect x="{x0 + w * (size + gapc)}" y="{y0 + dd * (size + gapc)}" width="{size}" height="{size}" rx="2.5" fill="{shades[lvl]}"/>')
            if d.day == 1 or (w == 0 and dd == pad):
                pass
        out.append(f'<g class="c" style="animation-delay:{delay:.2f}s">{"".join(col_cells)}</g>')
    # mois
    seen = set()
    for idx, (d, _) in enumerate(cells):
        if d is None:
            continue
        key = (d.year, d.month)
        if key not in seen and d.day <= 7:
            seen.add(key)
            w = idx // 7
            out.append(t(x0 + w * (size + gapc), y0 - 10, MOIS[d.month - 1], 10, MUTED, 500, MONO))
    for dd, lab in [(1, "lun"), (3, "mer"), (5, "ven")]:
        out.append(t(x0 - 8, y0 + dd * (size + gapc) + 9, lab, 9.5, "#5c606b", 400, MONO, "end"))
    # barre de balayage
    gw = weeks * (size + gapc)
    out.append(f'<rect y="{y0 - 4}" width="26" height="{7 * (size + gapc) + 4}" fill="url(#scan)" x="{x0 - 26}">'
               f'<animate attributeName="x" values="{x0 - 26};{x0 + gw};{x0 + gw}" keyTimes="0;0.75;1" dur="{cycle}s" repeatCount="indefinite"/></rect>')
    # légende
    ly = H - 24
    out.append(t(x0, ly + 9, "chaque case = un jour, le calendrier se remplit semaine après semaine", 10, "#5c606b", 400, MONO))
    lx = W - 28 - 5 * 15 - 60
    out.append(t(lx - 6, ly + 9, "Moins", 10, MUTED, 400, MONO, "end"))
    for i, s in enumerate(shades):
        out.append(f'<rect x="{lx + i * 15}" y="{ly}" width="11" height="11" rx="2.5" fill="{s}"/>')
    out.append(t(lx + 5 * 15 + 4, ly + 9, "Plus", 10, MUTED, 400, MONO))
    defs = ('<defs><linearGradient id="scan" x1="0" x2="1"><stop offset="0" stop-color="#9b7bff" stop-opacity="0"/>'
            '<stop offset="1" stop-color="#9b7bff" stop-opacity="0.35"/></linearGradient></defs>')
    style = (".c{opacity:0;animation:pop .35s ease-out forwards}"
             "@keyframes pop{from{opacity:0;transform:translateY(-6px)}to{opacity:1;transform:translateY(0)}}")
    write("contributions.svg", svg(H, defs + header(f"{total} contributions sur les 12 derniers mois", "CALENDRIER DES CONTRIBUTIONS") + "".join(out), style))


# --------------------------------------------------------------------------
# 7. Cartes projets
# --------------------------------------------------------------------------
def wrap(s, n):
    words, lines, cur = s.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > n:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    return lines


def projects():
    pw, H = 410, 150
    for i, (name, desc, lang, tags) in enumerate(CONFIG["projects"]):
        col = PALETTE[i % len(PALETTE)]
        out = [f'<rect x="1" y="1" width="{pw - 2}" height="4" rx="2" fill="{col}" opacity="0.9"/>',
               f'<path d="M24 30h9l3 3h12v13H24z" fill="none" stroke="{col}" stroke-width="1.6" stroke-linejoin="round"/>',
               t(58, 44, name, 15.5, "#f2f3f7", 700)]
        for j, line in enumerate(wrap(desc, 52)[:2]):
            out.append(t(24, 74 + j * 18, line, 12, "#aeb2bc", 400))
        lc = LANG_COLORS.get(lang, col)
        out.append(f'<circle cx="30" cy="{H - 26}" r="5" fill="{lc}"/>' + t(42, H - 22, lang, 11, MUTED, 500, MONO))
        tx = pw - 24
        for tag in reversed(tags):
            tw = len(tag) * 6.4 + 18
            tx -= tw
            out.append(f'<rect x="{tx:.0f}" y="{H - 38}" width="{tw:.0f}" height="22" rx="11" fill="{col}" fill-opacity="0.12" stroke="{col}" stroke-opacity="0.35"/>'
                       + t(tx + tw / 2, H - 23, tag, 10.5, col, 600, SANS, "middle"))
            tx -= 6
        # reflet qui traverse la carte
        out.append(f'<rect y="0" width="60" height="{H}" fill="url(#sh)" x="-80" transform="skewX(-20)">'
                   f'<animate attributeName="x" values="-80;{pw + 80};{pw + 80}" keyTimes="0;0.35;1" dur="6s" begin="{i * 0.8}s" repeatCount="indefinite"/></rect>')
        defs = ('<defs><linearGradient id="sh" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
                '<stop offset="0.5" stop-color="#fff" stop-opacity="0.06"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
                f'<clipPath id="cp"><rect width="{pw}" height="{H}" rx="16"/></clipPath></defs>')
        body = defs + f'<g clip-path="url(#cp)">{"".join(out)}</g>'
        write(f"project-{name}.svg", svg(H, body, w=pw))


# --------------------------------------------------------------------------
# 8. Titres de section, formations, contacts, citation
# --------------------------------------------------------------------------
def sections():
    H = 64
    for key, (title, right) in CONFIG["sections"].items():
        body = (f'<rect x="24" y="22" width="4" height="20" rx="2" fill="url(#sg)"/>'
                + t(40, 39, title, 19, "#f2f3f7", 800)
                + t(W - 24, 37, right, 10, "#5c606b", 500, MONO, "end", 'letter-spacing="1.5"')
                + f'<rect x="0" y="{H - 2}" width="140" height="2" fill="url(#line)">'
                f'<animate attributeName="x" values="-140;{W};{W}" keyTimes="0;0.6;1" dur="5s" repeatCount="indefinite"/></rect>')
        defs = ('<defs><linearGradient id="sg" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#9b7bff"/>'
                '<stop offset="1" stop-color="#5eead4"/></linearGradient>'
                '<linearGradient id="line" x1="0" x2="1"><stop offset="0" stop-color="#9b7bff" stop-opacity="0"/>'
                '<stop offset="0.5" stop-color="#9b7bff"/><stop offset="1" stop-color="#5eead4" stop-opacity="0"/></linearGradient>'
                f'<clipPath id="cp"><rect width="{W}" height="{H}" rx="16"/></clipPath></defs>')
        write(f"section-{key}.svg", svg(H, defs + f'<g clip-path="url(#cp)">{body}</g>'))


def formations():
    items = CONFIG["formations"]
    step, top = 88, 22
    H = top + len(items) * step + 10
    out, css = [], []
    lx = 70
    out.append(f'<line x1="{lx}" y1="{top + 24}" x2="{lx}" y2="{top + (len(items) - 1) * step + 24}" stroke="#2c2f38" stroke-width="2"/>')
    out.append(f'<line x1="{lx}" y1="{top + 24}" x2="{lx}" y2="{top + 24}" stroke="url(#tl)" stroke-width="2">'
               f'<animate attributeName="y2" from="{top + 24}" to="{top + (len(items) - 1) * step + 24}" dur="1.4s" begin="0.2s" fill="freeze"/></line>')
    for i, (title, school, year, detail) in enumerate(items):
        y = top + i * step
        col = PALETTE[i % len(PALETTE)]
        live = year.lower().startswith("en cours")
        pulse = (f'<circle cx="{lx}" cy="{y + 24}" r="7" fill="none" stroke="{col}"><animate attributeName="r" values="7;16" dur="1.8s" repeatCount="indefinite"/>'
                 f'<animate attributeName="opacity" values="0.8;0" dur="1.8s" repeatCount="indefinite"/></circle>') if live else ""
        card_x = 100
        yw = len(year) * 7.2 + 24
        out.append(f'<g class="f" style="animation-delay:{0.25 + i * 0.35:.2f}s">'
                   f'{pulse}<circle cx="{lx}" cy="{y + 24}" r="7" fill="{BG}" stroke="{col}" stroke-width="3"/>'
                   f'<rect x="{card_x}" y="{y}" width="{W - card_x - 24}" height="70" rx="12" fill="#15161c" stroke="{BORDER}"/>'
                   f'<rect x="{card_x}" y="{y + 14}" width="3" height="42" rx="1.5" fill="{col}"/>'
                   + t(card_x + 20, y + 28, title, 14.5, "#f2f3f7", 700)
                   + t(card_x + 20, y + 50, f"{school}  ·  {detail}", 12, "#aeb2bc", 400)
                   + f'<rect x="{W - 44 - yw:.0f}" y="{y + 14}" width="{yw:.0f}" height="24" rx="12" fill="{col}" fill-opacity="0.14" stroke="{col}" stroke-opacity="0.4"/>'
                   + t(W - 44 - yw / 2, y + 30, year, 11.5, col, 700, MONO, "middle")
                   + "</g>")
    defs = ('<defs><linearGradient id="tl" x1="0" x2="0" y1="0" y2="1" gradientUnits="userSpaceOnUse">'
            '<stop offset="0" stop-color="#9b7bff"/><stop offset="1" stop-color="#5eead4"/></linearGradient></defs>')
    style = (".f{opacity:0;animation:fi .6s ease forwards}"
             "@keyframes fi{from{opacity:0;transform:translateX(12px)}to{opacity:1;transform:translateX(0)}}")
    write("formations.svg", svg(H, defs + "".join(out), style))


def contacts():
    pw, H = 410, 84
    for i, (key, label, handle, col, glyph) in enumerate(CONFIG["contacts"]):
        out = [f'<rect x="20" y="18" width="48" height="48" rx="12" fill="{col}"/>',
               t(44, 49, glyph, 18 if len(glyph) < 3 else 14, "#ffffff", 800, SANS if len(glyph) < 3 else MONO, "middle"),
               t(84, 38, label, 15.5, "#f2f3f7", 700),
               t(84, 58, handle, 12, "#aeb2bc", 400, MONO),
               f'<g><circle cx="{pw - 42}" cy="42" r="16" fill="{col}" fill-opacity="0.15" stroke="{col}" stroke-opacity="0.5"/>'
               f'<path d="M{pw - 48} 42h12m-5-5 5 5-5 5" stroke="{col}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
               f'<animateTransform attributeName="transform" type="translate" values="0 0;3 0;0 0" dur="1.6s" repeatCount="indefinite"/></path></g>',
               f'<rect y="0" width="60" height="{H}" fill="url(#sh)" x="-80" transform="skewX(-20)">'
               f'<animate attributeName="x" values="-80;{pw + 80};{pw + 80}" keyTimes="0;0.35;1" dur="5s" begin="{i * 0.9}s" repeatCount="indefinite"/></rect>']
        defs = ('<defs><linearGradient id="sh" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
                '<stop offset="0.5" stop-color="#fff" stop-opacity="0.07"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
                f'<clipPath id="cp"><rect width="{pw}" height="{H}" rx="16"/></clipPath></defs>')
        write(f"contact-{key}.svg", svg(H, defs + f'<g clip-path="url(#cp)">{"".join(out)}</g>', w=pw))


def footer():
    H = 130
    q = "« " + CONFIG["quote"] + " »"
    wd = len(q) * 9.6
    x0 = (W - wd) / 2
    out = [t(W / 2, 34, "~/github $ echo $DEVISE", 11, "#5c606b", 400, MONO, "middle"),
           f'<clipPath id="qc"><rect x="{x0:.0f}" y="44" height="34" width="0">'
           f'<animate attributeName="width" values="0;{wd + 10:.0f};{wd + 10:.0f}" keyTimes="0;0.35;1" dur="8s" repeatCount="indefinite"/></rect></clipPath>',
           t(W / 2, 68, q, 16, "url(#qg)", 600, MONO, "middle", 'clip-path="url(#qc)"'),
           f'<line x1="{W / 2 - 60}" y1="92" x2="{W / 2 + 60}" y2="92" stroke="{BORDER}"/>',
           t(W / 2, 114, "Merci de votre visite · " + CONFIG["name"], 11.5, MUTED, 500, SANS, "middle")]
    defs = ('<defs><linearGradient id="qg" x1="0" x2="1"><stop offset="0" stop-color="#d8ccff"/>'
            '<stop offset="1" stop-color="#5eead4"/></linearGradient></defs>')
    write("footer.svg", svg(H, defs + "".join(out)))


def main():
    os.makedirs(OUT, exist_ok=True)
    data = load_data()
    total = sum(c for _, c in data["calendar"])
    hero(data, total)
    chat()
    stack()
    stats(data, total)
    streak_card(data, total)
    heatmap(data, total)
    projects()
    sections()
    formations()
    contacts()
    footer()
    print("Cartes générées dans", OUT)


if __name__ == "__main__":
    main()
