"""Exercise stroke play, nine holes and saved rankings in the actual ROM."""

from io import BytesIO
from math import dist
import os
import sys
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

from pyboy import PyBoy


# Approved closing-four shot sheet: signed two-degree clicks from each
# starting aim, then from the engine's automatic aim at each new lie.
# Tee, ace turn, (contact, inward normal) pairs, par taps (turn, rest), finish turn.
CLOSING = [
    ((74,119), 3, [((32,81),(1,0))], [(0,(49,101))], 0),
    ((65,41), -4, [((66,83),(1,-1)),((90,83),(-1,1))], [(0,(61,70)),(-14,(87,85))], 1),
    ((38,113), -45, [((38,56),(1,1))], [(0,(68,113))], 0),
    ((89,121), -90, [((82,129),(0,-1)),((42,73),(1,0)),((72,31),(0,1))], [(0,(106,96)),(13,(106,66))], 0),
]
ACE_TURNS = [-6, 7, 14, 13, -36] + [row[1] for row in CLOSING]


def playtest(rom):
    # A real power cycle should keep completed rounds. Isolate the test save.
    with TemporaryDirectory() as tmp:
        cart = Path(tmp) / rom.name
        copyfile(rom, cart)
        run_rounds(cart)
        check_legacy_save(cart, False)
        check_legacy_save(cart, True)


def run_rounds(cart):
    def boot():
        game = PyBoy(str(cart), window="null", sound_emulated=False)
        game.set_emulation_speed(0)
        game.tick(180)
        game.button("start")
        game.tick(80)
        return game

    game = boot()
    first_tee, second_tee = (69, 129), (93, 126)

    def tap(button, frames=2):
        game.button_press(button)
        game.tick(frames)
        game.button_release(button)
        game.tick(4)

    def aim(button, count):
        for _ in range(count):
            tap(button)

    def ball():
        sprite = game.get_sprite(0)
        return (sprite.x + 3, sprite.y + 8) if sprite.on_screen else None

    def putt(full=True):
        tap("a", 32 if full else 2)
        path = []
        for _ in range(190):
            game.tick()
            path.append(ball())
        return path

    def next_screen():
        tap("a")
        game.tick(120)

    def checkpoint():
        snapshot = BytesIO()
        game.save_state(snapshot)
        return snapshot

    def restore(snapshot):
        snapshot.seek(0)
        game.load_state(snapshot)

    def tile(x, y, bank=0):
        game.memory[0xff4f] = bank
        value = game.memory[0x9800 + y * 32 + x]
        game.memory[0xff4f] = 0
        return value

    def number(x, y, base):
        result = ""
        while tile(x, y, 1) & 8 and base <= tile(x, y) < base + 10:
            result = str(tile(x, y) - base) + result
            x -= 1
        return int(result)

    def capture(name):
        if directory := os.getenv("PARK_PLAYTEST_CAPTURES"):
            game.screen.image.save(Path(directory) / f"{name}.png")

    def stable():
        before = game.screen.image.tobytes()
        game.tick(180)
        assert game.screen.image.tobytes() == before, "Results must wait for a button"

    def check_hud_space():
        # BG tiles are shared across the whole map. A scenery tile that also
        # backs the HUD acquires changing letters whenever the player shoots.
        for y in range(2, 18):
            for x in range(20):
                assert not (tile(x, y, 1) & 8 and 128 <= tile(x, y) < 152), (x, y)

    def finish_park_holes(par_route=False):
        for n, tee, turn in [(3, (49,119), 14), (4, (93,119), 13), (5, (64,36), -36)]:
            next_screen()
            assert ball() == tee, (n, ball())
            check_hud_space()
            capture(f"hole-0{n}")
            if par_route:
                at_tee = checkpoint()
                assert putt()[-1] is not None, f"Hole {n} allows a straight shot"
                restore(at_tee)
                if n == 3:
                    # The guide disappears at the planter rim. A two-bank
                    # route uses the planter itself as its first contact.
                    assert sum(game.get_sprite(j).on_screen for j in range(1,7)) < 6
                    aim("right", 10)
                    path = putt()
                    assert path[-1] is None
                    for contact in [(69,99), (95,125)]:
                        assert min(dist(p, contact) for p in path if p) <= 3
                    restore(at_tee)
                    aim("right", 16)
                    assert putt()[-1] == (49,31)
                elif n == 4:
                    aim("right", 25)
                    assert putt(full=False)[-1] == (110,94)
                else:
                    aim("left", 27)
                    assert putt(full=False)[-1] == (90,50)
                    aim("right", 21)
                    assert putt(full=False)[-1] == (66,67)
            else:
                aim("right" if turn > 0 else "left", abs(turn))
            path = putt()
            assert path[-1] is None, n
            if n == 4:
                crossing = [x for p in path if p for x,y in [p] if 73 <= y <= 86]
                assert crossing and all(89 <= x <= 107 for x in crossing), crossing
            if n == 5 and not par_route:
                for corner in [(79,38), (85,74), (63,70)]:
                    assert min(dist(p,corner) for p in path if p) <= 4, corner
        game.tick(100)
        return [2,2,3] if par_route else [1,1,1]

    def check_obstacle(n):
        # The approved dock, bridge entrance, diamond and keep must turn a
        # misplaced shot even when neither solution needs that face.
        turn, rest = {6: (27, (61,102)), 7: (-8, (51,52)),
                      8: (-22, (51,103)), 9: (-22, (101,108))}[n]
        start = checkpoint()
        aim("right" if turn > 0 else "left", abs(turn))
        if n != 8:
            assert not game.get_sprite(6).on_screen, (n, "Guide crosses timber")
        assert putt(full=n == 8)[-1] == rest, (n, ball())
        restore(start)

    def finish_closing(par_route):
        scores = []
        for n, (tee, ace, contacts, taps, finish) in enumerate(CLOSING, 6):
            next_screen()
            assert ball() == tee, (n, ball())
            check_hud_space()
            capture(f"hole-0{n}")
            if par_route:
                check_obstacle(n)
                for turn, rest in taps:
                    aim("right" if turn > 0 else "left", abs(turn))
                    assert putt(full=False)[-1] == rest, (n, rest, ball())
            turn = finish if par_route else ace
            aim("right" if turn > 0 else "left", abs(turn))
            path = putt()
            if not par_route:
                visible = [p for p in path if p]
                for point, (nx, ny) in contacts:
                    hit = min(range(len(visible)), key=lambda i: dist(visible[i], point))
                    assert dist(visible[hit], point) <= 3, (n, point, visible[hit])
                    # A pass through the rail also gets close. Both sides of the
                    # turn must be farther into the turf along the face normal.
                    assert 2 <= hit < len(visible)-2, (n, point, hit)
                    x, y = visible[hit]
                    for u, v in (visible[hit-2], visible[hit+2]):
                        assert (u-x)*nx + (v-y)*ny > 0, (n, point, (x,y), (u,v))
                    visible = visible[hit+1:]
            assert path[-1] is None, (n, par_route, path[-1])
            scores.append(len(taps) + 1 if par_route else 1)
        game.tick(100)
        return scores

    def check_card(first, second, board, player, prefill="AAA", initials="GJW", par_route=False):
        scores = [first, second] + finish_park_holes(par_route) + finish_closing(par_route)
        rows = (*range(5,14),15)
        assert [number(9, y, 64) for y in rows] == [2,3,2,2,3,2,3,2,3,22]
        assert [number(17, y, 64) for y in rows] == scores + [sum(scores)]
        stable()
        capture("summary")
        next_screen()
        if player is not None:
            assert tile(4, 8, 1) == 13, "First initial must be selected"
            # B returns to the previous slot and a held A only confirms one letter.
            tap("a", 24)
            assert tile(9, 8, 1) == 13
            tap("b")
            assert tile(4, 8, 1) == 13
            for index, (old, new) in enumerate(zip(prefill, initials)):
                distance = (ord(new) - ord(old)) % 26
                aim("up" if distance <= 13 else "down", min(distance, 26-distance))
                if index == 2:
                    capture("initials")
                tap("a")
            game.tick(40)
        for i in range(5):
            y = 7 + 2*i
            assert tile(2, y) - 104 == i+1
            if i == player:
                assert tile(1, y) == 104+37, "New entry needs a visible pointer"
            assert tile(2, y, 1) == (13 if i == player else 12)
            if i >= len(board):
                assert tile(6, y) == 104+36 and tile(17, y) == 104+36
                continue
            name, score = board[i]
            assert "".join(chr(tile(6+j, y)-104-10+65) for j in range(3)) == name
            assert number(17, y, 104) == score
        stable()
        if len(board) == 5 and player is not None:
            capture("records")

    def finish_second():
        assert ball() == second_tee
        aim("right", 7)
        assert putt()[-1] is None
        game.tick(100)

    try:
        assert ball() == first_tee
        tee_state = checkpoint()
        direct = putt()
        assert direct[-1] not in (None, first_tee)
        assert any(108 <= x <= 111 and 74 <= y <= 78 for x, y in direct)
        restore(tee_state)

        # Tap is short, hold fires only on release, and the next putt starts at rest.
        short_rest = putt(full=False)[-1]
        assert 25 < ((short_rest[0]-69)**2 + (short_rest[1]-129)**2)**0.5 < 33
        game.button_press("a")
        game.tick(90)
        assert ball() == short_rest
        game.button_release("a")
        game.tick(10)
        assert ball() not in (short_rest, first_tee)
        tap("b")
        assert ball() == first_tee
        restore(tee_state)

        # A close miss can be tapped in from its new lie. Play through to read the score.
        aim("left", 8)
        wide = putt()
        assert 9 < min((x-134)**2 + (y-44)**2 for x, y in wide) <= 64
        assert wide[-1] == (139, 40)
        assert putt(full=False)[-1] is None
        tap("b")
        assert ball() is None, "Re-tee must not reopen a completed hole"
        next_screen()

        hole_two = checkpoint()
        blocked = putt()
        assert blocked[-1] is not None
        assert any(82 <= x <= 85 and 109 <= y <= 113 for x, y in blocked)
        restore(hole_two)

        # The elbows also allow two short positional putts and a finish for par.
        aim("right", 16)
        assert putt(full=False)[-1] == (93, 96)
        setup = putt(full=False)[-1]
        assert 69 <= setup[0] <= 75 and 71 <= setup[1] <= 77
        assert putt()[-1] is None
        game.tick(100)
        check_card(2, 3, [("GJW", 22)], 0, par_route=True)
        restore(hole_two)

        # A slightly wide first putt still leaves a playable tap-in.
        aim("right", 8)
        near = putt()[-1]
        assert near is not None and 9 < (near[0]-41)**2 + (near[1]-42)**2 <= 160
        assert putt(full=False)[-1] is None
        restore(hole_two)

        # Sweep every angle; every ace must visit the aqueduct rail and the
        # opposite timber face in that order before arriving at the cup.
        wins = []
        for click in range(180):
            heading = checkpoint()
            path = putt()
            if path[-1] is None:
                visible = [p for p in path if p is not None]
                first = next(i for i, (x, y) in enumerate(visible) if 68 <= x <= 76 and 64 <= y <= 67)
                assert any(46 <= x <= 54 and 80 <= y <= 85 for x, y in visible[first + 1:])
                x, y = visible[-1]
                assert (x-41)**2 + (y-42)**2 <= 36
                wins.append(click)
            restore(heading)
            tap("right")
        assert wins == [6, 7], wins
        restore(hole_two)
        finish_second()
        check_card(2, 1, [("GJW", 10)], 0)
        game.stop(save=True)
        game = boot()

        # Beat the previous round after a cold boot. The lower total must rank first.
        aim("left", 6)
        path = putt()
        visible = [p for p in path if p is not None]
        hit = min(range(len(visible)), key=lambda i: visible[i][1])
        bank_x, bank_y = visible[hit]
        assert 114 <= bank_x <= 118 and 30 <= bank_y <= 32
        assert visible[hit-3][1] > bank_y and visible[hit+3][1] > bank_y
        assert path[-1] is None
        next_screen()
        finish_second()
        check_card(1, 1, [("ACE", 9), ("GJW", 10)], 0, "GJW", "ACE")

        # Re-tee while rolling. The shot still counts, and replay starts at zero.
        next_screen()
        assert ball() == first_tee
        aim("left", 6)
        tap("a", 32)
        game.tick(5)
        assert ball() != first_tee
        tap("b")
        assert ball() == first_tee
        assert putt()[-1] is None
        next_screen()
        finish_second()
        check_card(2, 1, [("ACE", 9), ("GJW", 10), ("PIP", 10)], 2, "ACE", "PIP")

        # Fill the board, miss the cutoff, then displace the worst round.
        expected = [("ACE", 9), ("GJW", 10), ("PIP", 10)]
        last = "PIP"
        for extra, initials in [(3, "KIT"), (4, "BOB"), (5, None), (4, None), (0, "GJW")]:
            next_screen()
            for _ in range(extra):
                putt(full=False)
                tap("b")
            aim("left", 6)
            assert putt()[-1] is None
            next_screen()
            finish_second()
            rank = sum(score <= extra+9 for _, score in expected)
            if initials:
                expected.insert(rank, (initials, extra+9))
                expected = expected[:5]
            check_card(extra + 1, 1, expected, rank if initials else None, last, initials)
            if initials:
                last = initials
        print(f"Passed all nine tees, planter rebounds, train passage, the triple bank, eight closing routes, nine-hole scorecards, short follow-up, full bank, re-tee scoring, replay, local records after power cycle, and {len(wins)} two-bank angles.")
    finally:
        game.stop(save=False)


def check_legacy_save(cart, five_hole):
    # Preserve the original cartridge's two-hole totals, including v1 and v2.
    # The last player's initials survive an interrupted entry and a generation wrap.
    import struct
    ram = bytearray(32768)
    bank = 3 * 8192
    ram[bank:bank+13] = struct.pack("<BBB5H", 0xc5, 1, 0, 3, 4, 6, 7, 9)
    for slot, name in enumerate((b"OLD", b"PIP")):
        offset = bank + 64 + slot*31
        record = struct.pack("<H3s", 2, name)
        ram[offset:offset+31] = bytes((0xc5,2,(slot-1)%256)) + record*5 + name
    if five_hole:
        for slot, name in enumerate((b"OLD", b"ACE")):
            offset = bank + 256 + slot*31
            record = struct.pack("<H3s", 5, name)
            ram[offset:offset+31] = bytes((0xc5,3,(slot-1)%256)) + record*5 + name
    save = Path(str(cart) + ".ram")
    save.write_bytes(ram)
    # Boot once per entry. The third confirmed tie must load both earlier
    # scores and change the second slot's YCE to XCE, not restart from ACE.
    names = ["ZCE", "YCE", "XCE"] if five_hole else ["OIP"]
    for count in range(len(names) + 1):
        game = PyBoy(str(cart), window="null", sound_emulated=False)
        game.set_emulation_speed(0)
        def tap(button, held=2):
            game.button_press(button)
            game.tick(held)
            game.button_release(button)
            game.tick(8)
        try:
            game.tick(180)
            tap("start")
            game.tick(100)
            for turn in ACE_TURNS:
                for _ in range(abs(turn)):
                    tap("right" if turn > 0 else "left")
                tap("a",32)
                game.tick(270)
                tap("a")
                game.tick(120)
            tap("down")
            if count:
                for _ in range(3):
                    tap("a")
                game.tick(45)
                start = 0x9800 + 32*7
                for rank, name in enumerate(names[:count]):
                    row = start + 64*rank
                    letters = list(game.memory[row+6:row+9])
                    assert letters == [104+10+ord(c)-65 for c in name], (count, rank, name, letters)
                    assert game.memory[row+17] == 104+9
                assert game.memory[start+64*count+17] == 104+36, "Shorter totals leaked into the board"
        finally:
            game.stop(save=True)
        data = save.read_bytes()
        assert data[bank:bank+512] == ram[bank:bank+512], "Overwrote legacy scores"
        for slot in range(2):
            assert (data[bank+512+31*slot] == 0xc5) == (count > slot), (count, slot)
    print(f"Passed {5 if five_hole else 2}-hole save isolation, generation wrap, interrupted entry and initials carry-over.")


if __name__ == "__main__":
    playtest(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "build" / "CrazyShot.gbc")
