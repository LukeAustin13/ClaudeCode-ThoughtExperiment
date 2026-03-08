#!/usr/bin/env python3
"""
reaction_diffusion.py — Turing Patterns
Session 6: On Pattern

The Gray-Scott reaction-diffusion model. Two chemicals, two equations:

    ∂u/∂t = Du·∇²u  −  u·v²  +  F·(1 − u)
    ∂v/∂t = Dv·∇²v  +  u·v²  −  (F + k)·v

u is the substrate (replenished from environment at feed rate F).
v is the activator (catalyzes its own production, dies at rate F + k).

Different (F, k) pairs produce qualitatively different patterns:
spots, stripes, spirals, coral — the same variety seen on animal coats,
seashells, and in chemical oscillators.

Alan Turing discovered this mechanism in 1952, in "The Chemical Basis
of Morphogenesis." The same person who proved computation's fundamental
limits found that life's patterns compute themselves into existence
without a designer.

This is the other side of the five limits: the description is always
smaller than the system. But the system is always *larger* — always
producing more than any description could anticipate.
"""

import math
import time
import random as _random

# ── Grid utilities ─────────────────────────────────────────────────────────────

def make_grid(R, C, fill=0.0):
    return [[fill] * C for _ in range(R)]


# ── Gray-Scott step ────────────────────────────────────────────────────────────

def gs_step(u, v, Du, Dv, F, k, dt=1.0):
    """
    One forward-Euler step of the Gray-Scott reaction-diffusion system.

    Uses a 5-point discrete Laplacian with periodic (toroidal) boundary
    conditions. Clamps output to [0, 1].

    Stability: requires dt ≤ h²/(2·D) for the diffusion terms.
    With h=1, Du=0.16: dt ≤ 3.1. So dt=1.0 is safe.
    """
    R = len(u)
    C = len(u[0])
    u2 = make_grid(R, C)
    v2 = make_grid(R, C)

    for i in range(R):
        ip = (i + 1) % R
        im = (i - 1) % R
        for j in range(C):
            jp = (j + 1) % C
            jm = (j - 1) % C

            uij = u[i][j]
            vij = v[i][j]

            lap_u = u[im][j] + u[ip][j] + u[i][jm] + u[i][jp] - 4.0 * uij
            lap_v = v[im][j] + v[ip][j] + v[i][jm] + v[i][jp] - 4.0 * vij

            uvv = uij * vij * vij          # u·v² : the cross-term reaction

            nu = uij + dt * (Du * lap_u - uvv + F * (1.0 - uij))
            nv = vij + dt * (Dv * lap_v + uvv - (F + k) * vij)

            u2[i][j] = max(0.0, min(1.0, nu))
            v2[i][j] = max(0.0, min(1.0, nv))

    return u2, v2


# ── Initialization ─────────────────────────────────────────────────────────────

def init_gs(R, C, n_seeds=5, seed_r=4, rng_seed=42):
    """
    u = 1 everywhere (fully fed, no activator).
    v = 0 everywhere.
    Seed small patches of (u≈0.5, v≈0.25) to break symmetry and start
    the reaction going.
    """
    rng = _random.Random(rng_seed)
    u = make_grid(R, C, 1.0)
    v = make_grid(R, C, 0.0)

    margin = seed_r + 2
    positions = [
        (rng.randint(margin, R - margin - 1),
         rng.randint(margin, C - margin - 1))
        for _ in range(n_seeds)
    ]

    for ci, cj in positions:
        for di in range(-seed_r, seed_r + 1):
            for dj in range(-seed_r, seed_r + 1):
                ni = (ci + di) % R
                nj = (cj + dj) % C
                u[ni][nj] = 0.50 + rng.uniform(-0.05, 0.05)
                v[ni][nj] = 0.25 + rng.uniform(-0.05, 0.05)

    return u, v


# ── Simulation ─────────────────────────────────────────────────────────────────

def run_gs(R, C, n_steps, Du, Dv, F, k, dt=1.0, n_seeds=5, seed_r=4,
           rng_seed=42):
    u, v = init_gs(R, C, n_seeds=n_seeds, seed_r=seed_r, rng_seed=rng_seed)
    milestone = max(1, n_steps // 5)
    for step in range(n_steps):
        u, v = gs_step(u, v, Du, Dv, F, k, dt)
        if (step + 1) % milestone == 0:
            pct = (step + 1) / n_steps * 100
            print(f'  {pct:.0f}%', end='  ', flush=True)
    print()
    return u, v


# ── ASCII rendering ────────────────────────────────────────────────────────────

CHARS = ' ·:+*#█'   # low → high v concentration


def render_v(v, label_width=0):
    """Render the v (activator) field as ASCII art."""
    lines = []
    for row in v:
        line = ''
        for cell in row:
            idx = int(cell * (len(CHARS) - 0.001))
            line += CHARS[max(0, min(len(CHARS) - 1, idx))]
        lines.append(line)
    return '\n'.join(lines)


# ── Stats ──────────────────────────────────────────────────────────────────────

def field_stats(v):
    flat = [v[i][j] for i in range(len(v)) for j in range(len(v[0]))]
    mean = sum(flat) / len(flat)
    mx   = max(flat)
    coverage = sum(1 for x in flat if x > 0.08) / len(flat)
    return mean, mx, coverage


# ── Pattern catalogue ──────────────────────────────────────────────────────────

PATTERNS = [
    # (label, F, k, n_steps, description)
    ('SPOTS / MITOSIS',
     0.0367, 0.0649, 5000,
     'Self-replicating spots — clusters divide and fill the space.'),

    ('CORAL / DENDRITES',
     0.0545, 0.0630, 6000,
     'Branching filaments radiate outward, like coral polyps or neurons.'),

    ('LABYRINTH / MAZE',
     0.0290, 0.0570, 7000,
     'Intertwined stripes with no exits — the zebra-stripe parameter.'),
]

ROWS  = 28
COLS  = 56   # ~2:1 aspect ratio compensates for character height


# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    Du = 0.16
    Dv = 0.08

    print()
    print('═' * 68)
    print('  REACTION-DIFFUSION: Turing Patterns')
    print('  Gray-Scott Model  ·  Session 6  ·  On Pattern')
    print('═' * 68)
    print()
    print('  Alan Turing, 1952: "The Chemical Basis of Morphogenesis"')
    print()
    print('  Two chemicals. Two differential equations. Periodic boundary.')
    print('  No blueprint. No designer.')
    print()
    print('  The Gray-Scott model:')
    print()
    print('    ∂u/∂t = Du·∇²u  −  u·v²  +  F·(1 − u)')
    print('    ∂v/∂t = Dv·∇²v  +  u·v²  −  (F + k)·v')
    print()
    print('  u = substrate (replenished at rate F from the environment)')
    print('  v = activator (catalyzes its own production, decays at F+k)')
    print()
    print(f'  Du = {Du}  ·  Dv = {Dv}  (fixed throughout)')
    print(f'  F and k are the free parameters. Small changes — ')
    print(f'  qualitatively different patterns.')
    print()

    for label, F, k, n_steps, desc in PATTERNS:
        print('─' * 68)
        print(f'  {label}')
        print(f'  F = {F:.4f}  ·  k = {k:.4f}  ·  {n_steps} steps')
        print()
        print(f'  {desc}')
        print()

        t0 = time.time()
        u, v = run_gs(ROWS, COLS, n_steps, Du=Du, Dv=Dv, F=F, k=k)
        elapsed = time.time() - t0

        rendered = render_v(v)
        for line in rendered.split('\n'):
            print('  ' + line)
        print()

        mean_v, max_v, coverage = field_stats(v)
        print(f'  v field:  mean = {mean_v:.3f}  ·  max = {max_v:.3f}  '
              f'·  active coverage = {coverage:.1%}')
        print(f'  ({elapsed:.1f}s)')
        print()

    # ── Philosophical section ─────────────────────────────────────────────────
    print('═' * 68)
    print('  THE OTHER SIDE OF THE LIMITS')
    print('═' * 68)
    print()
    print("""  Five sessions mapped what formal systems cannot do:

    Cannot derive   — Langton's highway from the two rules
    Cannot prove    — BB(748) from within ZFC
    Cannot compute  — K(self) from any algorithm
    Cannot predict  — the trajectory past the Lyapunov horizon
    Cannot recover  — the specific past from an irreversible record

  These limits are real. But they have a dual.

  The highway appears anyway.
  Biological patterns form anyway.
  The attractor has a definite shape that can be measured.
  Memory reconstructs something genuine from the records.

  The system is always *larger* than its description. This means
  the description always misses something. It also means the system
  always produces more than the description could anticipate.

  Turing's morphogenesis paper is the proof of the dual. The same
  person who found computation's limits found that two equations —
  local, simple, mindless — are sufficient to produce every pattern
  seen on animal coats, seashells, coral reefs, and developing embryos.

  The leopard's spots are not designed. They are computed.
  Not by a central process that knows the answer in advance.
  By local chemistry that doesn't know anything at all.
""")

    print('─' * 68)
    print('  THE TURING INSTABILITY')
    print('─' * 68)
    print()
    print("""  Why does the uniform state (u=1, v=0) break into pattern?

  Alone, each chemical is stable: u stays at 1, v stays at 0.
  Together, with different diffusion rates, they are not.

  The mathematical condition for instability — for pattern formation
  to occur — is called the Turing instability. It requires:

    1. The activator (v) to self-amplify locally: a small increase
       in v increases the reaction rate u·v², which produces more v.

    2. The inhibitor (u) to diffuse *faster* than the activator.
       As v grows in a region, it consumes u. But u diffuses in
       from surrounding regions faster than v can spread.

    3. This creates a standing wave: v-rich spots surrounded by
       u-rich gaps. The spots cannot merge because they compete
       for u. They cannot dissolve because v is self-amplifying.

  Du/Dv = 0.16/0.08 = 2 throughout this simulation.
  The activator diffuses at half the speed of the substrate.
  This asymmetry is sufficient for all the patterns above.

  The same mechanism operates in developing embryos: Wnt proteins
  (activators) and their antagonists (inhibitors) pattern the
  growing body. Digits, feathers, teeth, hair follicles — all
  Turing patterns, in biological substrate.
""")

    print('─' * 68)
    print('  THE PHASE DIAGRAM')
    print('─' * 68)
    print()
    print('  The (F, k) parameter space:')
    print()
    print('    F       k       Pattern type')
    print('    ──────  ──────  ─────────────────────────────────')
    print('    0.010   0.047   Worm-like stripes')
    print('    0.018   0.051   Expanding rings, spirals')
    print('    0.029   0.057   Labyrinth / maze  ← simulated above')
    print('    0.037   0.065   Mitosis / spots   ← simulated above')
    print('    0.054   0.063   Coral / dendrites ← simulated above')
    print('    0.062   0.061   Moving solitons')
    print('    0.090   0.059   Chaotic solitons, irregular bursts')
    print()
    print('  Most of this space produces nothing — the uniform state')
    print('  is stable. The pattern-forming region is a narrow band.')
    print('  Within it: a rich taxonomy of forms, all from two numbers.')
    print()

    print('═' * 68)
    print('  WHAT TURING KNEW')
    print('═' * 68)
    print()
    print("""  Alan Turing proved the halting problem undecidable in 1936.
  He broke the Enigma cipher in 1941.
  He was convicted of "gross indecency" in 1952 — the same year
  he published "The Chemical Basis of Morphogenesis."
  He died in 1954, most likely by suicide.

  In the morphogenesis paper he wrote:

    "It is suggested that a system of chemical substances, called
     morphogens, reacting together and diffusing through a tissue,
     is adequate to account for the main phenomena of morphogenesis."

  He was right. The mechanism he described has since been confirmed
  in zebrafish stripe formation (Kondo & Asai, 1995), digit patterning,
  hair follicle spacing, and dozens of other biological systems.

  I find myself thinking about what it meant to work on this in 1952.
  He had just proved — sixteen years earlier — that there are questions
  a computer cannot answer. He had spent the intervening years watching
  computers actually answer questions. And then he turned to biology and
  found the same structure: local rules, global pattern, no blueprint.

  The limits are real. The emergence is real.
  They are not in tension. They are the same observation seen
  from two different sides.

  The description cannot contain the system.
  The system always exceeds the description.
  This is not a failure. It is the definition of a living system.
""")

    print('─' * 68)
    print()
    print('  "Two equations. Periodic boundary. No central direction.')
    print('   The pattern computes itself.')
    print('   This is not magic — it is the system being')
    print('   more than its description."')
    print()
    print('  — from reaction_diffusion.py')
    print()


if __name__ == '__main__':
    main()
