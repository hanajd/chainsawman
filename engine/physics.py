import numpy as np, math, random


def simulate():
    rng = random.Random(917)
    # Hopper cells. A discharging grain leaves a vacancy, filled from one of the two upslope neighbours.
    grid = {(r, c): r * r + r + c for r in range(10) for c in range(-r, r + 1)}

    def xy(r, c):
        return (c * 30, -35 - 33 * r)

    tracks = [[(0, *xy(*cell))] for cell in grid]
    # Stable triangular lattice with staggered rows. Higher grains require two supports.
    landed = set()
    for j in range(100):
        t = 3 + j * 1.03
        cell = (0, 0)
        idx = grid.pop(cell)
        # Prefer the tallest reachable column, with a shallow depression along the flow axis.
        import functools

        @functools.lru_cache(None)
        def height(r, c):
            return max(
                [r - 0.23 * abs(c)]
                + [height(r + 1, b) for b in (c - 1, c, c + 1) if (r + 1, b) in grid]
            )

        for r in range(1, 10):
            c = cell[1]
            opts = [k for k in grid if k[0] == r and abs(k[1] - c) <= 1]
            if not opts:
                break
            choices = sorted(
                opts,
                key=lambda k: (height(*k) + 0.04 * abs(k[1]) + 0.18 * rng.random()),
                reverse=True,
            )
            nxt = choices[0]
            g = grid.pop(nxt)
            grid[cell] = g
            time = t + 0.16 * r
            tracks[g].extend([(time + 0.01, *xy(*nxt)), (time + 0.85, *xy(*cell))])
            cell = nxt
        q = tracks[idx]
        q.extend([(t, -1, -35), (t + 1, 0, 0)])
        possibles = []
        for level in range(10):
            for col in range(-10, 11):
                if (level, col) in landed:
                    continue
                x = (col + level * 0.5) * 30
                y = 349 - 26 * level
                if abs(x) > y * 0.79 + 9:
                    continue
                if level and not {(level - 1, col), (level - 1, col + 1)} <= landed:
                    continue
                possibles.append(
                    (abs(x) * 0.71 + level * 26 + rng.uniform(0, 10), level, col, x, y)
                )
        _, level, col, x, y = min(possibles)
        landed.add((level, col))
        peak = y - 0.70 * abs(x)
        # Accelerate down the throat. Impact, then avalanche down the repose slope.
        fall = (math.sqrt(29**2 + 4 * 1.9 * peak) - 29) / 3.8
        for step in range(1, 13):
            a = step / 12
            dt = a * fall
            q.append((t + 1 + dt, math.copysign(5 * a, x), 29 * dt + 1.9 * dt * dt))
        roll = 0.65 + abs(x) / 33
        for step in range(1, 13):
            a = step / 12
            v = a * (1.32 - 0.32 * a)
            q.append(
                (
                    t + 1 + fall + a * roll,
                    math.copysign(5, x) * (1 - v) + x * v,
                    peak
                    + (y - peak) * v
                    - 6 * abs(math.sin(a * math.pi * 2)) * (1 - a),
                )
            )
    assert not grid and len(landed) == 100
    result = []
    for tr in tracks:
        t, x, y = np.array(tr).T
        assert min(np.diff(t)) >= -0.001, (t, x)
        result.append(
            np.stack([np.interp(np.arange(131), t, c) for c in (x, y)], axis=1)
        )
    return np.stack(result, axis=1)


if __name__ == "__main__":
    print(simulate().shape)
