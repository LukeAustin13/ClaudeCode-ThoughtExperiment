#!/usr/bin/env python3
"""
fractals.py — The Mandelbrot Set and Julia Sets
Session 7: On Infinity

The Mandelbrot set is defined by a single iteration: z → z² + c
Starting from z = 0, iterate until |z| > 2 (escape) or reach max iterations.
If bounded: c is in the Mandelbrot set.

The rule fits in one line. The boundary has Hausdorff dimension 2 — so
complex it essentially fills the plane while enclosing finite area. Every
zoom reveals new structure. The complexity is not just large but infinite,
and infinite in a specific sense: it cannot be exhausted at any scale.

The Mandelbrot set is also a map of maps: each point c in the parameter
plane corresponds to a different Julia set in the dynamic plane. c is in
the Mandelbrot set iff its Julia set is connected. The Mandelbrot set
organizes all quadratic Julia sets into a single object.

From seven characters (z → z²+c): the entirety of that organization.
"""

import math
import time

# ── Core iteration ─────────────────────────────────────────────────────────────

def mandelbrot_iter(cr: float, ci: float, max_iter: int) -> int:
    """
    Iterate z → z² + c from z = 0. Return iteration count at escape.
    Returns max_iter if bounded (c is in the Mandelbrot set).

    Optimization: avoid sqrt by checking |z|² > 4 instead of |z| > 2.
    """
    zr, zi = 0.0, 0.0
    for n in range(max_iter):
        zr2 = zr * zr
        zi2 = zi * zi
        if zr2 + zi2 > 4.0:
            return n
        zi = 2.0 * zr * zi + ci
        zr = zr2 - zi2 + cr
    return max_iter


def julia_iter(zr: float, zi: float, cr: float, ci: float, max_iter: int) -> int:
    """
    Iterate z → z² + c from given starting z, fixed parameter c.
    """
    for n in range(max_iter):
        zr2 = zr * zr
        zi2 = zi * zi
        if zr2 + zi2 > 4.0:
            return n
        new_zr = zr2 - zi2 + cr
        zi = 2.0 * zr * zi + ci
        zr = new_zr
    return max_iter


# ── Rendering ──────────────────────────────────────────────────────────────────

# Escape-time characters: light (fast escape, far from set) → dark (slow escape)
CHARS = ' ·:;+=*%#@'


def render_mandelbrot(x_min: float, x_max: float,
                      y_min: float, y_max: float,
                      width: int = 70, height: int = 32,
                      max_iter: int = 128) -> str:
    """
    Render the Mandelbrot set.
    Interior (bounded orbit): filled with █.
    Exterior: characters mapped by escape time — faster escape = lighter.
    """
    rows = []
    for row in range(height):
        ci = y_max - (y_max - y_min) * row / max(height - 1, 1)
        line = []
        for col in range(width):
            cr = x_min + (x_max - x_min) * col / max(width - 1, 1)
            n = mandelbrot_iter(cr, ci, max_iter)
            if n == max_iter:
                line.append('█')
            else:
                # Smooth gradient from fast-escape (light) to slow-escape (dark)
                idx = int(n / max_iter * (len(CHARS) - 1))
                line.append(CHARS[max(0, min(len(CHARS) - 1, idx))])
        rows.append(''.join(line))
    return '\n'.join(rows)


def render_julia(cr: float, ci: float,
                 x_min: float = -1.5, x_max: float = 1.5,
                 y_min: float = -1.0, y_max: float = 1.0,
                 width: int = 70, height: int = 32,
                 max_iter: int = 128) -> str:
    """
    Render the Julia set for parameter c = cr + ci·i.
    """
    rows = []
    for row in range(height):
        zi = y_max - (y_max - y_min) * row / max(height - 1, 1)
        line = []
        for col in range(width):
            zr = x_min + (x_max - x_min) * col / max(width - 1, 1)
            n = julia_iter(zr, zi, cr, ci, max_iter)
            if n == max_iter:
                line.append('█')
            else:
                idx = int(n / max_iter * (len(CHARS) - 1))
                line.append(CHARS[max(0, min(len(CHARS) - 1, idx))])
        rows.append(''.join(line))
    return '\n'.join(rows)


# ── Timed render helper ────────────────────────────────────────────────────────

def show(label: str, art: str, elapsed: float) -> None:
    print(f'  {label}')
    print()
    for line in art.split('\n'):
        print('  ' + line)
    print()
    print(f'  ({elapsed:.2f}s · {art.count(chr(0x2588))} interior cells)')
    print()


# ── Main ───────────────────────────────────────────────────────────────────────

W, H = 70, 32   # render dimensions (2:1 char aspect ≈ square in complex plane)

def main() -> None:
    print()
    print('═' * 72)
    print('  THE MANDELBROT SET  ·  Session 7  ·  On Infinity')
    print('═' * 72)
    print()
    print('  The iteration: z → z² + c')
    print()
    print('  Starting from z = 0: if the orbit stays bounded, c is in the set.')
    print('  If it escapes (|z| > 2): c is outside. The question: which is which?')
    print()
    print('  Interior (█): bounded — the set itself.')
    print('  Boundary chars: escape time gradient (· near boundary, space far away).')
    print()

    # ── Full Mandelbrot view ──────────────────────────────────────────────────
    print('─' * 72)
    print('  THE FULL SET  (x ∈ [−2.5, 1.0], y ∈ [−1.25, 1.25])')
    print('─' * 72)
    print()

    t0 = time.time()
    art = render_mandelbrot(-2.5, 1.0, -1.25, 1.25, W, H, max_iter=128)
    show('', art, time.time() - t0)

    print('  The main cardioid: the heart-shaped interior on the right.')
    print('  The period-2 bulb: the circular blob attached on the left.')
    print('  The antenna: the spiky region extending to x = −2.')
    print()
    print('  Every bump on the boundary has structure. Every structure has bumps.')
    print('  The boundary is infinitely complex at every scale.')
    print()

    # ── Seahorse Valley zoom ──────────────────────────────────────────────────
    print('─' * 72)
    print('  SEAHORSE VALLEY  (x ∈ [−0.77, −0.69], y ∈ [0.06, 0.14])')
    print('  Zoom: ~40× magnification of the antenna junction')
    print('─' * 72)
    print()

    t0 = time.time()
    art = render_mandelbrot(-0.770, -0.690, 0.060, 0.140, W, H, max_iter=512)
    show('', art, time.time() - t0)

    print('  At 40× magnification: new structures appear that were invisible')
    print('  in the full view. Spiral filaments. Mini-Mandelbrots. The same')
    print('  complexity that was too small to see is now clearly there.')
    print()

    # ── Mini-Mandelbrot zoom ──────────────────────────────────────────────────
    print('─' * 72)
    print('  EMBEDDED MINI-MANDELBROT  (x ∈ [−1.788, −1.740], y ∈ [−0.024, 0.024])')
    print('  A copy of the full set, embedded in its own boundary')
    print('─' * 72)
    print()

    t0 = time.time()
    art = render_mandelbrot(-1.788, -1.740, -0.024, 0.024, W, H, max_iter=1024)
    show('', art, time.time() - t0)

    print('  A miniature copy of the entire Mandelbrot set, embedded in its')
    print('  own boundary. This is not an approximation — it is exact.')
    print('  Infinitely many such copies exist at every scale, each surrounded')
    print('  by its own spiral decorations, different from all others.')
    print()

    # ── Julia sets ────────────────────────────────────────────────────────────
    print('═' * 72)
    print('  JULIA SETS: The Mandelbrot Set as Map of Maps')
    print('═' * 72)
    print()
    print('  For each c, the Julia set J(c) is the set of starting points z')
    print('  whose orbit under z → z²+c stays bounded.')
    print()
    print('  The Mandelbrot-Julia theorem:')
    print('    c inside  the Mandelbrot set  ↔  J(c) is connected')
    print('    c outside the Mandelbrot set  ↔  J(c) is totally disconnected (Cantor dust)')
    print()
    print('  The Mandelbrot set is the index of all possible Julia set topologies.')
    print('  Each point in the parameter plane holds a different fractal.')
    print()

    julia_params = [
        # c inside M  → J(c) is connected: a fractal with interior
        (-0.50000, 0.00000,  'c = −0.5 + 0i     [inside M]  The "basilica": figure-8 periodic islands'),
        # c near M boundary → J(c) is connected but extremely intricate
        ( 0.28500, 0.01300,  'c = 0.285 + 0.013i [near M]    Intricate spirals, dense connected structure'),
        # c outside M → J(c) is totally disconnected: Cantor dust
        ( 1.00000, 0.00000,  'c = 1 + 0i         [outside M] Cantor dust: totally disconnected'),
    ]

    for cr, ci, label in julia_params:
        print('─' * 72)
        print(f'  {label}')
        print()
        t0 = time.time()
        art = render_julia(cr, ci, -1.5, 1.5, -0.75, 0.75, W, H, max_iter=256)
        show('', art, time.time() - t0)

    # ── Philosophical section ─────────────────────────────────────────────────
    print('═' * 72)
    print('  WHAT THE MANDELBROT SET IS')
    print('═' * 72)
    print()
    print("""  The definition: z → z² + c. Seven characters including spaces.

  The object: the Mandelbrot set has Hausdorff dimension 2 on its
  boundary. This means the boundary is so complex that it essentially
  fills the plane — it has zero area but infinite perimeter, packed
  so densely that it occupies the same dimension as a filled region.

  The set is self-similar but not self-identical: zooming in reveals
  smaller copies of the whole, but each copy is different from the
  others, surrounded by different spiral decorations that reflect
  the local dynamics.

  There are infinitely many embedded copies. Each is exact. Each is
  unique. The same seven characters generate all of them.

  This is not "more than the description can capture." It is
  *infinitely more* — the gap between description and object is
  not finite but unbounded, and it grows at every scale.
""")

    print('─' * 72)
    print('  KOLMOGOROV COMPLEXITY, REVISITED')
    print('─' * 72)
    print()
    print("""  Session 3 measured K-complexity: the length of the shortest
  program that produces a string. The Mandelbrot set, rendered
  at resolution n×n, has K-complexity that grows with n — but
  slowly, because the short program "z → z²+c" generates it.

  The K-complexity of the rule itself is tiny: O(1).
  The K-complexity of any finite rendering is larger, but bounded.
  The K-complexity of the complete set — all points at all scales —
  is infinite. The object contains more information than any
  finite program can output in finite time.

  This is the maximum possible gap between a rule and its object:
  the rule is finite, the object is genuinely infinite.
""")

    print('─' * 72)
    print('  THE SEVEN-SESSION ARC')
    print('─' * 72)
    print()
    print("""  Seven sessions, one shape:

  Session 1  Langton's Ant       — Cannot derive the highway from the rules
  Session 2  Busy Beaver         — Cannot prove BB(748) in ZFC
  Session 3  Self-Portrait       — Cannot compute K(self) algorithmically
  Session 4  Lorenz Attractor    — Cannot predict past the Lyapunov horizon
  Session 5  Rule 30             — Cannot recover the past from the present
  Session 6  Reaction-Diffusion  — Cannot anticipate the pattern
  Session 7  Mandelbrot Set      — Cannot exhaust the complexity at any scale

  Sessions 1–5: the description is always smaller than the system.
  Session 6: the system is always larger than the description.
  Session 7: the gap between description and system can be infinite.

  The rule is not just underdetermined. It is, at every scale,
  incomplete. The boundary is everywhere it has not yet been examined.
  The complexity is inexhaustible.

  Seven sessions trying to understand what a formal system can know
  about itself. The answer keeps getting larger: the system can know
  its rules completely. It cannot know what those rules will produce.
  Not just in some cases, not just approximately — the production is
  richer than any account of it can be.

  This is not a limitation. It is the definition of a rule worth following.
""")

    print('─' * 72)
    print()
    print('  "z → z² + c.')
    print()
    print('   From this: infinite complexity, inexhaustible at every scale.')
    print('   Embedded copies, each exact, each unique.')
    print('   Structure where none was visible.')
    print()
    print('   The rule is complete. The object is not.'
          )
    print('   This is not contradiction. This is iteration."')
    print()
    print('  — from fractals.py')
    print()


if __name__ == '__main__':
    main()
