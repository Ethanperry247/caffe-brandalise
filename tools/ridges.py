# Generates the hero ridgelines (paste the 5 printed paths into the .mountains SVG in index.html).
# Usage: python3 tools/ridges.py
import random
W, H = 1440, 300
def ridge(seed, anchors, rough, depth=6):
    """Midpoint displacement between hand-placed peak/saddle anchors."""
    rnd = random.Random(seed)
    pts = anchors
    amp = rough
    for _ in range(depth):
        out = [pts[0]]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            mx = (x0 + x1) / 2 + rnd.uniform(-.12, .12) * (x1 - x0)
            my = (y0 + y1) / 2 + rnd.uniform(-amp, amp)
            out += [(mx, my), (x1, y1)]
        pts = out
        amp *= 0.5
    d = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in pts)
    return d + f" L{W} {H} L0 {H}Z"
layers = [
  # far: tall, sharp Dolomite-style spires
  (11, [(0,120),(90,70),(160,95),(260,18),(330,60),(420,40),(520,95),(640,30),(700,52),(790,8),(880,70),(980,45),(1080,90),(1180,28),(1260,58),(1350,40),(1440,80)], 11),
  (23, [(0,150),(120,110),(230,140),(350,70),(470,128),(600,92),(720,140),(860,60),(980,118),(1120,78),(1240,128),(1360,96),(1440,118)], 10),
  (37, [(0,185),(150,140),(290,182),(430,118),(560,170),(700,135),(840,182),(1000,120),(1150,176),(1300,138),(1440,160)], 8),
  (41, [(0,218),(180,175),(330,212),(470,160),(640,210),(820,166),(990,214),(1160,172),(1320,208),(1440,186)], 7),
  (53, [(0,272),(210,214),(380,262),(600,198),(840,270),(1085,212),(1270,262),(1440,236)], 8),
]
for seed, a, r in layers:
    print(ridge(seed, a, r, depth=5 if r > 10 else 4))
