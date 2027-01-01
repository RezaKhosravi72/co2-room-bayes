"""The rooms in 3D. Opens room.html in Chrome, which draws them on the graphics chip, and saves the pictures.

python render_rooms.py                    all pictures, in figures/rooms_3d
python render_rooms.py office bedroom     only these
python render_rooms.py --draft office     a quick small one
Needs: pip install playwright pillow numpy, and Google Chrome.
"""
import base64
import io
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "rooms_3d"
FILM = HERE.parents[3] / "animations" / "src" / "rooms_3d"
FRESH, PALE, ROOM, BREATH = "#1f5fa8", "#6fa8dc", "#b5485a", "#e2ac3f"                # fresh air, room air, people
PER_PPM = 160 / 1190                                              # dots for one ppm in the whole office


def dots(size, n, seed=1, r=0.021):
    """n dots, spread evenly over the room. Each new dot is the one of 24 random points that is farthest from the others."""
    g, size = np.random.default_rng(seed), np.array(size)
    found = [g.uniform(0.1, size - 0.1)]
    while len(found) < n:
        tries = g.uniform(0.1, size - 0.1, (24, 3))
        far = np.linalg.norm(tries[:, None] - np.array(found)[None], axis=2).min(1)
        found.append(tries[far.argmax()])
    return [dict(p=p.round(4).tolist(), r=r, color=ROOM, alpha=0.9) for p in found[:n]]


def arrow(points, width, color, color2=None, **more):
    return dict(points=[[float(x) for x in p] for p in points], width=width, color=color, color2=color2 or color, **more)


def through_walls(size, vent, width, out=ROOM, reach=1.5, head=1.9):
    """The same flow in at the left and out at the right."""
    (y, z), W, head = vent, size[0], dict(head=1.25 * width, headWidth=head * width)
    return [arrow([(-reach, y, z), (-0.6 * reach, y, z), (-0.1, y, z), (0.25, y, z)], width, PALE, FRESH, alpha=0.95, alpha0=0.15, fade=0.3, **head),
            arrow([(W - 0.02, y, z), (W + 0.35 * reach, y, z), (W + 0.7 * reach, y, z), (W + reach + 0.05, y, z)], width, out, alpha=0.95, alpha0=0.55, fade=0.2, **head)]


def breath(heads):
    """What the people add: a small arrow above each head."""
    return [arrow([(x, y, z), (x + 0.05, y + 0.13, z), (x - 0.04, y + 0.26, z), (x + 0.02, y + 0.44, z)], 0.07, BREATH, ROOM,
                  alpha=0.95, alpha0=0.2, head=0.15, headWidth=0.17) for x, y, z in heads]


OFFICE, OFFICE_VENT = (5.85, 3.53, 3.50), (2.72, 1.55)
OFFICE_HEADS = [(1.84, 1.5, 1.98), (4.06, 1.5, 1.95), (2.98, 1.5, 1.15), (4.90, 1.5, 1.20)]


def office_air(level=1190, people=3, width=0.34, mixing=True, out=ROOM, r=0.021, reach=1.5, head=1.9):
    """The fresh air enters, mixes with the air of the room, circulates, and leaves."""
    y, z = OFFICE_VENT
    a = through_walls(OFFICE, OFFICE_VENT, width, out, reach, head)
    if mixing:
        faint = dict(alpha=0.5, alpha0=0.0)
        a += [arrow([(0.40, y + 0.03, z), (1.4, 2.98, 1.5), (2.8, 3.02, 1.5), (4.05, 2.72, 1.7), (4.62, 2.15, 2.1)], 0.19, FRESH, ROOM, turn=0.6, alpha=0.72, alpha0=0.3),
              arrow([(5.05, 1.35, 2.75), (4.75, 0.62, 3.0), (3.6, 0.34, 3.1), (2.2, 0.34, 3.1)], 0.17, ROOM, **faint),
              arrow([(1.35, 0.42, 3.05), (0.62, 0.62, 2.9), (0.42, 1.25, 2.6), (0.62, 1.95, 2.3)], 0.17, ROOM, **faint),
              arrow([(4.25, 1.62, 1.0), (4.75, 1.75, 1.1), (5.3, 2.15, 1.3), (5.64, y - 0.1, z)], 0.16, ROOM, alpha=0.85, alpha0=0.0, fade=0.5)]
    return dict(ribbons=a + breath(OFFICE_HEADS[:people]), dots=dots(OFFICE, round(level * PER_PPM), r=r), haze=0.013 * level / 1190, tint=ROOM, exposure=0.94)


def corridor_air():
    """At night, with the door open: air of an unknown level comes from the corridor, and as much air leaves."""
    y, z = OFFICE_VENT
    a = through_walls(OFFICE, OFFICE_VENT, 0.20, reach=2.0, head=1.7)
    a += [arrow([(5.05, 1.35, -1.3), (5.05, 1.40, -0.3), (4.75, 1.95, 0.7), (4.0, 2.72, 1.4), (2.9, 2.98, 1.7), (1.9, 2.72, 1.9)], 0.25, ROOM, alpha=0.9, alpha0=0.1),
          arrow([(2.0, 0.34, 3.1), (3.5, 0.34, 3.05), (4.85, 0.36, 2.3), (5.15, 0.44, 0.9), (5.08, 0.62, -0.7)], 0.17, ROOM, alpha=0.5, alpha0=0.0)]
    return dict(ribbons=a, dots=dots(OFFICE, round(1000 * PER_PPM), r=0.025), haze=0.014, tint=ROOM, exposure=1.02)


def bedroom_air():
    size, (y, z) = (4.0, 2.5, 4.0), (1.95, 2.1)
    a = through_walls(size, (y, z), 0.24, reach=1.48, head=1.6)
    faint = dict(alpha=0.5, alpha0=0.0)
    a += [arrow([(0.32, y, z), (1.1, 2.18, 1.9), (2.2, 2.16, 1.9), (3.05, 1.72, 2.3)], 0.15, FRESH, ROOM, turn=0.6, alpha=0.78, alpha0=0.3),
          arrow([(3.42, 1.0, 3.1), (3.1, 0.42, 3.5), (2.2, 0.26, 3.65), (1.2, 0.26, 3.6)], 0.13, ROOM, **faint),
          arrow([(0.72, 0.32, 3.55), (0.35, 0.6, 3.35), (0.3, 1.1, 3.0), (0.48, 1.55, 2.7)], 0.13, ROOM, **faint),
          arrow([(2.95, 1.1, 1.5), (3.25, 1.2, 1.55), (3.6, 1.5, 1.8), (3.84, y - 0.1, z)], 0.13, ROOM, alpha=0.88, alpha0=0.0, fade=0.5)]
    return dict(ribbons=a + breath([(1.52, 0.98, 0.62), (2.48, 0.98, 0.62)]), dots=dots(size, 110, r=0.019), haze=0.012, tint=ROOM, exposure=1.05)


def count_air():
    size, (y, z) = (6.0, 3.0, 4.6), (2.3, 2.1)
    a = through_walls(size, (y, z), 0.33, reach=2.2, head=1.6)
    faint = dict(alpha=0.5, alpha0=0.0)
    a += [arrow([(0.42, y + 0.02, z), (1.5, 2.62, 2.0), (3.0, 2.62, 2.0), (4.3, 2.2, 2.3)], 0.19, FRESH, ROOM, turn=0.6, alpha=0.72, alpha0=0.3),
          arrow([(5.45, 1.05, 3.9), (4.9, 0.45, 4.15), (3.8, 0.28, 4.25), (2.5, 0.28, 4.25)], 0.17, ROOM, **faint),
          arrow([(0.95, 0.35, 4.2), (0.45, 0.55, 4.0), (0.32, 1.1, 3.6), (0.5, 1.6, 3.2)], 0.17, ROOM, **faint),
          arrow([(4.45, 2.12, 0.9), (4.9, 2.10, 1.1), (5.4, 2.15, 1.6), (5.8, y - 0.06, z)], 0.16, ROOM, alpha=0.85, alpha0=0.0, fade=0.5)]
    return dict(ribbons=a + breath([(1.10, 1.5, 1.25), (1.10, 1.47, 3.05), (4.92, 1.5, 1.25)]), dots=dots(size, 150, r=0.025), haze=0.011, tint=ROOM, exposure=0.94)


def laboratory_air():
    size, (y, z) = (3.44, 2.55, 2.50), (2.02, 1.15)
    a = through_walls(size, (y, z), 0.24, reach=1.42, head=1.6)
    faint = dict(alpha=0.5, alpha0=0.0)
    a += [arrow([(0.30, y, z), (0.75, 2.20, 1.1), (1.35, 2.20, 1.1), (1.92, 1.90, 1.3)], 0.14, FRESH, ROOM, turn=0.6, alpha=0.72, alpha0=0.3),
          arrow([(2.95, 0.95, 2.05), (2.75, 0.42, 2.2), (2.1, 0.24, 2.3), (1.35, 0.24, 2.3)], 0.12, ROOM, **faint),
          arrow([(0.72, 0.30, 2.25), (0.36, 0.48, 2.15), (0.24, 0.9, 1.95), (0.34, 1.35, 1.75)], 0.12, ROOM, **faint),
          arrow([(2.62, 1.5, 0.9), (2.85, 1.52, 0.95), (3.1, 1.68, 1.0), (3.30, y - 0.1, z)], 0.12, ROOM, alpha=0.85, alpha0=0.0, fade=0.5)]
    return dict(ribbons=a + breath([(1.22, 1.45, 1.02), (2.50, 1.47, 1.47)]), dots=dots(size, 95, r=0.016), haze=0.014, tint=ROOM, exposure=0.92)


WIDE = dict(yaw=-5, pitch=17, far=14, zoom=1.34, look=[2.95, 1.40, 1.6])                    # a view from above the front wall
EVENING = dict(SKY0="vec3(.44,.49,.60)", SKY1="vec3(.70,.77,.92)", SUNC="vec3(.62,.68,.80)", GROUND="vec3(.30,.33,.38)")


def front(room, size, eye, far, side, width, people=7, samples=160, **more):
    """A view straight from the front. The room is an exact rectangle that fills the picture, with `side` metres for the arrows."""
    wall = 0.0115 * (size[0] + 2 * side)                          # the same line width in every picture
    window = [-side, size[0] + side, -wall, size[1] + wall]
    height = 2 * round(width * (window[3] - window[2]) / (window[1] - window[0]) / 2)
    return dict(room=room, people=people, width=width, height=height, samples=samples, side=side,
                camera=dict(front=window, wall=wall, eye=[size[0] / 2, eye], far=far), **more)


# the points of a room that a label refers to: metres from the lower left corner of the back wall
POINTS = dict(office=dict(vent=(0, 2.72, 1.55), middle=(2.925, 3.3, 0)), corridor=dict(vent=(0, 2.72, 1.55), door=(5.05, 2.09, 0)),
              bedroom=dict(vent=(0, 1.95, 2.1)), laboratory=dict(vent=(0, 2.02, 1.15)),
              count=dict(vent=(0, 2.3, 2.1), one=(1.10, 1.44, 1.25), two=(1.10, 1.44, 3.05), three=(4.92, 1.46, 1.25)))


def small(people, air, side=0.75, **more):
    return front("office", OFFICE, 2.6, 7.5, side, 1000, people=people, samples=140, **more), air


def small_air(level, people, width=0.34, **more):
    return office_air(level, people, width, False, r=0.036, **{"reach": 1.6, **more})


JOBS = {
    "office": (front("office", OFFICE, 2.55, 7.5, 1.05, 2000), office_air(reach=2.0, r=0.025, head=1.6)),
    "corridor": (front("corridor", OFFICE, 2.55, 7.5, 1.05, 2000, people=0), corridor_air()),
    "bedroom": (front("bedroom", (4.0, 2.5, 4.0), 2.05, 6.5, 0.80, 2000, people=3, samples=200), bedroom_air()),
    "count": (front("count", (6.0, 3.0, 4.6), 2.55, 8.0, 1.05, 2000), count_air()),
    "laboratory": (front("laboratory", (3.44, 2.55, 2.50), 1.95, 6.0, 0.92, 2000, people=3), laboratory_air()),
    # the office in four situations: what can the readings determine?
    "empty_low": small(0, small_air(443, 0, out=PALE), light=EVENING),
    "empty_high": small(0, small_air(1443, 0), light=EVENING),
    "full_high": small(7, small_air(1190, 3)),
    "full_rising": small(7, small_air(750, 3, out="#c98a95")),
    # 9 February with more air: wider arrows for the larger flow
    "more_air": small(7, small_air(800, 3, 0.56, reach=2.1, head=1.6), side=1.15),
}
MASKS = [0, 1, 3, 7, 15]                                          # nobody, then one person more each time


def page_of(browser):
    page = browser.new_page()
    page.goto((HERE / "room.html").as_uri())
    page.wait_for_function("window.ready")
    return page


def picture(page):
    return Image.open(io.BytesIO(base64.b64decode(page.evaluate("()=>cv.toDataURL('image/png')").split(",")[1]))).convert("RGB")


def render(browser, name, draft):
    options, air = JOBS[name]
    if draft:
        options = {**options, "width": options["width"] // 2, "height": options["height"] // 2, "samples": 40}
    page, start = page_of(browser), time.time()
    page.evaluate("o=>trace(o)", options)
    if name in ("office", "corridor"):                            # no dot behind the words on the ceiling
        air["dots"] = page.evaluate("d=>d.filter(d=>{const q=project(d.p), x=q[0]/S.w, y=1-q[1]/S.h; return x<.28||x>.72||y<.89||y>.985})", air["dots"])
    page.evaluate("a=>show(a)", air)
    picture(page).save(OUT / f"{name}.jpg", quality=91, subsampling=0, optimize=True)
    if name in POINTS:                                            # where the labelled points lie, as shares of the picture
        where = page.evaluate("p=>Object.fromEntries(Object.entries(p).map(([k,v])=>{const q=project(v);return [k,[q[0]/S.w,1-q[1]/S.h]]}))", POINTS[name])
        half = options["side"] / 2 / (options["camera"]["front"][1] - options["camera"]["front"][0])    # the labels stand beside the room
        where["inflow"], where["outflow"] = (half, where["vent"][1]), (1 - half, where["vent"][1])
        lines = [f"\\coordinate ({k}) at ({x:.4f},{y:.4f});" for k, (x, y) in where.items()]
        (OUT / f"{name}.tex").write_text("% written by render_rooms.py: points of the picture, for the labels\n" + "\n".join(lines) + "\n")
    page.close()
    print(f"{name}: {time.time() - start:.0f} s", flush=True)


def film(browser):
    """The office for the two films: with 0 to 4 people, for two air flows, and how far away each pixel is."""
    FILM.mkdir(exist_ok=True)
    distance = []
    for k, mask in enumerate(MASKS):
        page = page_of(browser)
        options = front("office", OFFICE, 2.55, 7.5, 0.85, 1120, people=mask, samples=140)
        page.evaluate("o=>trace(o)", options)
        for flow, width in (("small", 0.17), ("large", 0.17 * 1.83 / 0.51)):
            for level, colour in (("low", PALE), ("high", ROOM)):
                page.evaluate("a=>show(a)", dict(ribbons=through_walls(OFFICE, OFFICE_VENT, width, out=colour, reach=1.75), exposure=0.94))
                picture(page).save(FILM / f"{flow}_{k}_{level}.jpg", quality=90, subsampling=0, optimize=True)
        raw = page.evaluate("""()=>{const a=new Float32Array(4*S.w*S.h), f=target(S.G); gl.readPixels(0,0,S.w,S.h,gl.RGBA,gl.FLOAT,a); gl.deleteFramebuffer(f);
            const b=new Uint8Array(a.buffer); let s=''; for(let i=0;i<b.length;i+=32768) s+=String.fromCharCode(...b.subarray(i,i+32768)); return btoa(s);}""")
        grid = np.frombuffer(base64.b64decode(raw), np.float32).reshape(options["height"], 1120, 4)[::-2, ::2]
        distance.append(grid[..., 0])
        inside = grid[..., 1]
        view = page.evaluate("()=>({O:S.O,X:S.X,Y:S.Y,Z:S.Z,F:S.F,shift:S.sh})")
        page.close()
        print("film", k, flush=True)
    np.savez_compressed(FILM / "view.npz", distance=np.minimum(np.array(distance), 99).astype(np.float16), inside=inside.astype(np.float16), **{k: np.array(v) for k, v in view.items()})


if __name__ == "__main__":
    names, draft = [a for a in sys.argv[1:] if not a.startswith("--")], "--draft" in sys.argv
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as p:
        chrome = p.chromium.launch(channel="chrome", headless=True, args=["--use-angle=metal", "--enable-gpu", "--ignore-gpu-blocklist"])
        for one in names or [*JOBS, "film"]:
            film(chrome) if one == "film" else render(chrome, one, draft)
        chrome.close()
