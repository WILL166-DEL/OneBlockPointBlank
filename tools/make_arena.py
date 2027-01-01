"""Builds the deathmatch arena and saves it as structure files.
Run: python3 tools/make_arena.py   (needs numpy). Then rebuild the jar.
Coordinates: x and z run -80..79, y is the height above the floor (0 = where players walk, world y -60)."""
import gzip, io, json, math, pathlib, random, struct
from collections import deque
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'builder/template/data/obpb/structure/arena'
DATA_VERSION = 4790            # Minecraft 26.1.2
H, Y0, TOP, TILE = 80, -3, 50, 32
rnd = random.Random(7)
pal, idx = ['minecraft:air'], {'minecraft:air': 0}
G = np.zeros((2 * H, TOP - Y0 + 1, 2 * H), np.int16)


def P(b):
    if ':' not in b.split('[')[0]:
        b = 'minecraft:' + b
    if b not in idx:
        idx[b] = len(pal)
        pal.append(b)
    return idx[b]


def put(x, y, z, b):
    if -H <= x < H and -H <= z < H and Y0 <= y <= TOP:
        G[x + H, y - Y0, z + H] = P(b() if callable(b) else b)


def at(x, y, z):
    if -H <= x < H and -H <= z < H and Y0 <= y <= TOP:
        return pal[G[x + H, y - Y0, z + H]][10:]
    return 'air'


def box(x1, y1, z1, x2, y2, z2, b):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for y in range(y1, y2 + 1):
            for z in range(min(z1, z2), max(z1, z2) + 1):
                put(x, y, z, b)


def mix(*pairs):
    names, w = [p[0] for p in pairs], [p[1] for p in pairs]
    return lambda: rnd.choices(names, w)[0]


DEEP = mix(('deepslate_tiles', 6), ('polished_deepslate', 4), ('cracked_deepslate_tiles', 1))
BLACK = mix(('polished_blackstone_bricks', 8), ('cracked_polished_blackstone_bricks', 1), ('polished_blackstone', 1))
RUIN = mix(('mossy_stone_bricks', 5), ('stone_bricks', 3), ('cracked_stone_bricks', 2), ('mossy_cobblestone', 2), ('chiseled_stone_bricks', .4))
ICE = mix(('packed_ice', 5), ('blue_ice', 2), ('light_blue_concrete', .6))
SNOW = mix(('snow_block', 6), ('calcite', 2), ('polished_diorite', 1))
RUST = mix(('waxed_cut_copper', 4), ('waxed_exposed_cut_copper', 3), ('waxed_weathered_cut_copper', 1))
# Quadrants by the sign of x and z
Q = {(-1, -1): dict(name='foundry', glow='shroomlight', glass='orange_stained_glass', solid='orange_concrete'),
     (1, -1): dict(name='neon', glow='pearlescent_froglight', glass='magenta_stained_glass', solid='magenta_concrete'),
     (1, 1): dict(name='frost', glow='sea_lantern', glass='light_blue_stained_glass', solid='light_blue_concrete'),
     (-1, 1): dict(name='temple', glow='verdant_froglight', glass='lime_stained_glass', solid='lime_concrete')}


def quad(x, z):
    return Q[(1 if x >= 0 else -1, 1 if z >= 0 else -1)]


def cells(n):
    for x in range(-n, n):
        for z in range(-n, n):
            yield x, z, x + .5, z + .5


# ---------------------------------------------------------------- floor
def floor():
    for x, z, u, v in cells(80):
        put(x, -3, z, 'deepslate')
        put(x, -2, z, 'deepslate')
        a, b, r = abs(u), abs(v), math.hypot(u, v)
        q = quad(x, z)
        f = DEEP
        if max(a, b) < 48 and r > 24.5:
            i, j = int(a), int(b)
            if min(a, b) < 6:                                    # avenues
                f = 'polished_deepslate' if (i + j) % 2 else 'deepslate_tiles'
                if int(min(a, b)) == 5:
                    f = 'polished_blackstone'
                if int(min(a, b)) == 5 and int(max(a, b)) % 6 == 0:
                    f = q['glow']
            elif q['name'] == 'foundry':
                f = RUST if i % 6 == 0 or j % 6 == 0 else mix(('polished_blackstone', 4), ('blackstone', 2), ('polished_basalt', 1))
            elif q['name'] == 'neon':
                f = 'black_concrete' if (i % 9 and j % 9) else 'gray_concrete'
                if i % 9 == 0 and j % 9 == 0:
                    f = q['glow']
            elif q['name'] == 'frost':
                f = SNOW if i % 7 != 3 or j % 7 != 3 else q['glow']
            else:
                f = mix(('moss_block', 6), ('mossy_stone_bricks', 3), ('mossy_cobblestone', 2), ('coarse_dirt', 1)) if i % 7 != 3 or j % 7 != 3 else q['glow']
        elif r <= 24.5:
            f = 'polished_blackstone_bricks' if int(r) % 4 == 0 else DEEP
            ang = math.degrees(math.atan2(v, u)) % 45
            if r > 13 and min(ang, 45 - ang) < 1.6 * 13 / r:
                f = q['glow'] if int(r) % 3 == 0 else 'polished_blackstone'
        if 23.5 < r <= 24.5 or 12.5 < r <= 13.5:
            f = q['glow'] if (int(math.degrees(math.atan2(v, u)) + 360) // 6) % 2 else 'chiseled_polished_blackstone'
        put(x, -1, z, f)


# ---------------------------------------------------------------- centre
def core():
    for x, z, u, v in cells(13):
        r, q = math.hypot(u, v), quad(x, z)
        ang = math.degrees(math.atan2(v, u))
        if r <= 12:
            put(x, 0, z, 'polished_blackstone_brick_slab[type=bottom]' if r > 11 else BLACK)
        if r <= 10:
            put(x, 1, z, 'polished_blackstone_brick_slab[type=bottom]' if r > 9 else BLACK)
        if r <= 9:
            star = 4.2 + 4.2 * abs(math.cos(math.radians(2 * ang))) ** 3
            f = 'polished_deepslate'
            if r <= star:
                f = q['solid'] if abs(abs(u) - abs(v)) > .9 else 'gold_block'
            if r <= 3.3:
                f = 'crying_obsidian' if r > 2.2 else 'gold_block'
            if r <= 1:
                f = 'ochre_froglight'
            if 8 < r <= 9:
                f = q['glow'] if (x + z) % 2 else 'chiseled_polished_blackstone'
            put(x, 1, z, f)
        d = abs((ang % 90) - 45)
        if 6.6 < r <= 7.8 and d < 17:                                # four curved shields
            put(x, 2, z, BLACK)
            put(x, 3, z, 'polished_blackstone_brick_slab[type=bottom]' if d > 9 else q['glass'])
    for (sx, sz), q in Q.items():                                    # obelisks with beacon beams
        cx, cz = (15, -16)[sx < 0], (15, -16)[sz < 0]
        box(cx - 2, 0, cz - 2, cx + 2, 0, cz + 2, 'polished_blackstone_brick_slab[type=bottom]')
        box(cx - 1, 0, cz - 1, cx + 1, 9, cz + 1, BLACK)
        for y in range(2, 9):
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                put(cx + dx, y, cz + dz, q['glow'] if y % 3 else 'gilded_blackstone')
        box(cx - 1, 10, cz - 1, cx + 1, 10, cz + 1, 'iron_block')
        put(cx, 11, cz, 'beacon')
        put(cx, 12, cz, q['glass'])
        for dx in (-1, 1):
            for dz in (-1, 1):
                put(cx + dx, 11, cz + dz, 'polished_blackstone_brick_wall')
                put(cx + dx, 12, cz + dz, 'end_rod[facing=up]')


def halo():
    for x, z, u, v in cells(18):
        r, q = math.hypot(u, v), quad(x, z)
        k = int(math.degrees(math.atan2(v, u)) + 360)
        if 12 < r <= 15:
            put(x, 25, z, 'gold_block' if 13 < r <= 14 else 'polished_blackstone_bricks')
            put(x, 24, z, q['glow'] if 13 < r <= 14 else 'polished_blackstone_brick_slab[type=top]')
            if 13 < r <= 14 and k // 15 % 2:
                put(x, 26, z, 'gold_block')
        if 16 < r <= 17 and k // 10 % 3 == 0:
            put(x, 27, z, 'quartz_block')
        for y in range(19, 41):                                      # the floating crystal
            s = abs(u) + abs(v) + abs(y - 30) * (.62 if y > 30 else .8)
            if s <= 6.6:
                put(x, y, z, 'sea_lantern' if s < 3 else rnd.choice(['amethyst_block', 'amethyst_block', 'purple_stained_glass', 'crying_obsidian']))
    for dx, dz in ((9, 9), (-10, 9), (9, -10), (-10, -10)):          # chains from ring to crystal
        for t in range(0, 8):
            x, z = round(dx * (1 - t / 9)), round(dz * (1 - t / 9))
            put(x, 25 + t // 2, z, 'iron_chain[axis=y]')
            put(x, 26 + t // 2, z, 'iron_chain[axis=y]')


# ---------------------------------------------------------------- ring walkway
def skywalk():
    for x, z, u, v in cells(26):
        r, q = math.hypot(u, v), quad(x, z)
        a, b = abs(u), abs(v)
        axis = min(a, b) < 3
        if 19.5 < r <= 23.5:
            put(x, 5, z, 'polished_deepslate' if 20.5 < r <= 22.5 else 'polished_blackstone_bricks')
            put(x, 4, z, 'deepslate_tile_slab[type=top]')
            k = int(math.degrees(math.atan2(v, u)) + 360)
            if 21 < r <= 22 and k % 18 < 4:
                put(x, 5, z, q['glow'])
            if (r > 22.6 or r <= 20.3) and not axis and k % 30 < 21:
                put(x, 6, z, 'polished_blackstone_brick_wall')
                if k % 30 in (0, 1, 19, 20):
                    put(x, 7, z, 'polished_blackstone_brick_slab[type=bottom]')
    for k in range(16):                                              # supports
        t = math.radians(11.25 + 22.5 * k)
        x, z = math.floor(21.5 * math.cos(t)), math.floor(21.5 * math.sin(t))
        q = quad(x, z)
        box(x, 0, z, x + 1, 3, z + 1, BLACK)
        box(x, 2, z, x + 1, 2, z + 1, q['glow'])
    for i in range(6):                                               # one staircase on each avenue
        h = 5 - i
        for w in range(-2, 2):
            for (x, z, f) in ((23 + i, w, 'west'), (-24 - i, w, 'east'), (w, 23 + i, 'north'), (w, -24 - i, 'south')):
                for y in range(h):
                    put(x, y, z, BLACK)
                put(x, h, z, f'polished_blackstone_brick_stairs[facing={f},half=bottom]')


# ---------------------------------------------------------------- districts. i, j count outward from the centre
class D:
    def __init__(s, sx, sz):
        s.sx, s.sz, s.q = sx, sz, Q[(sx, sz)]

    def m(s, i, j):
        return (i if s.sx > 0 else -1 - i, j if s.sz > 0 else -1 - j)

    def put(s, i, y, j, b):
        x, z = s.m(i, j)
        put(x, y, z, b)

    def box(s, i1, y1, j1, i2, y2, j2, b):
        for i in range(i1, i2 + 1):
            for j in range(j1, j2 + 1):
                for y in range(y1, y2 + 1):
                    s.put(i, y, j, b)

    def face(s, out, axis):
        """Stair facing. out=True climbs away from the centre."""
        if axis == 'x':
            return 'east' if (s.sx > 0) == out else 'west'
        return 'south' if (s.sz > 0) == out else 'north'


def foundry():
    d = D(-1, -1)
    a, b = 28, 43
    for i in range(a, b + 1):
        for j in range(a, b + 1):
            edge = i in (a, b) or j in (a, b)
            corner = (i in (a, a + 1, b - 1, b)) and (j in (a, a + 1, b - 1, b))
            t = j if i in (a, b) else i
            if corner:
                d.box(i, 0, j, i, 10, j, 'polished_basalt[axis=y]')
                for y in (3, 7):
                    d.put(i, y, j, RUST)
                d.put(i, 10, j, 'waxed_cut_copper_slab[type=bottom]')
            elif edge:
                door = 34 <= t <= 37
                for y in range(0, 9):
                    if door and y <= 4:
                        continue
                    if (t - a) % 4 in (1, 2) and 3 <= y <= 5 and not door:
                        d.put(i, y, j, 'orange_stained_glass')
                    elif y in (6, 7):
                        d.put(i, y, j, RUST)
                    elif door and y == 5:
                        d.put(i, y, j, 'shroomlight')
                    else:
                        d.put(i, y, j, mix(('bricks', 5), ('deepslate_bricks', 3), ('polished_blackstone_bricks', 2)))
            else:
                if 3 <= min(i - a, b - i, j - a, b - j) :
                    hole = 33 <= i <= 38 and 33 <= j <= 38
                    if not hole:
                        d.put(i, 8, j, 'iron_bars' if (i + j) % 3 == 0 else RUST)
                else:
                    d.put(i, 8, j, RUST)
                    if (i * 3 + j) % 7 == 0:
                        d.put(i, 8, j, 'shroomlight')
    # the crucible: glowing metal in a stone ring
    d.box(34, 0, 34, 37, 1, 37, BLACK)
    d.box(35, 1, 35, 36, 1, 36, 'shroomlight')
    for i, j in ((34, 34), (37, 37), (34, 37), (37, 34)):
        d.put(i, 2, j, 'polished_blackstone_brick_wall')
        for y in range(4, 8):
            d.put(i, y, j, 'iron_chain[axis=y]')
    # furnaces and crates as indoor cover
    for i, j in ((30, 31), (31, 40), (40, 30), (41, 40)):
        for di in (0, 1):
            d.put(i + di, 0, j, 'blast_furnace[facing=south,lit=true]')
            d.put(i + di, 1, j, 'blast_furnace[facing=south,lit=true]')
        d.put(i, 2, j, 'waxed_cut_copper_slab[type=bottom]')
    # smokestacks
    for i, j, h in ((40, 40, 21), (31, 41, 16)):
        for y in range(9, h):
            for di in range(3):
                for dj in range(3):
                    if (di, dj) != (1, 1):
                        d.put(i + di, y, j + dj, RUST if y % 5 == 0 else 'bricks')
        d.box(i, h, j, i + 2, h, j + 2, 'polished_blackstone_brick_wall')
        d.put(i + 1, h - 1, j + 1, 'campfire[lit=true,signal_fire=true]')
        d.put(i + 1, h - 2, j + 1, 'hay_block')
        d.put(i + 1, h, j + 1, 'air')
    # pipes along the outside
    for t in range(a + 2, b - 1):
        if not 33 <= t <= 38:
            d.put(a - 1, 7, t, 'waxed_copper_block')
            d.put(t, 7, a - 1, 'waxed_copper_block')


def neon():
    d = D(1, -1)
    towers = ((28, 28, 6, 'cyan'), (37, 28, 13, 'magenta'), (28, 37, 11, 'purple'), (37, 37, 22, 'light_blue'))
    for bi, bj, h, c in towers:
        for i in range(bi, bi + 7):
            for j in range(bj, bj + 7):
                di, dj = i - bi, j - bj
                edge = di in (0, 6) or dj in (0, 6)
                corner = di in (0, 6) and dj in (0, 6)
                for y in range(0, h):
                    if y == 4:
                        d.put(i, y, j, 'black_concrete' if not edge else c + '_concrete')
                    elif y < 4:
                        if corner:
                            d.put(i, y, j, 'black_concrete')
                        elif edge and di not in (2, 3, 4) and dj not in (2, 3, 4):
                            d.put(i, y, j, 'gray_concrete' if y != 2 else c + '_stained_glass')
                    elif corner:
                        d.put(i, y, j, 'pearlescent_froglight' if y % 4 == 2 else 'black_concrete')
                    elif edge:
                        t = dj if di in (0, 6) else di
                        band = (y - 5) % 4
                        d.put(i, y, j, 'black_concrete' if band == 3 else
                              rnd.choice([c + '_stained_glass', c + '_stained_glass', 'black_stained_glass', 'sea_lantern' if rnd.random() < .5 else c + '_stained_glass']) if t % 2 else 'gray_concrete')
                d.put(i, h, j, 'black_concrete' if not edge else 'gray_concrete')
                if edge and h > 6 or (edge and (di + dj) % 2):
                    d.put(i, h + 1, j, c + '_concrete' if h > 6 else 'polished_blackstone_brick_wall')
        d.put(bi + 3, 4, bj + 3, 'sea_lantern')
        d.box(bi + 3, 0, bj + 3, bi + 3, 0, bj + 3, 'gray_concrete')
    # way up to the low roof (sniper spot): steps in the alley
    for k in range(7):
        for y in range(k):
            d.put(35, y, 28 + k, 'gray_concrete')
        d.put(35, k, 28 + k, f'polished_blackstone_brick_stairs[facing={d.face(True, "z")},half=bottom]')
    d.box(34, 7, 33, 35, 7, 34, 'air')
    d.put(35, 6, 34, 'gray_concrete')
    # antennas
    for (i, j, y) in ((40, 31, 14), (31, 40, 12), (40, 40, 23)):
        for k in range(y, y + 5):
            d.put(i, k, j, 'iron_bars')
        d.put(i, y + 5, j, 'redstone_block')
    # giant skull billboard on the tall tower, facing the centre on both sides
    art = ['.#######.', '#########', '#..###..#', '#..###..#', '####.####', '.#######.', '..#.#.#..', '..#.#.#..']
    for row, line in enumerate(art):
        for n, ch in enumerate(line):
            y = 21 - row
            b = 'pearlescent_froglight' if ch == '#' else 'black_concrete'
            d.put(36, y, 36 + n, b)
            d.put(36 + n, y, 36, b)
    d.box(36, 12, 36, 36, 13, 44, 'black_concrete')
    d.box(36, 12, 36, 44, 13, 36, 'black_concrete')
    # shop signs down in the street
    for i, j, c in ((34, 30, 'lime'), (31, 34, 'yellow'), (37, 33, 'orange'), (33, 37, 'red')):
        d.put(i, 5, j, c + '_concrete')


def frost():
    d = D(1, 1)
    a, b = 30, 42
    for i in range(a, b + 1):
        for j in range(a, b + 1):
            edge = i in (a, b) or j in (a, b)
            t = j if i in (a, b) else i
            if edge:
                for y in range(0, 5):
                    if 35 <= t <= 37 and y < 4:
                        continue
                    if y == 2 and t in (32, 33, 39, 40):
                        d.put(i, y, j, 'light_blue_stained_glass')
                    else:
                        d.put(i, y, j, ICE if y else 'snow_block')
            d.put(i, 5, j, SNOW)
            if edge and t % 3 != 0 and t not in (35, 36, 37):
                d.put(i, 6, j, 'snow_block')
                d.put(i, 7, j, 'blue_ice') if t % 3 == 1 and t < 42 else None
    for i, j in ((33, 33), (39, 39), (33, 39), (39, 33)):
        d.box(i, 0, j, i, 4, j, 'blue_ice')
        d.put(i, 4, j, 'sea_lantern')
        d.put(i, 1, j, 'sea_lantern')
    # roof steps on the two sides that face the centre
    for k in range(6):
        for w in range(35, 38):
            for y in range(k):
                d.put(24 + k, y, w, SNOW) if k else None
                d.put(w, y, 24 + k, SNOW)
            d.put(24 + k, k, w, f'quartz_stairs[facing={d.face(True, "x")},half=bottom]')
            d.put(w, k, 24 + k, f'quartz_stairs[facing={d.face(True, "z")},half=bottom]')
    # doors under the steps would be blocked, so the way in there is beside them
    for (i, j) in ((30, 31), (30, 32), (31, 30), (32, 30)):
        d.box(i, 0, j, i, 2, j, 'air')
    # frozen spire
    for y in range(6, 30):
        r = 2.9 * (1 - (y - 6) / 25) ** .8
        for i in range(32, 41):
            for j in range(32, 41):
                if math.hypot(i - 36, j - 36) <= r:
                    d.put(i, y, j, 'sea_lantern' if (i, j) == (36, 36) and y % 4 == 0 and y > 20 or (abs(i - 36) + abs(j - 36) == 2 and y % 5 == 0) else ICE)
    # ice shards around the bunker
    for i, j, h, s in ((27, 28, 8, 1.5), (44, 29, 11, 1.6), (29, 44, 9, 1.5), (44, 44, 15, 1.9), (26, 42, 6, 1.3), (42, 26, 6, 1.3)):
        for y in range(0, h):
            r = s * (1 - y / h) + .25
            for di in range(-2, 3):
                for dj in range(-2, 3):
                    if math.hypot(di, dj) <= r:
                        d.put(i + di, y, j + dj, ICE)


def temple():
    d = D(-1, 1)
    c = 35.5
    for k in range(9):
        for i in range(26, 46):
            for j in range(26, 46):
                m = max(abs(i - c), abs(j - c))
                if m <= 8.5 - k:
                    d.put(i, k, j, RUIN)
                    if m > 7.5 - k and k % 3 == 2 and (i + j) % 5 == 0:
                        d.put(i, k, j, 'verdant_froglight')
    # tunnels through the middle and a glowing chamber
    d.box(26, 0, 34, 45, 2, 37, 'air')
    d.box(34, 0, 26, 37, 2, 45, 'air')
    d.box(32, 0, 32, 39, 4, 39, 'air')
    for i, j in ((32, 32), (39, 39), (32, 39), (39, 32)):
        d.box(i, 0, j, i, 4, j, 'chiseled_stone_bricks')
        d.put(i, 2, j, 'verdant_froglight')
    d.box(35, 0, 35, 36, 0, 36, 'mossy_cobblestone')
    d.box(35, 1, 35, 36, 1, 36, 'emerald_block')
    d.box(35, 5, 35, 36, 5, 36, 'verdant_froglight')
    # shrine on top
    d.box(34, 8, 34, 37, 8, 37, 'chiseled_stone_bricks')
    for i, j in ((34, 34), (37, 37), (34, 37), (37, 34)):
        d.box(i, 9, j, i, 11, j, 'mossy_stone_brick_wall')
    d.box(33, 12, 33, 38, 12, 38, 'mossy_stone_brick_slab[type=bottom]')
    d.box(34, 12, 34, 37, 12, 37, 'mossy_stone_bricks')
    d.box(35, 13, 35, 36, 13, 36, 'verdant_froglight')
    d.box(35, 14, 35, 36, 15, 36, 'emerald_block')
    # overgrowth
    for i in range(26, 46):
        for j in range(26, 46):
            for k in range(1, 9):
                x, z = d.m(i, j)
                if at(x, k, z) == 'air' and at(x, k - 1, z).split('[')[0] in ('mossy_stone_bricks', 'mossy_cobblestone') and rnd.random() < .13 and k > 2:
                    d.put(i, k, j, rnd.choice(['moss_carpet', 'moss_carpet', 'azalea_leaves[persistent=true]']))
    # jungle trees
    for i, j, h in ((27, 27, 9), (45, 27, 8), (27, 45, 8), (44, 44, 12)):
        d.box(i, 0, j, i, h, j, 'jungle_log[axis=y]')
        for di in range(-3, 4):
            for dj in range(-3, 4):
                for dy in range(-1, 3):
                    if math.hypot(di, dj, dy * 1.6) <= 3.1 + rnd.random() * .5 and (di or dj or dy > 0):
                        d.put(i + di, h + dy, j + dj, rnd.choice(['jungle_leaves[persistent=true]', 'jungle_leaves[persistent=true]', 'flowering_azalea_leaves[persistent=true]']))


# ---------------------------------------------------------------- cover on the avenues and around the centre
def cover():
    for (ax, s) in (('x', 1), ('x', -1), ('z', 1), ('z', -1)):
        def pt(along, across):
            t = along if s > 0 else -1 - along
            return (t, across) if ax == 'x' else (across, t)
        for along, across, kind in ((33, -5, 'wall'), (33, 3, 'crate'), (38, 1, 'wall'), (38, -3, 'wall2'), (43, -5, 'crate'), (43, 3, 'wall')):
            for w in range(2 if kind == 'crate' else 3 if kind == 'wall' else 2):
                x, z = pt(along, across + w)
                q = quad(x, z)
                if kind == 'crate':
                    x2, z2 = pt(along + 1, across + w)
                    put(x, 0, z, 'barrel[facing=up]')
                    put(x2, 0, z2, 'stripped_spruce_wood[axis=y]')
                    put(x, 1, z, 'stripped_spruce_wood[axis=y]' if w else 'barrel[facing=up]')
                else:
                    put(x, 0, z, 'yellow_concrete' if w % 2 else 'black_concrete')
                    put(x, 1, z, 'smooth_stone_slab[type=bottom]')
    for k in range(8):                                               # broken columns around the centre
        t = math.radians(22.5 + 45 * k)
        x, z = math.floor(16.5 * math.cos(t)), math.floor(16.5 * math.sin(t))
        box(x, 0, z, x + 1, 1 + k % 2, z + 1, BLACK)
        put(x, 2 + k % 2, z, 'polished_blackstone_brick_slab[type=bottom]')


# ---------------------------------------------------------------- cover on the open ground beside each district
def flank():
    spots = ((9, 31, 0), (14, 39, 1), (20, 30, 2), (20, 42, 0), (9, 42, 2), (24, 35, 1))
    for (sx, sz), q in Q.items():
        d = D(sx, sz)
        for (a, b, kind) in spots:
            for flip in (0, 1):
                def pt(i, y, j, blk):
                    d.put(*((i, y, j) if not flip else (j, y, i)), blk)
                if q['name'] == 'foundry':
                    if kind == 0:                                    # stacked crates
                        for i, y, j in ((0, 0, 0), (1, 0, 0), (0, 0, 1), (1, 0, 1), (0, 1, 0), (1, 1, 1), (0, 1, 1), (2, 0, 0)):
                            pt(a + i, y, b + j, rnd.choice(['barrel[facing=up]', RUST(), 'stripped_spruce_wood[axis=y]']))
                    elif kind == 1:                                  # pipe
                        for i in range(-2, 3):
                            pt(a + i, 0, b, 'polished_basalt[axis=y]' if i in (-2, 2) else 'air')
                            pt(a + i, 1, b, 'waxed_copper_block')
                            pt(a + i, 0, b, 'waxed_copper_block' if i not in (0,) else 'waxed_copper_grate')
                    else:                                            # molten vat
                        for i in range(3):
                            for j in range(3):
                                pt(a + i, 0, b + j, BLACK)
                                pt(a + i, 1, b + j, 'shroomlight' if i == j == 1 else 'polished_blackstone_brick_wall' if (i + j) % 2 == 0 else BLACK)
                elif q['name'] == 'neon':
                    c = ('cyan', 'magenta', 'yellow')[kind]
                    if kind == 0:                                    # parked hover car
                        for i in range(4):
                            for j in range(2):
                                pt(a + i, 0, b + j, c + '_concrete' if i in (1, 2) else 'pearlescent_froglight' if i == 0 else 'redstone_block')
                                if i in (1, 2):
                                    pt(a + i, 1, b + j, 'black_stained_glass')
                    elif kind == 1:                                  # glowing barrier
                        for i in range(-2, 3):
                            pt(a + i, 0, b, 'black_concrete')
                            pt(a + i, 1, b, c + '_stained_glass' if i % 2 else 'pearlescent_froglight')
                    else:                                            # vending kiosk
                        for i in range(2):
                            for j in range(2):
                                for y in range(3):
                                    pt(a + i, y, b + j, 'sea_lantern' if y == 1 and i != j else c + '_concrete' if y == 2 else 'gray_concrete')
                elif q['name'] == 'frost':
                    if kind == 0:                                    # snow wall
                        for i in range(-2, 3):
                            pt(a + i, 0, b, 'snow_block')
                            if i % 2 == 0:
                                pt(a + i, 1, b, 'snow_block')
                            if abs(i) == 2:
                                pt(a + i, 0, b + 1, 'snow_block')
                    elif kind == 1:                                  # ice shard cluster
                        for i, j, h in ((0, 0, 5), (1, 0, 3), (0, 1, 2), (-1, 0, 2), (0, -1, 3), (1, 1, 1)):
                            for y in range(h):
                                pt(a + i, y, b + j, ICE)
                    else:                                            # frozen supply crates
                        for i, y, j in ((0, 0, 0), (1, 0, 0), (1, 0, 1), (1, 1, 0), (0, 0, 1), (0, 1, 1)):
                            pt(a + i, y, b + j, rnd.choice(['barrel[facing=up]', 'packed_ice', 'stripped_spruce_wood[axis=y]']))
                        pt(a, 1, b, 'sea_lantern')
                else:
                    if kind == 0:                                    # fallen pillar
                        for i in range(-2, 3):
                            pt(a + i, 0, b, 'mossy_stone_bricks')
                            pt(a + i, 1, b, RUIN if i < 1 else 'moss_carpet')
                    elif kind == 1:                                  # broken columns
                        for i, h in ((-2, 2), (0, 4), (2, 1)):
                            for y in range(h):
                                pt(a + i, y, b, 'chiseled_stone_bricks' if y == h - 1 else RUIN)
                            pt(a + i, h, b, 'mossy_stone_brick_slab[type=bottom]')
                        pt(a, 2, b, 'verdant_froglight')
                    else:                                            # bush
                        for i in range(-1, 3):
                            for j in range(-1, 3):
                                for y in range(3):
                                    if math.hypot(i - .5, j - .5, y * .8) < 2 + rnd.random() * .3:
                                        pt(a + i, y, b + j, rnd.choice(['azalea_leaves[persistent=true]', 'flowering_azalea_leaves[persistent=true]', 'jungle_leaves[persistent=true]']))


# ---------------------------------------------------------------- stadium outside the border
CROWD = [c + s for c in ('red', 'orange', 'yellow', 'lime', 'cyan', 'light_blue', 'blue', 'purple', 'magenta', 'pink', 'white') for s in ('_wool', '_concrete')]


def stadium():
    for x, z, u, v in cells(80):
        a, b = abs(u), abs(v)
        d, t, q = int(max(a, b)), min(a, b), quad(x, z)
        if d < 48:
            continue
        along = int(t)
        if d <= 49:                                                  # ring wall
            for y in range(0, 9):
                gate = t < 6 and y < 8 - (t > 4) * 2 - (t > 5)
                f = BLACK
                if gate:
                    f = 'iron_bars' if d == 48 else ('black_concrete' if (y + along) % 4 else q['glow'])
                elif along % 8 == 7:
                    f = 'polished_basalt[axis=y]'
                elif y == 4 and d == 48:
                    f = q['glow']
                elif y in (3, 5) and d == 48:
                    f = q['solid']
                elif y == 8:
                    f = 'chiseled_polished_blackstone'
                put(x, y, z, f)
            if along % 8 == 7 and d == 48:
                put(x, 9, z, 'polished_blackstone_brick_wall')
                put(x, 10, z, 'lantern' if q['name'] in ('foundry', 'temple') else 'soul_lantern')
        elif d <= 67:                                                # seats and crowd
            h = 8 + (d - 50) // 2
            for y in range(0, h):
                put(x, y, z, 'deepslate' if y < h - 1 else 'polished_deepslate')
            aisle = along % 14 in (6, 7)
            if (d - 50) % 2 == 1:
                put(x, h, z, 'polished_deepslate_slab[type=bottom]' if aisle else 'polished_deepslate')
                if not aisle and rnd.random() < .62:
                    put(x, h + 1, z, rnd.choice(CROWD) if rnd.random() < .6 else q['solid'])
            elif aisle:
                put(x, h - 1, z, q['glow'] if (d // 2) % 2 else 'polished_deepslate')
        elif d <= 69:                                                # back wall
            for y in range(0, 30):
                f = BLACK
                if along % 8 == 7:
                    f = 'polished_basalt[axis=y]'
                elif 19 <= y <= 25 and along % 8 in (2, 3, 4):
                    f = q['glass'] if d == 68 else q['glow']
                elif y == 28:
                    f = q['glow']
                put(x, y, z, f)
        if 58 <= d <= 71:                                            # roof over the seats
            y = 30 + (71 - d) // 5
            put(x, y, z, 'polished_blackstone_bricks' if along % 8 != 7 else 'gold_block')
            if d == 58:
                put(x, y - 1, z, q['glow'] if along % 2 else 'polished_blackstone')
            elif along % 8 == 3 and d % 4 == 0:
                put(x, y - 1, z, 'sea_lantern')
    for (sx, sz), q in Q.items():                                    # corner floodlight towers
        d = D(sx, sz)
        for y in range(0, 47):
            for i in range(71, 77):
                for j in range(71, 77):
                    e = (i in (71, 76)) + (j in (71, 76))
                    if e == 2 or (e == 1 and y % 6 in (0, 1)):
                        d.put(i, y, j, 'polished_basalt[axis=y]' if e == 2 else q['solid'])
                    elif e == 1 and (i + j + y) % 5 == 0:
                        d.put(i, y, j, 'iron_bars')
        for k in range(-7, 8):                                       # lamp wall facing the centre
            i, j = 70 + k // 2, 70 - k // 2
            for y in range(36, 47):
                fr = y in (36, 46) or abs(k) == 7
                for o in (0, 1):
                    d.put(i + o, y, j + o, ('polished_blackstone' if fr or o else ('sea_lantern' if (k + y) % 3 else 'white_concrete')))
        d.box(71, 47, 71, 76, 47, 76, 'polished_blackstone_bricks')
        d.box(73, 48, 73, 74, 49, 74, q['glow'])


# ---------------------------------------------------------------- spawn pads
def spawns():
    outer = [(46, 46), (-47, -47), (46, -47), (-47, 46)]
    for t in (10, 23, 34):
        outer += [(46, t), (-47, -1 - t), (-1 - t, 46), (t, -47), (46, -1 - t), (-47, t), (t, 46), (-1 - t, -47)]
    inner = []
    for k in range(8):
        t = math.radians(22.5 + 45 * k)
        inner.append((math.floor(26.5 * math.cos(t)), math.floor(26.5 * math.sin(t))))
    inner = [inner[k * 3 % 8] for k in range(8)]
    pads = outer + inner
    for x, z in pads:
        q = quad(x, z)
        box(x - 1, 0, z - 1, x + 1, 2, z + 1, 'air')
        box(x - 1, -1, z - 1, x + 1, -1, z + 1, 'polished_blackstone')
        put(x, -1, z, q['glow'])
    return pads


PASS = ('air', 'moss_carpet', 'iron_chain', 'lantern', 'soul_lantern', 'end_rod')


def name(x, y, z):
    return at(x, y, z).split('[')[0]


def reach():
    """Flood fill from the centre, backwards: every spot found can walk, jump or drop its way to the middle."""
    solid = np.array([p[10:].split('[')[0] not in PASS for p in pal])[G]
    n = 48
    stand = {}
    for x in range(-n, n):
        for z in range(-n, n):
            col = solid[x + H, :, z + H]
            stand[(x, z)] = [y for y in range(0, 45) if col[y - Y0 - 1] and not col[y - Y0] and not col[y - Y0 + 1]]
    seen, todo = {(0, 2, 0)}, deque([(0, 2, 0)])
    while todo:
        x, y, z = todo.popleft()
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            k = (x + dx, z + dz)
            for y2 in stand.get(k, ()):
                hi = max(y, y2)
                if y2 >= y - 1 and (k[0], y2, k[1]) not in seen:      # from y2 to y: climb 1 at most, drop any height
                    col, here = solid[k[0] + H, :, k[1] + H], solid[x + H, :, z + H]
                    if y > y2 and col[y2 - Y0 + 2]:
                        continue
                    if y2 > y and here[y - Y0:y2 - Y0 + 2].any():
                        continue
                    seen.add((k[0], y2, k[1]))
                    todo.append((k[0], y2, k[1]))
    return stand, seen


def connect():
    """Joins walls, bars and fences to their neighbours."""
    solid = np.array([not (p[10:].split('[')[0] in PASS or any(k in p for k in ('slab', 'stairs', 'leaves', 'beacon'))) for p in pal])
    todo = []
    for (i, y, k) in np.argwhere(np.isin(G, [n for n, p in enumerate(pal) if p.endswith('_wall') or p.endswith('iron_bars')])):
        b = pal[G[i, y, k]]
        s = []
        for side, dx, dz in (('east', 1, 0), ('north', 0, -1), ('south', 0, 1), ('west', -1, 0)):
            ii, kk = i + dx, k + dz
            on = 0 <= ii < 2 * H and 0 <= kk < 2 * H and solid[G[ii, y, kk]]
            s.append(f'{side}=' + (('low' if on else 'none') if b.endswith('_wall') else str(bool(on)).lower()))
        if b.endswith('_wall'):
            line = s[0][5:] == s[3][5:] != 'none' and s[1][6:] == s[2][6:] == 'none' or s[1][6:] == s[2][6:] != 'none' and s[0][5:] == s[3][5:] == 'none'
            s.append('up=' + ('false' if line else 'true'))
        todo.append((i, y, k, b + '[' + ','.join(s) + ']'))
    for i, y, k, b in todo:
        G[i, y, k] = P(b)


# ---------------------------------------------------------------- save as structure files
def nbt(tag, v):
    w = io.BytesIO()
    if tag == 3:
        w.write(struct.pack('>i', v))
    elif tag == 8:
        e = v.encode()
        w.write(struct.pack('>H', len(e)) + e)
    elif tag == 9:
        t, items = v
        w.write(struct.pack('>bi', t if items else 0, len(items)))
        for i in items:
            w.write(nbt(t, i))
    elif tag == 10:
        for k, (t, x) in v.items():
            e = k.encode()
            w.write(struct.pack('>bH', t, len(e)) + e + nbt(t, x))
        w.write(b'\0')
    return w.getvalue()


def state(s):
    n, _, p = s.partition('[')
    d = {'Name': (8, n)}
    if p:
        d['Properties'] = (10, {k: (8, v) for k, v in (e.split('=') for e in p[:-1].split(','))})
    return d


def save():
    OUT.mkdir(parents=True, exist_ok=True)
    n, total = 0, 0
    for tx in range(5):
        for tz in range(5):
            g = G[tx * TILE:(tx + 1) * TILE, :, tz * TILE:(tz + 1) * TILE]
            used = sorted(set(g.flatten().tolist()))
            loc = {p: k for k, p in enumerate(used)}
            blocks = [{'pos': (9, (3, [int(x), int(y), int(z)])), 'state': (3, loc[int(g[x, y, z])])}
                      for y in range(g.shape[1]) for x in range(TILE) for z in range(TILE)
                      # outside the play area, air never needs resetting
                      if g[x, y, z] or max(abs(tx * TILE + x - H + .5), abs(tz * TILE + z - H + .5)) < 49]
            root = {'DataVersion': (3, DATA_VERSION), 'size': (9, (3, [TILE, g.shape[1], TILE])), 'entities': (9, (10, [])),
                    'palette': (9, (10, [state(pal[p]) for p in used])), 'blocks': (9, (10, blocks))}
            raw = b'\x0a\0\0' + nbt(10, root)
            buf = io.BytesIO()
            with gzip.GzipFile(fileobj=buf, mode='wb', mtime=0) as f:
                f.write(raw)
            (OUT / f't{n}.nbt').write_bytes(buf.getvalue())
            total += len(buf.getvalue())
            n += 1
    print(f'{n} structure files, {total // 1024} KB, {int((G > 0).sum())} blocks, {len(pal)} block states')


def build():
    floor(); stadium(); skywalk(); core(); foundry(); neon(); frost(); temple(); cover(); flank(); halo()
    pads = spawns()
    connect()
    return pads


if __name__ == '__main__':
    pads = build()
    stand, seen = reach()
    stuck = [(x, z) for x, z in pads if (x, 0, z) not in seen]
    low = [(x, y, z) for (x, z), ys in stand.items() for y in ys if y <= 9 and (x, y, z) not in seen]
    print(len(pads), 'spawn pads; cut off from the centre:', stuck)
    print('standable spots that cannot walk to the centre (height 0-9):', len(low), low[:12])
    (ROOT / 'builder/arena-spawns.json').write_text(json.dumps([list(p) for p in pads]) + '\n')
    save()
