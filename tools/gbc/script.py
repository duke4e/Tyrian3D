"""A GBC level's enemy script as PC level events (episode 7; tools/content/EVENTS.md).

The GBC game's script is a port of the PC event system with its own numbers: a list of trigger
positions (scrolled pixels) and records of five bytes (command, a, b, c, group). Its enemies are the
PC enemies (enemies.py found which); here each record becomes the PC events that do the same:

    03/04 a x y g      enemy of type a at (x, y) in group g     -> 15 (sky) / 6 (ground), link of g; low on
                       the screen or below it (rising into view) -> 18 / 17, from the screen's bottom (gbc_y)
    21-24              the same on Hard / Normal and up          -> 66 (skip on easier) + the enemy
    28+                a block: the pieces of one big enemy (columns, rows by the command's bits, 16 px
                       apart): one PC enemy, centred on them (a composite's parts after an event 201: one
                       enemy, which dies alone; the GBC's all do, the PC's die with their link)
    13/1d vx vy . g    group's speed (99: towards the ship)     -> 19 (+ 55)
    14 cx cy rx g      group zig-zag: every |c| frames the speed  -> 20 (+ 27 for the turn speed)
                       steps by 1, turning at rx
    15 rx ry . g       turn speeds                               -> 27
    16 cx cy . g       acceleration (the same steps, no turning)  -> 20
    0b n . . g         group g becomes group n                   -> 39
    02 . s .           scroll: a pixel every s+1 frames          -> 2
    00 d n             skip the next n records below difficulty d -> 66
    0e a b c g         group's gun a every b frames (a ff: gun c's -> 31 (d6 1: its launches as they are); a gun
                       every b; b 0: none)                       from 20 up launches enemy a - 20 -> 214
    (each enemy made)  its type's hit points and gun's pace   -> 203 before it (tyrian2.c gbc_fight; the
                       (the type table's bytes 1, 5, 6)          PC enemy drawn for it is often far tougher,
                                                                 or fires where it never does)

Scale: a GBC pixel is 1.5 PC pixels; a trigger at scrolled position p is the PC clock 1.5 p; with the
GBC scroll of a pixel every 4 frames as the PC's 1 px a tick, a GBC frame is 0.375 ticks, so a speed
unit (half a pixel a frame) is 2 PC px a tick.

How a GBC enemy moves (the spawn $2ca8, the mover $20b8): from its type's start speed (the type table's
bytes 3 and 4, half pixels a frame; 99: steered towards the ship), and with the map (a pixel each time it
scrolls) only when command 03 or an even block command made it (the flag $2ca8 sets: not 21-24, the
Hard and Normal ones); 13 and the rest
change its speed, not that. Here: its start speed its own (y: the spawn event's own speed, which makes up
for the PC enemy's; x, the PC enemy's steps and steering undone or the steering towards the ship: by its
link, as it is made); the map's drift, in the PC's sky slots (their height in the 3D view), as fixedmovey,
for those only; the PC enemies that stand on the ground in their originals go to the ground slots, which
scroll by themselves: those the GBC doesn't carry get the scroll taken off their speeds.
"""
SPEED_UNIT = 2          # PC px per tick for a GBC speed unit
FRAME = 0.375           # PC ticks per GBC frame
SCALE = 1.5
SKY, GROUND = 15, 6
LINKS = range(1, 31)    # links for the GBC groups (above 40, links of a block of 20 die together)
KEEP = 0x63
OBJECT = 201            # (Tyrian3D's event: the next d1 events make one enemy)
FIGHT = 203             # (Tyrian3D's event: the next enemy's hit points and fire, the GBC's)
LAUNCH = 214            # (Tyrian3D's event: what a link's enemies launch, the GBC's)
LAUNCHER = 20           # a type's gun from this number on launches the enemy type that many less
HOMING = 97             # 55's xaccel / yaccel: towards the ship (13 with 99: a step every 10 frames)


BOTTOM_SKY, BOTTOM_GROUND = 18, 17  # (the bottom spawns: the enemy's top at BOTTOM_Y + d5, tyrian2.c)
BOTTOM_Y = 218          # ... as a top spawn's d5 (its top at -28 + d5)
PLAYFIELD_END = 144     # a GBC struct y from here on is below the playfield (screen y 128: the status bar)
WRAP_Y = 0xd0           # a GBC struct y from here on is above the screen (a byte: -48 to -1)


def s8(v):
    return v - 256 if v > 127 else v


def rises(records, positions, i):
    """Whether a spawn below the playfield (records[i]) is sent up before the map brings it round to above the screen: its
    group's next change of speed or steps points up (13 with a speed up, 14 or 16 with steps up: CAMANIS's snowballs, made
    below and thrown up at once)."""
    c, g = records[i][3], records[i][4]
    if not g or not PLAYFIELD_END <= c < WRAP_Y:
        return False
    for r, p in zip(records[i + 1:], positions[i + 1:]):
        if p - positions[i] >= 256 - c:
            return False
        if r[4] == g and ((r[0] in (0x13, 0x1d) and r[2] != KEEP) or (r[0] in (0x14, 0x16) and r[2])):
            return s8(r[2]) < 0
    return False


def gbc_y(c, down):
    """A GBC spawn's struct y (a byte; 0: just above the screen, 16 its top line) as a signed y: on the screen or
    below it (rising into view), above it from WRAP_Y on; one below the playfield that moves down (by its speed or
    the map's) wraps round to above the screen, the byte running over ($20b8), and comes in from the top."""
    y = c if c < WRAP_Y else c - 256
    return c - 256 if y >= PLAYFIELD_END and down else y


def ticks(frames):
    return max(1, round(frames * FRAME))


def ev(t, type_, d1=0, d2=0, d3=0, d5=0, d6=0, d4=0, ep=None):
    e = dict(t=int(t), type=type_, d1=int(d1), d2=int(d2), d3=int(d3), d5=int(d5), d6=int(d6), d4=int(d4))
    if ep is not None:
        e['ep'] = ep
    return e


class Piece(int):
    """The type of a record left out as a piece of another's enemy (episode.py pieces()); type: its own."""
    type = None


class Links:
    """GBC groups -> PC links 1-30, a link given again once its group has had no record for a while."""

    def __init__(self):
        self.of, self.last = {}, {}

    def get(self, group, t):
        if group == 0:
            return 0
        if group in self.of:
            self.last[self.of[group]] = t
            return self.of[group]
        free = [l for l in LINKS if self.last.get(l, -10 ** 9) < t - 900]
        link = free[0] if free else min(LINKS, key=lambda l: self.last.get(l, -10 ** 9))
        for g, l in list(self.of.items()):
            if l == link:
                del self.of[g]
        self.of[group], self.last[link] = link, t
        return link

    def known(self, group):
        return self.of.get(group)


class Translator:
    """The records' translation, record by record (translate(); the boss's stretch, boss.py): its links and the
    scroll speed new enemies drift with carried from one to the next. Arguments as translate()'s."""

    def __init__(self, types, enemies_of, ground_of, start_speed=1, sizes=None, links=None, starts=None, stats=None,
                 launches=None):
        self.types, self.enemies_of, self.ground_of = types, enemies_of, ground_of
        self.sizes = sizes or {}
        self.links = links or Links()
        self.speed = start_speed
        self.starts = starts or {}  # GBC type -> its start speed, the type table's bytes (vx, vy)
        self.stats = stats or {}    # GBC type -> (hit points, gun, every how many frames it fires): bytes 1, 5, 6
        self.guns = {}              # link -> the guns of the types made on it
        self.launches = launches or {}  # GBC type launched -> (PC episode, enemy, px of two of them from the middle, whether
                                        # those are one of the GBC's)
        self.launched_at = {}       # link -> where its launcher lets them out, from its first part (x, y)
        self.launching = set()      # links that launch now
        self.before = {}            # group -> the pieces left out made before their enemy: [(when, type)]
        self.standing = set()       # links whose enemies stand on the map
        self.slow = 1               # how much longer than the GBC's the map's time is here now (Courses.slow)
        self.pace = 1               # the level's enemies fire this many times less often (episode.py FIRE_PACE)
        self.uncarried = set()      # links of ground slots' enemies the GBC map doesn't carry (their 19s less the scroll)
        self.steered = {}           # link -> (x, y) steered towards the ship
        self.carried = {}           # link -> when the sky enemies the GBC map carries were last made on it
        self.notes = []             # what it couldn't place as the GBC does
        self.rising = False         # the record is one sent up from below the screen (rises())

    def spawn_events(self, t, rec, carried=None):
        types, sizes, links, speed = self.types, self.sizes, self.links, self.speed
        enemies_of, ground_of = self.enemies_of, self.ground_of
        cmd, a, b, c, g = rec
        pc = types.get(a)
        if pc is None:
            return self.piece(t, getattr(a, 'type', None) or a, g)
        ep, n, parts = pc
        # (with the map: made by 03 or an even block command, not 21-24 ($26f3 works the flag out from the command
        # 4 - cmd, 1 only for 03); its start speed, a block's its first piece's)
        if carried is None:
            carried = cmd == 3 or (cmd >= 0x28 and cmd % 2 == 0)
        vx, vy = self.starts.get(a, (0, 0))
        sx = 0 if vx == KEEP else SPEED_UNIT * s8(vx)
        sy = 0 if vy == KEEP else SPEED_UNIT * s8(vy)
        drift = speed if carried else 0
        k = cmd - 0x28
        block = (((k >> 1) & 3) + 1, (k >> 3) + 1) if cmd >= 0x28 else (1, 1)
        w, h = sizes.get(a, (16, 16))
        # a block is the pieces of one big GBC enemy (two columns one robot, a bunker, an airship of
        # eight, three rows one stalactite; seen in the GBC game, never a formation): one PC enemy for
        # it, centred on its pieces
        whole = True
        cols = rows = 1
        link = links.get(g, t)
        ground = ground_of(pc)
        datas = [enemies_of(ep).get(m, {}) for m in ([p[0] for p in parts] if isinstance(parts, tuple) else [n])]
        # (its hit points, a block's pieces' together, and how often it fires: the GBC's; tyrian2.c gbc_fight)
        fight, launching = [], []
        if a in self.stats:
            # (0 hit points: dead at the first hit, $2ca8; 255: never, the PC enemy's own armour; a block's pieces, of
            # the types from its own on, together, which may pass 255, and their guns: TUNNEL's train's and JUNGLE's big
            # flier's are not its first piece's)
            own = [self.stats[m] for m in range(a, a + block[0] * block[1]) if m in self.stats]
            hp = 0 if own[0][0] == 255 else sum(max(1, h) for h, _, _ in own if h != 255)
            paces = [every for _, gun, every in own if 0 < gun < LAUNCHER and every]
            fight = [ev(t, FIGHT, hp, 0, min(127, ticks(min(paces) * self.pace * self.lasts(rec))) if paces else 0)]
            if link:
                (self.standing.add if self.stands(rec) else self.standing.discard)(link)
                self.launching.discard(link)
                self.guns.setdefault(link, set()).update(gun for _, gun, _ in own if gun)
                launching = [(gun, every) for _, gun, every in own if gun >= LAUNCHER and every]
                # (from the middle of a composite, whose first part is the one that launches; two of them 24 apart are
                # its first and second)
                self.launched_at[link] = (((max(p[1] for p in parts) // 2 - parts[0][1]),
                                           (max(p[2] for p in parts) // 2 - parts[0][2])) if isinstance(parts, tuple) else (0, 0))

        def start_y(m):
            # (the spawn event's own speed: the GBC start speed's y for the PC enemy's; on the ground, which the map
            # carries, less the scroll for one the GBC's doesn't)
            own = enemies_of(ep).get(m, {}).get('ymove', 0)
            return max(-128, min(127, sy - own - (0 if not ground or carried else speed)))
        # (its y on the GBC screen: below it rising into view, or wrapped round to above it when it moves down: by
        # its start speed, or with the map; steered towards the ship, or sent up before that, it comes up from there)
        vys = 0 if vy == KEEP else s8(vy)
        ys = gbc_y(c, down=not self.rising and (vys > 0 or (carried and vy != KEEP and vys >= 0)))

        def spawn(m, x_, y_, drift_):
            # (a sky or ground spawn with its top left y_ PC pixels below the PC's top spawn place: from the
            # screen's top, or, past what the top spawn's y reaches, from its bottom: the same place, but at most
            # 190, the line below which the game takes an enemy off at once, tyrian2.c)
            if y_ <= 127:
                type_, d5 = (GROUND if ground else SKY), max(-128, y_)
            else:
                type_, d5 = (BOTTOM_GROUND if ground else BOTTOM_SKY), max(-128, min(0, y_ - BOTTOM_Y))
            return ev(t, type_, m, round(x_) + (27 if ground else 0), start_y(m), d5, 0 if ground else drift_, link,
                      ep=ep)

        def spawns(items, drift_):
            # (an enemy's parts (enemy, x, y) as spawn(), lifted together so that none is made below that line)
            lift = max(0, max(y_ for _, _, y_ in items) - BOTTOM_Y)
            return [spawn(m, x_, y_ - lift, drift_) for m, x_, y_ in items]
        evs = fight
        for j in range(rows):
            for i in range(cols):
                x = SCALE * (b + 16 * i) - 12
                y = round(SCALE * (ys - 16 * j))
                top = round(SCALE * (ys - 16 * (block[1] - 1)))  # (the block's top row: its rows go up)
                if parts == 4:
                    # a 4-part enemy (event 12: the parts d1..d1+3, the layer in d6, part 0 the lower
                    # left one) with its top left corner where the GBC one's is; in the sky it gets
                    # the scroll by its link (event 12 leaves fixedmovey 0)
                    if y + 28 > 127 and ep == "gbc":
                        # (episode 7's own: one record for its four parts, which only event 12 makes)
                        self.notes.append(f"type {a:02x} at clock {t}: episode 7's own 4-part enemy low on the "
                                          f"screen or below it, made at the top spawn's lowest")
                    elif y + 28 > 127:
                        # (low on the screen or below it: its four parts from the screen's bottom, one enemy, as
                        # event 12 places them: part 0 its lower left, 2 and 3 a row up)
                        evs.append(ev(t, OBJECT, 4))
                        evs += spawns([(n + k_, x + dx, y + dy) for k_, (dx, dy) in
                                       enumerate(((0, 28), (24, 28), (0, 0), (24, 0)))], drift)
                        continue
                    evs.append(ev(t, 12, n, round(x) + (27 if ground else 0), start_y(n), min(127, max(-128, y) + 28), 0 if ground else 2, link, ep=ep))
                    if not ground and link and drift:
                        evs.append(ev(t, 19, -99, -99, 0, 0, drift, link))
                elif isinstance(parts, tuple):
                    # a composite: its parts with their offsets from its top left, in one link, centred
                    # on the GBC enemy (its sprite, or the block's pieces)
                    bw, bh = max(w, 16 * block[0]), max(h, 16 * block[1])
                    cx = (SCALE * bw - (max(p[1] for p in parts) + 24)) / 2
                    cy = round((SCALE * bh - (max(p[2] for p in parts) + 28)) / 2)
                    # (one enemy: the engine lets the next events' pieces die together, and alone of the rest of
                    # their link, the GBC group, whose enemies die alone: tyrian2.c gbc_takes_along)
                    evs.append(ev(t, OBJECT, len(parts)))
                    evs += spawns([(m, x + dx + cx, top + cy + dy) for m, dx, dy in parts], drift)
                else:
                    if whole and block != (1, 1):  # (one PC enemy for a block's pieces: centred on them)
                        x += (SCALE * 16 * block[0] - 24) / 2
                        y = top + round((SCALE * 16 * block[1] - 28) / 2)
                    evs.append(spawn(n, x, y, drift))
        # the rest of its start speed by its link, as it is made (alone, with none: the PC enemy's x stays): x, the PC
        # enemy's steps undone, steering towards the ship for 99 (or the PC's undone)
        if link:
            if ground and not carried:
                self.uncarried.add(link)
            else:
                self.uncarried.discard(link)
            if carried and not ground:
                self.carried[link] = t
            else:
                self.carried.pop(link, None)
            # (and when the PC enemy steps sideways by itself: made ahead of its time on a playfield reaching above the
            # screen, tyrian2.c prespawn_events, it has stepped by then)
            if sx or any(d.get('xmove') or d.get('xcaccel') for d in datas):
                evs.append(ev(t, 19, sx, -99, 0, 0, 0, link))
            if any(d.get('xcaccel') or d.get('ycaccel') for d in datas):
                evs.append(ev(t, 20, 0, 0, 0, 0, 0, link))
            steer = (vx == KEEP, vy == KEEP)
            if any(steer) or any(self.steered.get(link, ())) or any(d.get('xaccel') or d.get('yaccel') for d in datas):
                evs.append(ev(t, 55, HOMING if steer[0] else 0, HOMING if steer[1] else 0, 0, 0, 0, link))
            self.steered[link] = steer
            for gun, every in launching[:1]:
                evs += self.launch(t, link, gun, every, last=True)
            for when, left in self.before.pop(g, []):
                if t - when <= 2:
                    evs += self.piece(t, left, g)
        return evs

    def piece(self, t, a, g):
        """A type left out as a piece of its group's enemy (made with it): its gun is that enemy's (DELI CORE's
        crabs launch from the two pieces in their middle)."""
        link = self.links.known(g) if g else None
        _, gun, every = self.stats.get(a, (0, 0, 0))
        if not g or not gun:
            return []
        if not link or self.links.last[link] < t - 2:
            self.before.setdefault(g, []).append((t, a))
            return []
        self.guns.setdefault(link, set()).add(gun)
        if not every:
            return []
        if gun >= LAUNCHER:
            return self.launch(t, link, gun, every, last=True)
        f = min(127, ticks(every * self.pace * (self.slow if link in self.standing else 1)))
        return [ev(t, 31, f, f, f, 0, 1, link)]

    def lasts(self, rec):
        """How much longer than on the GBC a record's enemy is on the screen: what stands on the map as long as the map
        takes (its guns wait as much longer, for as many shots on the way down); 1 for one that flies."""
        return self.slow if self.stands(rec) else 1

    def launch(self, t, link, gun, every, last=False):
        """The enemies of a link launch with a gun, every so many frames (0: no more); last: only the one made last."""
        made = self.launches.get(gun - LAUNCHER)
        if made is None:
            self.notes.append(f"type {gun - LAUNCHER:02x} launched at clock {t}: no PC enemy given (launches.json), left out")
            return []
        ep, n, twin, halves = made
        hp = -(-self.stats[gun - LAUNCHER][0] // (2 if halves else 1))
        vx, vy = self.starts.get(gun - LAUNCHER, (0, 0))
        dx, dy = self.launched_at.get(link, (0, 0))
        wait = min(127, ticks(every * (self.slow if link in self.standing else 1))) if every else 0
        (self.launching.add if every else self.launching.discard)(link)
        return [dict(ev(t, LAUNCH, n, twin, -wait if last else wait, dx, dy, link, ep=ep), hp=max(1, hp),
                     move=[0 if v == KEEP else SPEED_UNIT * s8(v) for v in (vx, vy)],
                     accel=[HOMING if v == KEEP else 0 for v in (vx, vy)])]

    def stands(self, rec):
        """Whether the record's enemy stands on the map (or goes by it alone)."""
        cmd, pc = rec[0], self.types.get(rec[1])
        if pc is None or not (cmd in (3, 4, 0x21, 0x22, 0x23, 0x24) or cmd >= 0x28):
            return False
        return self.ground_of(pc) or not any(v != KEEP and v for v in self.starts.get(rec[1], (0, 0)))

    def one(self, rec, t):
        """One record's events at clock t."""
        links = self.links
        cmd, a, b, c, g = rec
        if cmd in (3, 4) or cmd >= 0x28:
            return self.spawn_events(t, rec)
        if cmd in (0x21, 0x22, 0x23, 0x24):
            evs = self.spawn_events(t, [cmd - (0x1e if cmd < 0x23 else 0x20), a, b, c, g], carried=False)
            return [ev(t, 66, 2 if cmd < 0x23 else 1, len(evs))] + evs if evs else []
        link = links.known(g) if g else None
        if cmd in (0x13, 0x1d):
            if not link:
                return []
            # (99: that way steered towards the ship from its speed then; the other way's steering off, $289c)
            less = self.speed if link in self.uncarried else 0
            evs = [ev(t, 19, -99 if a == KEEP else SPEED_UNIT * s8(a), -99 if b == KEEP else SPEED_UNIT * s8(b) - less, 0, 0, 0, link)]
            steer = (a == KEEP, b == KEEP)
            if any(steer) or any(self.steered.get(link, ())):
                evs.append(ev(t, 55, HOMING if steer[0] else 0, HOMING if steer[1] else 0, 0, 0, 0, link))
            self.steered[link] = steer
            return evs
        if cmd in (0x14, 0x16):
            if not link:
                return []

            def cc(v):
                v = s8(v)
                return 0 if v == 0 else (1 if v > 0 else -1) * max(1, round(abs(v) * FRAME / SPEED_UNIT))
            evs = [ev(t, 20, cc(a), cc(b), 0, 0, 0, link)]
            if c and cmd == 0x14:
                evs.append(ev(t, 27, SPEED_UNIT * s8(c), -99, 0, 0, 0, link))
            return evs
        if cmd == 0x15:
            if not link or not (a or b):
                return []
            return [ev(t, 27, SPEED_UNIT * s8(a) if a else -99, SPEED_UNIT * s8(b) if b else -99, 0, 0, 0, link)]
        if cmd == 0x0e:
            # (a group's gun: a, or with a ff the group's gun c, every b frames; its PC guns at that pace)
            if not link or (a == 0xff and c not in self.guns.get(link, ())):
                return []
            gun = c if a == 0xff else a
            if gun >= LAUNCHER:
                return self.launch(t, link, gun, b)
            if a != 0xff:
                self.guns[link] = {a}
            stop = []
            if a != 0xff and link in self.launching:  # (another gun, or none, in the place of the launching one)
                self.launching.discard(link)
                stop = [ev(t, LAUNCH, d4=link)]
            f = min(255, ticks(b * self.pace * (self.slow if link in self.standing else 1))) if b and gun else 0
            return stop + [ev(t, 31, f, f, f, 0, 1, link)]
        if cmd == 0x0b:
            if not link:
                return []
            new = links.get(a, t)
            for known in (self.steered, self.carried, self.guns, self.launched_at):
                if link in known:
                    known[new] = known[link]
            if link in self.uncarried:
                self.uncarried.add(new)
            return [ev(t, 39, link, new)]
        if cmd == 0x02:
            s = 0 if b == 0xff else max(1, round(4 / (b + 1)))
            # (the sky enemies the map carries at its new speed: those of links made so lately that they may still fly)
            drift = [ev(t, 19, -99, -99, 0, 0, s or -99, l) for l, when in sorted(self.carried.items())
                     if s != self.speed and t - when < 900]
            self.speed = s
            # (backgrounds 2 and 3 at layer 1's speed here; episode.py gives them their original's pace where it
            # makes them)
            return [ev(t, 2, s, s, s)] + drift
        return []


WAVE_GAP = 40           # ticks without a record of a group after which its next enemies are a wave of their own
WAVE_DRIFT = 120        # ... or once its course runs this many clocks beside the map's


class Courses:
    """When the records come by the PC clock. The clock follows the map, and the map doesn't scroll as fast beside the
    enemies' flight as the GBC's: a pixel every 3 frames is 1.33 PC px a tick, which only whole ones can be (1), and a
    map laid 1:1 is 7/6 as long. By the map's clock alone an enemy that turns before the screen's bottom turned a third
    too late: below it, gone (ASTEROID2's and DELIANI's divers). So a wave (a group's enemies made close together, and
    what the script then does to them) starts where the map has it and goes on in the GBC's time. What stands on the
    map keeps its place there."""

    def __init__(self, records, positions, clock, stretch):
        self.at = [(p, r[2] + 1) for r, p in zip(records, positions) if r[0] == 0x02 and r[2] != 0xff]
        self.clock, self.stretch = clock, stretch
        self.waves = {}   # group -> (its first enemies' position, its last record's)
        self.latest = {}  # group -> the clock of its latest event

    def spans(self, p, q):
        """The stretches of positions p to q: (from, to, frames a pixel)."""
        frames = 4
        for at, f in self.at + [(q, 0)]:
            if at > p:
                yield p, min(at, q), frames
                p = at
            if at >= q:
                return
            frames = f

    def slow(self, p):
        """How much longer than the GBC's the map's time is at position p (a pixel of it every f frames there; here so
        many ticks of whole pixels, on a map stretched)."""
        f = next(f for _, _, f in self.spans(p, p + 1))
        return SCALE * self.stretch / (max(1, round(4 / f)) * f * FRAME)

    def course(self, p, q):
        """The clock at q for a wave that started at p."""
        return self.clock(p) + sum((self.clock(b) - self.clock(a)) * f / 4 * max(1, round(4 / f)) / self.stretch
                                   for a, b, f in self.spans(p, q))

    def of(self, rec, p, stands):
        """The record's clock (stands: its enemy stands on the map)."""
        cmd, a, g = rec[0], rec[1], rec[4]
        makes = cmd in (3, 4, 0x21, 0x22, 0x23, 0x24) or cmd >= 0x28
        if not g or not (makes or cmd in (0x0b, 0x0e, 0x13, 0x14, 0x15, 0x16, 0x1d)):
            return round(self.clock(p))
        start, last = self.waves.get(g, (p, p))
        t = self.course(start, p)
        if makes and (stands or abs(t - self.clock(p)) > WAVE_DRIFT or
                      sum((b - q) * f for q, b, f in self.spans(last, p)) * FRAME > WAVE_GAP):
            start, t = p, self.clock(p)
        self.waves[g] = (start, p)
        t = self.latest[g] = max(round(t), self.latest.get(g, 0))
        if cmd == 0x0b:
            self.waves[a], self.latest[a] = (start, p), max(t, self.latest.get(a, 0))
        return t


def translate(records, positions, types, enemies_of, ground_of, start_speed=1, clock=None, sizes=None, translator=None,
              stretch=1):
    """records: the GBC records (lists of 5 bytes) in order, positions their trigger positions;
    types: GBC type -> (episode, enemy, parts: 1, 4 for a 4-part enemy (event 12) or a composite's
    ((enemy, dx, dy), ...), its parts spawned each at its offset) or None (left out); enemies_of(ep) -> that episode's enemy
    data; ground_of((ep, n)) -> True if the PC enemy stands on the ground; clock(position) -> the PC
    clock (default 1.5 x the position); sizes: GBC type -> (width, height) of its sprite in GBC pixels,
    a composite is centred on it (on the block's pieces for a block); translator: a Translator to go on with (its
    links and speed; else a new one); stretch: how much longer the level's map is made afterwards (dictionary.py
    stretch). Returns the events in the order of their time."""
    clock = clock or (lambda p: round(SCALE * p))
    tr = translator or Translator(types, enemies_of, ground_of, start_speed, sizes)
    courses = Courses(records, positions, clock, stretch)
    out = []  # (each record's events, a difficulty's skip before them: they stay together)
    skip, skipped = 0, 0  # (the records a 00 skips, and below which difficulty)
    for i, rec in enumerate(records):
        if rec[0] == 0x00 and not skip:
            skip, skipped = rec[2], rec[1]
            continue
        tr.rising = rises(records, positions, i)
        tr.slow = courses.slow(positions[i])
        evs = tr.one(rec, courses.of(rec, positions[i], tr.stands(rec)))
        if skip:
            skip -= 1
            if evs:
                evs = [ev(evs[0]['t'], 66, skipped, len(evs))] + evs
        if evs:
            out.append(evs)
    tr.rising = False
    out.sort(key=lambda evs: evs[0]['t'])
    return [e for evs in out for e in evs]
