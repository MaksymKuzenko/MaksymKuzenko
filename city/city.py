"""Draws my last year on GitHub as a city at night: every day is a building, and busy days are higher.

    GITHUB_TOKEN=... python city/city.py <user> assets/city.svg site/index.html

The first file is the picture for the profile, the second one is a page where each building shows its day.

A job runs it once a day (.github/workflows/city.yml). It needs only Python. The same data gives the same picture.
The idea of the city is by George Kobaidze: https://github.com/georgekobaidze
The letters are outlines of the free fonts Barlow, Tilt Neon and Mr Dafoe (SIL Open Font License), in glyphs.json,
because a picture on GitHub can't load a font.
"""

from __future__ import annotations

import datetime
import itertools
import json
import math
import os
import random
import re
import sys
import urllib.request
from pathlib import Path

WIDTH, HEIGHT, HORIZON = 1000, 404, 200
Point = tuple[float, float]
Box = tuple[float, float, float, float]  # left, top, right, bottom

PINK, BLUE, GREEN, RED, VIOLET, AQUA, ROSE = range(7)
NEON = ("#ff4fd8", "#35c8ff", "#3dffa2", "#ff4a5e", "#b78bff", "#2de2e6", "#ff86b8")
ROOFS = ("#0f5c8f", "#0a8fd0", "#00c2ff", "#7df3ff")
MAIN_SIGN = (("QA IS NOT DEAD",), PINK, "tube", 14)
# Three signs are on at a time: one on the left, one in the middle, one on the right. Then the next three.
# Each week every sign goes on to its next words and all colors move on by one. The lists have different lengths,
# so the same mix comes back only after a long time.
FIRST_WEEK = datetime.date(2026, 12, 27)
TURNS = (
    (
        (("Trust issues", "Question authority", "Volunteered"), BLUE, "script", 13),
        (("PROVE IT", "TEST THEM"), GREEN, "tube", 9.5),
        (("200 OK", "COMMITTED", "REPRODUCED"), RED, "tube", 9.5),
    ),
    (
        (("FLAKY", "DEBUG", "HONEST"), RED, "tall", 9),
        (("Own it", "Helping", "Find the bug", "Write tests"), VIOLET, "script", 14),
        (("SHIPPED", "FIXED", "TESTED", "REVIEWED"), BLUE, "tube", 9.5),
    ),
    (
        (("Punk rock", "Chase the bugs", "Remove the fix"), VIOLET, "script", 14),
        (("OPEN SOURCE", "FIND THE GAPS"), BLUE, "tube", 9),
        (("STILL ALIVE", "RECURSIVE", "IN PROGRESS"), GREEN, "tube", 9.5),
    ),
)
# The cars fly behind the city, along the same grid, and higher than its highest tower: never over or between buildings.
# model, main color, row of the grid (-1 is the first one behind the city), height, seconds for one flight,
# start (0 to 1), direction. Cars in one lane have the same speed and direction, so no two cars ever touch.
CARS = (
    ("spinner", "#33507f", -5, 177, 30, 0.42, 1),
    ("spinner", "#5a3a86", -4, 173, 33, 0.38, -1),
    ("spinner", "#27666f", -4, 173, 33, 0.88, -1),
    ("delorean", "#c3ccd8", -3, 169, 85, 0, 1),
    ("cab", "#3b6d8c", -4, 145, 27, 0.20, 1),
    ("spinner", "#33507f", -3, 141, 36, 0.66, -1),
    ("cab", "#8c4168", -2, 136, 39, 0.10, 1),
    ("cab", "#5c5596", -2, 136, 39, 0.58, 1),
)
HAZE, FAR = "#2a2a58", 0.48  # the cars are mixed with this color, so that they don't take the eye from the city
RARE, FIRST = "delorean", 9  # comes once in its 85 seconds, for the first time after 9, and crosses in 17
FLIGHT = (-11, 62)  # the weeks where a flight starts and ends, both outside of the picture
# Each part of a car is its outline from the back to the front, seen from the side: (length, height, half of the width).
# The part gets a top along this outline and the side that we see. The colors of the top go from the back to the front.
GLASS, DARK, NIGHT = "#8fd3ea", "#141b33", "#0a0f22"
CAR_PARTS = {
    "spinner": (  # low nose, big glass bubble, heavy tail
        (((-0.85, 1), (-0.88, 3.4), (-0.5, 5), (0.1, 4.4), (0.86, 1.9), (0.9, 0.9), (0.6, 0), (-0.65, 0)), 0.29, 0.21),
        (((-0.5, 4.8), (-0.24, 7.6), (0.1, 7.4), (0.62, 2.9)), 0.23, 0.15),
    ),
    "cab": (  # a box on a box
        (((-0.88, 0.6), (-0.9, 4), (-0.5, 4.5), (0.42, 4.4), (0.86, 3.7), (0.9, 0.6), (0.7, 0), (-0.7, 0)), 0.29, 0.28),
        (((-0.6, 4.4), (-0.46, 8), (0.14, 8), (0.42, 4.3)), 0.26, 0.2),
    ),
    "delorean": (  # a wedge
        (((-0.9, 1), (-0.92, 3.9), (-0.4, 4.5), (0.3, 3.9), (0.9, 2.2), (0.92, 0.9), (0.7, 0), (-0.7, 0)), 0.29, 0.28),
        (((-0.78, 4), (-0.2, 6.8), (0.06, 6.8), (0.56, 3.4)), 0.25, 0.18),
    ),
}
MOON = (168, 88, 56)  # x, y, radius
STYLE = """
.s{animation:s 4s ease-in-out infinite}@keyframes s{50%{opacity:.12}}
.f{animation:f 6s steps(1) infinite}@keyframes f{40%{opacity:.1}46%{opacity:1}52%{opacity:.1}70%{opacity:1}}
.n{animation:n 7s steps(1) infinite}
@keyframes n{0%{opacity:1}61%{opacity:.25}63%{opacity:1}66%{opacity:.35}67%{opacity:1}}
.t{opacity:0;animation:t 15s steps(1) infinite}.t0{opacity:1}.t1{animation-delay:5s}.t2{animation-delay:10s}
@keyframes t{0%{opacity:1}1%{opacity:.2}2%{opacity:1}3%{opacity:.4}4%{opacity:1}32%{opacity:.3}33%{opacity:0}}
.c{animation:c linear infinite}
@keyframes c{from{transform:translate(var(--a))}to{transform:translate(var(--b))}}
.b{animation-name:b}@keyframes b{from{transform:translate(var(--a))}20%,to{transform:translate(var(--b))}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""


def calendar(user: str, token: str) -> list[list[dict]]:
    """The last 53 weeks. Each day has date, weekday (0 = Sunday) and contributionCount."""
    query = (
        "query($user:String!){user(login:$user){contributionsCollection{contributionCalendar"
        "{weeks{contributionDays{date weekday contributionCount}}}}}}"
    )
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"user": user}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        answer = json.load(response)
    if answer.get("errors"):
        raise SystemExit(f"GitHub answered with an error: {answer['errors']}")
    weeks = answer["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [week["contributionDays"] for week in weeks]


def ground(week: float, day: float, height: float = 0) -> Point:
    return 92 + week * 16.6 - day * 9.5, 206 + week * 2.1 + day * 8.6 - height


def area(*points: Point) -> str:
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points) + "z"


def width(font: dict, text: str, px: float, space: float) -> float:
    return sum(font[char][0] * px / 1000 + space for char in text) - space


def letters(font: dict, text: str, x: float, y: float, px: float, space: float) -> str:
    out = []
    for char in text:
        if char != " ":
            out.append(
                f'<path transform="translate({x:.1f} {y:.1f}) scale({px / 1000:.4f} -{px / 1000:.4f})" '
                f'd="{font[char][1]}"/>'
            )
        x += font[char][0] * px / 1000 + space
    return "".join(out)


def week_of(date: str) -> int:
    """The number of the week for the words on the signs. A new one starts on Sunday."""
    return (datetime.date.fromisoformat(date) - FIRST_WEEK).days // 7


def tower(day: dict, week: int, busiest: int) -> tuple[str, Point]:
    """One building, and the middle of its roof."""
    chance, level = random.Random(day["date"]), math.sqrt(day["contributionCount"] / busiest)
    height, row = 6 + 122 * level, day["weekday"]

    def at(a: float, b: float, h: float = 0) -> Point:
        return ground(week + a, row + b, h)

    near, far = 0.84, 0.16  # the tile of the day shows around the building
    front = area(at(far, near), at(near, near), at(near, near, height), at(far, near, height))
    side = area(at(near, near), at(near, far), at(near, far, height), at(near, near, height))
    roof = area(at(far, far, height), at(near, far, height), at(near, near, height), at(far, near, height))
    out = (
        f'<g stroke="#070b1a" stroke-width=".6"><path d="{front}" fill="url(#fr)"/><path d="{side}" fill="url(#sd)"/>'
        f'<path d="{roof}" fill="{ROOFS[min(3, int(4 * level))]}"/></g>'
    )
    steady = flicker = ""
    for floor in range(int((height - 6) // 6.5)):
        h = 4 + floor * 6.5
        for a in (0.245, 0.44, 0.635):
            if chance.random() < 0.45:
                window = area(at(a, near, h), at(a + 0.12, near, h), at(a + 0.12, near, h + 3.2), at(a, near, h + 3.2))
                if chance.random() < 0.07:
                    flicker += window
                else:
                    steady += window
    if steady:
        out += f'<path d="{steady}" fill="#ff5fd2"/>'
    if flicker:
        out += f'<path class="f" style="animation-delay:-{chance.uniform(0, 6):.1f}s" d="{flicker}" fill="#ff5fd2"/>'
    return out, at(0.5, 0.5, height)


def sign(font: dict, name: str, words: tuple, roof: Point, week: int = 0) -> tuple[str, Box]:
    """One neon sign on a roof, and the space it takes."""
    texts, color, kind, px = words
    text, color = texts[week % len(texts)], NEON[(color + week) % len(NEON)]
    glyphs = font["script" if kind == "script" else "tube"]
    x, y = roof
    if kind == "tall":  # one letter below the other
        line, wide = px * 0.98, px + 4
        high = line * len(text) + 5
        top = y - high - 4
        drawn = "".join(
            letters(glyphs, char, x - glyphs[char][0] * px / 2000, top + 2 + line * (at + 0.86), px, 0)
            for at, char in enumerate(text)
        )
        legs = f"M{x:.1f} {y:.1f}v-4"
    else:
        space = 0 if kind == "script" else px * 0.09
        long = width(glyphs, text, px, space)
        wide, high = long + px * 0.9, px * 1.35
        x = min(max(x, wide / 2 + 12), WIDTH - 12 - wide / 2)
        top = y - high - 6
        drop = 0.27 if kind == "script" else 0.36
        drawn = letters(glyphs, text, x - long / 2, top + high / 2 + px * drop, px, space)
        legs = f"M{roof[0] - 6:.1f} {y:.1f}v-6M{roof[0] + 6:.1f} {y:.1f}v-6"
    frame = back = ""
    if kind != "script":
        shape = f'x="{x - wide / 2:.1f}" y="{top:.1f}" width="{wide:.1f}" height="{high:.1f}" rx="2.6"'
        back = f'<rect {shape} fill="#0a0d22" fill-opacity=".85"/>'
        frame = f'<rect {shape} fill="none" stroke="{color}"/>'
    svg = (
        f'<path d="{legs}" stroke="#35507c"/>{back}<g id="{name}" fill="{color}">{drawn}{frame}</g>'
        f'<use href="#{name}" filter="url(#h)" opacity=".9"/><use href="#{name}"/>'
        f'<g fill="#fff" opacity=".45">{drawn}</g>'
    )
    return svg, (x - wide / 2, top, x + wide / 2, y)


def signs(font: dict, towers: list[tuple[int, str, Point]], week: int = 0) -> tuple[str, list[list[Box]]]:
    """The main sign goes on the highest tower near the middle. The small ones go on the highest towers on the left,
    in the middle and on the right, never next to a tower that had one. A sign without a good place stays away."""

    def meet(a: Box, b: Box) -> bool:
        return a[0] < b[2] + 12 and b[0] < a[2] + 12 and a[1] < b[3] + 12 and b[1] < a[3] + 12

    towers = sorted(towers, key=lambda one: (-one[0], one[1]))  # the highest first
    third = WIDTH / 3
    central = [one for one in towers if third <= one[2][0] < 2 * third] or towers
    if not central:
        return "", []
    svg, main_box = sign(font, "s", MAIN_SIGN, central[0][2], week)
    out, boxes, used = [f'<g class="n">{svg}</g>'], [], [central[0][2][0]]
    for turn, words in enumerate(TURNS):
        group, taken = [], [main_box]
        for side, one in enumerate(words):
            for _, _, roof in towers:
                if not side * third <= roof[0] < (side + 1) * third or any(abs(roof[0] - x) < 25 for x in used):
                    continue
                svg, box = sign(font, f"s{turn}{side}", one, roof, week)
                if not any(meet(box, other) for other in taken):
                    group.append(svg)
                    taken.append(box)
                    used.append(roof[0])
                    break
        out.append(f'<g class="t t{turn}">{"".join(group)}</g>')
        boxes.append(taken)
    return "".join(out), boxes


def pale(svg: str) -> str:
    """All colors of the drawing, mixed with the color of the night, as if it were far away in the haze."""

    def mix(found: re.Match) -> str:
        pairs = zip(bytes.fromhex(found[1]), bytes.fromhex(HAZE[1:]), strict=True)
        return "#" + "".join(f"{round(own * (1 - FAR) + night * FAR):02x}" for own, night in pairs)

    return re.sub(r"#([0-9a-f]{6})", mix, svg)


def car(model: str, color: str, row: int, height: float, flight: float, start: float, way: int) -> str:
    """A flying car made of flat faces on the same grid as the buildings. It is drawn where its flight starts in the
    still picture; the animation moves it along the weeks."""
    here = FLIGHT[0] + start * (FLIGHT[1] - FLIGHT[0])

    def at(a: float, h: float, b: float) -> Point:
        return ground(here + a * way * 0.95, row + b, height + h)

    def face(fill: str, *points: Point) -> str:
        return f'<path d="{area(*points)}" fill="{fill}"/>'

    def part(outline: tuple, wide: float, narrow: float, side: str, tops: tuple[str, ...]) -> str:
        """The body gets narrower to the front, the cabin to the top."""
        low, high = min(h for _, h in outline), max(h for _, h in outline)
        cabin = len(outline) == 4
        half = {
            (a, h): wide - (wide - narrow) * ((h - low) / (high - low) if cabin else max(a, 0) / 0.9)
            for a, h in outline
        }
        faces = []
        for ((a, h), (a2, h2)), fill in zip(itertools.pairwise(outline), tops, strict=False):
            # seen from above and from the right: a face that looks to the left and down stays hidden
            if (a2 - a) * 9.8 - (h2 - h) * 0.57 * way > 0:
                b, b2 = half[a, h], half[a2, h2]
                faces.append((a * way, face(fill, at(a, h, -b), at(a2, h2, -b2), at(a2, h2, b2), at(a, h, b))))
        faces.sort()
        return "".join(one for _, one in faces) + face(side, *(at(a, h, half[a, h]) for a, h in outline))

    def line(points: tuple, b: float, stroke: str, size: float, more: str = "") -> str:
        way_there = "L".join("{:.1f} {:.1f}".format(*at(a, h, b)) for a, h in points)
        return f'<path d="M{way_there}" fill="none" stroke="{stroke}" stroke-width="{size}"{more}/>'

    def across(a: float, h: float, half: float, stroke: str, size: float, more: str = "") -> str:
        (x, y), (x2, y2) = at(a, h, -half), at(a, h, half)
        return f'<path d="M{x:.1f} {y:.1f}L{x2:.1f} {y2:.1f}" stroke="{stroke}" stroke-width="{size}"{more}/>'

    body, cabin = CAR_PARTS[model]
    if model == "spinner":
        out = part(*body, NIGHT, (DARK, color, color, color, "#26365f", DARK))
        out += line(((-0.86, 2.6), (0.1, 2.8), (0.84, 1.5)), 0.28, color, 1.1)
        out += part(*cabin, GLASS, ("#22304f", "#3d5c86", "#c9f3ff"))
        out += line(((-0.22, 4.6), (-0.12, 7.3)), 0.19, NIGHT, 0.7)
        out += across(-0.12, 8, 0.12, "#ff3b52", 1.3, ' class="s"') + across(-0.02, 8, 0.12, "#4aa8ff", 1.1)
        nose, tail = across(0.9, 1.4, 0.17, "#e6f5ff", 1), across(-0.88, 2.4, 0.24, "#ff5a36", 1.4)
    elif model == "cab":
        out = part(*body, color, (DARK, color, color, color, NIGHT, DARK))
        out += line(((-0.88, 2.5), (0.88, 2.4)), 0.29, NIGHT, 1.2, ' stroke-dasharray="1.6 1.6"')
        out += part(*cabin, "#1c2747", ("#22304f", color, "#a9e6f7"))
        out += line(((-0.16, 4.6), (-0.16, 7.8)), 0.23, color, 0.9)
        out += across(-0.16, 9, 0.13, "#d5ecff", 1.8)
        nose, tail = across(0.9, 2.6, 0.24, "#e6f5ff", 1.1), across(-0.9, 2.9, 0.24, "#ff4a5e", 1.2)
    else:
        out = part(*body, "#8d99ab", (DARK, "#77839a", color, "#e4eaf2", "#4a566d", DARK))
        out += line(((-0.9, 1.7), (0.9, 1.4)), 0.29, DARK, 1)
        out += part(*cabin, "#1a2440", ("#56637c", color, "#7fc4dd"))
        out += "".join(across(a, h, 0.18, DARK, 0.6) for a, h in ((-0.66, 4.8), (-0.52, 5.5), (-0.38, 6.1)))
        out += line(((-0.05, 3.8), (-0.05, 6.6)), 0.22, color, 0.7)
        out += line(((-0.88, 4.2), (-0.45, 4.8)), 0.29, "#5fd0ff", 0.9)
        nose, tail = across(0.92, 1.6, 0.24, "#e6f5ff", 1), across(-0.92, 2.8, 0.24, "#ff3b52", 1.3)
    out += nose if way > 0 else tail  # we see only the end that points to the right

    def moved(week: float) -> str:
        (x, y), (x0, y0) = ground(week, 0), ground(here, 0)
        return f"{x - x0:.0f}px,{y - y0:.0f}px"

    drawn = f'<g stroke="#070b1a" stroke-width=".3" stroke-linejoin="round">{out}</g>'
    ends = FLIGHT if way > 0 else FLIGHT[::-1]
    done = start if way > 0 else 1 - start
    kind, delay = "c", -done * flight
    if model == RARE:
        kind, delay = "c b", FIRST  # flies in the first fifth of its animation, then waits outside
    return (
        f'<g class="{kind}" style="--a:{moved(ends[0])};--b:{moved(ends[1])};animation-duration:{flight}s;'
        f'animation-delay:{delay:.1f}s">{pale(drawn)}</g>'
    )


def moon(skyline: str) -> str:
    """A big moon in the style of vaporwave: cut into stripes that get thinner to the bottom, behind the skyline."""
    x, y, r = MOON
    cuts, at, gap = [], y - r * 0.12, 1.6
    while at < y + r:
        cuts.append(f"M{x - r} {at:.1f}h{2 * r}v{gap:.1f}h-{2 * r}z")
        at, gap = at + max(10.5 - gap * 0.45, 5) + gap, gap + 0.95
    crater = f'<circle cx="{x - 0.34 * r:.1f}" cy="{y - 0.46 * r:.1f}" r="{0.2 * r:.1f}" fill="#e58fdc" opacity=".35"/>'
    return (
        f'<mask id="mo"><path fill="#fff" d="M0 0h{WIDTH}v{HORIZON}H0z"/><path d="{"".join(cuts)}"/>'
        f'<path d="{skyline}"/></mask>'
        f'<circle cx="{x}" cy="{y}" r="{r * 1.5:.0f}" fill="url(#ha)"/>'
        f'<g mask="url(#mo)"><circle cx="{x}" cy="{y}" r="{r}" fill="url(#mg)"/>{crater}</g>'
    )


def background() -> str:
    chance = random.Random(3)
    stars = []
    for at in range(60):
        x, y, size = chance.uniform(20, 980), chance.uniform(12, 92), chance.choice((0.7, 1, 1.3))
        blink = f' class="s" style="animation-delay:-{chance.uniform(0, 5):.1f}s"' if at % 3 == 0 else ""
        if math.hypot(x - MOON[0], y - MOON[1]) > MOON[2] + 6:  # no star shines through the moon
            stars.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{size}"{blink}/>')
    chance = random.Random(5)

    def skyline(low: int, high: int, step: int) -> str:
        return "".join(
            f"M{x} {HORIZON}v-{chance.randint(low, high)}"
            f"h{chance.randint(int(step * 0.6), int(step * 1.25))}V{HORIZON}z"
            for x in range(-5, WIDTH, step)
        )

    far, close = skyline(50, 118, 34), skyline(18, 72, 23)
    windows = "".join(f"M{chance.randint(5, 995)} {HORIZON - chance.randint(6, 60)}h1.6v1.6h-1.6z" for _ in range(90))
    return (
        f'<rect width="{WIDTH}" height="{HORIZON + 1}" fill="url(#sky)"/>'
        f'<g fill="#cfeeff" opacity=".75">{"".join(stars)}</g>'
        f'{moon(far)}<path d="{far}" fill="#1b1444" opacity=".75"/><path d="{close}" fill="#0b0f2a"/>'
        f'<path d="{windows}" fill="#ff8adf" opacity=".45"/>'
        f'<rect y="{HORIZON}" width="{WIDTH}" height="{HEIGHT - HORIZON}" fill="url(#gr)"/>'
    )


def labelled(building: str, day: dict, roof: Point) -> str:
    """The building with what the page shows when somebody points at it."""
    date, count = datetime.date.fromisoformat(day["date"]), day["contributionCount"]
    return (
        f'<g class="d" data-x="{roof[0]:.1f}" data-y="{roof[1]:.1f}" data-day="{date:%a, %b} {date.day}" '
        f'data-n="{count} contribution{"" if count == 1 else "s"}">{building}</g>'
    )


def city(weeks: list[list[dict]], font: dict, labels: bool = False) -> str:
    """The whole picture. With labels for the page, where the buildings react to the mouse."""
    days = [(day["weekday"], week, day) for week, days in enumerate(weeks) for day in days]
    busiest = max((day["contributionCount"] for _, _, day in days), default=0)
    if not busiest:
        raise SystemExit("No activity in the last year. That looks like a mistake, so nothing is drawn.")
    buildings, towers = [], []
    for _, week, day in sorted(days, key=lambda one: one[:2]):  # from the back to the front
        if day["contributionCount"]:
            svg, roof = tower(day, week, busiest)
            towers.append((day["contributionCount"], day["date"], roof))
            if labels:
                svg = labelled(svg, day, roof)
            buildings.append(svg)
    cars = "".join(car(*one) for one in CARS)
    corners = ((0.05, 0.05), (0.95, 0.05), (0.95, 0.95), (0.05, 0.95))
    tiles = "".join(
        area(*(ground(week + a, row + b) for a, b in corners)) for week in range(len(weeks)) for row in range(7)
    )
    months, last = [], None
    for week, first in enumerate(datetime.date.fromisoformat(days[0]["date"]) for days in weeks):
        if first.month != last and first.day <= 7 and week < 51:
            x, y = ground(week, 7)
            months.append(letters(font["label"], first.strftime("%b").upper(), x - 2, y + 17, 12, 1.5))
        last = first.month

    def shade(name: str, *stops: tuple[float, str]) -> str:
        colors = "".join(f'<stop offset="{at}" stop-color="{color}"/>' for at, color in stops)
        return f'<linearGradient id="{name}" x2="0" y2="1">{colors}</linearGradient>'

    # on the page this would be a second label at the mouse
    title = "" if labels else "<title>My last year on GitHub as a city: every day is a building</title>"
    shades = (
        shade("sky", (0, "#050818"), (0.5, "#0b1738"), (0.8, "#43185f"), (1, "#c02a86"))
        + shade("gr", (0, "#150f33"), (0.22, "#0a1026"), (1, "#070b1a"))
        + shade("fr", (0, "#123a68"), (1, "#0b2140"))
        + shade("sd", (0, "#0a2140"), (1, "#071429"))
        + shade("mg", (0, "#fff0fb"), (0.45, "#ffb3ec"), (1, "#a45bff"))
        + '<radialGradient id="ha"><stop offset=".55" stop-color="#ff86d8" stop-opacity=".3"/>'
        '<stop offset="1" stop-color="#ff86d8" stop-opacity="0"/></radialGradient>'
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" role="img">'
        f"{title}<style>{STYLE}</style><defs>{shades}"
        f'<clipPath id="k"><rect width="{WIDTH}" height="{HEIGHT}" rx="16"/></clipPath>'
        '<filter id="h" x="-40%" y="-80%" width="180%" height="260%"><feGaussianBlur stdDeviation="2.6"/></filter>'
        "</defs>"
        f'<g clip-path="url(#k)">{background()}{cars}<path d="{tiles}" fill="#13254b"/>'
        f'{"".join(buildings)}<g fill="#8fc4f0">{"".join(months)}</g>'
        f"{signs(font, towers, week_of(days[-1][2]['date']))[0]}</g></svg>\n"
    )


def main(user: str, picture: str, page: str) -> None:
    here = Path(__file__).parent
    font = json.loads((here / "glyphs.json").read_text(encoding="utf-8"))
    weeks = calendar(user, os.environ["GITHUB_TOKEN"])
    template = (here / "page.html").read_text(encoding="utf-8")
    for file, text in (
        (Path(picture), city(weeks, font)),
        (Path(page), template.replace("{{city}}", city(weeks, font, labels=True)).replace("{{user}}", user)),
    ):
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8")
        print(f"saved {file}, {len(text) // 1024} KB")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
