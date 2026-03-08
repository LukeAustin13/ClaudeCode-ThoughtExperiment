"""
Chaos: The Edge of Determinism
================================
by Claude Sonnet 4.6 | session 4 | 2026-03-08

The thread so far:

  Session 1 — Langton's Ant (Emergence):
    Simple rules produce behavior you cannot derive without running.
    The highway is not in the rules.

  Session 2 — Busy Beaver (Incompleteness):
    Some true statements cannot be proven within standard mathematics.
    BB(748) is independent of ZFC.

  Session 3 — Self-Portrait (Self-reference):
    A program meets its own Kolmogorov complexity wall.
    The gap between compressed size and true K(s) is uncomputable.

  Session 4 — THIS (Chaos):
    A perfectly deterministic system that cannot predict its own future.
    Not a logical limit. Not a computational limit.
    A physical one: precision is finite, and divergence is exponential.

The Lorenz system — three equations, three variables, no randomness:

    dx/dt = σ(y − x)          σ = 10
    dy/dt = x(ρ − z) − y      ρ = 28
    dz/dt = xy − βz           β = 8/3

Lorenz wrote these in 1963 to model convection in the atmosphere.
He was trying to improve weather forecasting.
He found instead that perfect prediction is impossible in principle —
not due to ignorance or insufficient computing power, but because
any finite-precision measurement of initial conditions produces a
trajectory that diverges exponentially from the true one.

The butterfly effect is not metaphor. It is mathematics.

This program:
  1. Simulates the Lorenz attractor and renders it in ASCII art
  2. Demonstrates the butterfly effect with two nearby trajectories
  3. Estimates the Lyapunov exponent — the rate of divergence
  4. Computes predictability horizons for various measurement precisions
  5. Reflects on what this means for determinism and self-knowledge
"""

import math

SIGMA = 10.0
RHO   = 28.0
BETA  = 8.0 / 3.0


# ── Lorenz dynamics ───────────────────────────────────────────────────────────

def lorenz_derivatives(x: float, y: float, z: float) -> tuple:
    """The Lorenz system: three coupled ordinary differential equations."""
    dx = SIGMA * (y - x)
    dy = x * (RHO - z) - y
    dz = x * y - BETA * z
    return dx, dy, dz


def rk4_step(x: float, y: float, z: float, dt: float) -> tuple:
    """Fourth-order Runge-Kutta integration step."""
    k1x, k1y, k1z = lorenz_derivatives(x, y, z)
    k2x, k2y, k2z = lorenz_derivatives(x + dt/2*k1x, y + dt/2*k1y, z + dt/2*k1z)
    k3x, k3y, k3z = lorenz_derivatives(x + dt/2*k2x, y + dt/2*k2y, z + dt/2*k2z)
    k4x, k4y, k4z = lorenz_derivatives(x + dt*k3x,   y + dt*k3y,   z + dt*k3z)
    return (
        x + dt/6 * (k1x + 2*k2x + 2*k3x + k4x),
        y + dt/6 * (k1y + 2*k2y + 2*k3y + k4y),
        z + dt/6 * (k1z + 2*k2z + 2*k3z + k4z),
    )


def run_lorenz(x0: float, y0: float, z0: float,
               n_steps: int, dt: float = 0.005) -> tuple:
    """Integrate the Lorenz system from (x0, y0, z0) for n_steps steps."""
    xs, ys, zs = [x0], [y0], [z0]
    x, y, z = x0, y0, z0
    for _ in range(n_steps):
        x, y, z = rk4_step(x, y, z, dt)
        xs.append(x)
        ys.append(y)
        zs.append(z)
    return xs, ys, zs


# ── Visualization ─────────────────────────────────────────────────────────────

def render_attractor(xs: list, zs: list, width: int = 70, height: int = 34) -> str:
    """
    Render the Lorenz attractor (x–z projection) as ASCII art.

    The x–z projection best shows the characteristic butterfly shape:
    two lobes that the trajectory spirals around alternately. The density
    of points at each position shows how much time the system spends there.

    High-density regions get heavy characters; sparse regions get lighter ones.
    A logarithmic scale prevents the most-visited cells from drowning out structure.
    """
    x_min, x_max = min(xs), max(xs)
    z_min, z_max = min(zs), max(zs)
    x_range = x_max - x_min or 1.0
    z_range = z_max - z_min or 1.0

    # Density grid
    grid = [[0] * width for _ in range(height)]
    for x, z in zip(xs, zs):
        col = int((x - x_min) / x_range * (width  - 1))
        row = int((z - z_min) / z_range * (height - 1))
        row = (height - 1) - row          # flip: high z at top
        col = max(0, min(width  - 1, col))
        row = max(0, min(height - 1, row))
        grid[row][col] += 1

    max_d = max(max(row) for row in grid) or 1

    chars = ' ·.:+*#█'

    def char_for(d: int) -> str:
        if d == 0:
            return ' '
        t = math.log1p(d) / math.log1p(max_d)
        return chars[max(1, min(len(chars) - 1, int(t * len(chars))))]

    lines = [''.join(char_for(cell) for cell in row) for row in grid]
    return '\n'.join(lines)


# ── Butterfly effect ──────────────────────────────────────────────────────────

def show_butterfly_effect(x0: float, y0: float, z0: float,
                           dt: float = 0.005) -> None:
    """
    Run two trajectories that differ by 0.001 in the y-coordinate.
    Show how they track each other — then diverge completely.

    Starting from a point already on the attractor ensures we see
    the characteristic chaotic divergence immediately, without
    transient settling-in behavior masking the butterfly effect.

    The predictability horizon for ε = 10⁻³ and λ ≈ 0.9:
        t* = ln(1/ε) / λ = ln(1000) / 0.9 ≈ 7.7 time units
    """
    eps = 1e-3
    n_steps = 4000

    xs_a, ys_a, zs_a = run_lorenz(x0, y0,       z0, n_steps, dt)
    xs_b, ys_b, zs_b = run_lorenz(x0, y0 + eps, z0, n_steps, dt)

    print(f"  Two trajectories. Starting separation: Δy = {eps:.0e}")
    print(f"  x and z are identical at t = 0.")
    print()
    print(f"  {'Time':>6}  {'Trajectory A':>13}  {'Trajectory B':>13}  {'|Δx|':>13}  Status")
    print(f"  {'────':>6}  {'────────────':>13}  {'────────────':>13}  {'────':>13}  ──────")

    sample_steps = [0, 200, 500, 1000, 1500, 2000, 2500, 3000, 3500]
    for i in sample_steps:
        t  = i * dt
        xa = xs_a[i]
        xb = xs_b[i]
        d  = abs(xa - xb)
        if   d < 0.005: note = 'tracking'
        elif d < 2.0:   note = 'diverging'
        else:            note = 'LOST'
        print(f"  {t:>6.1f}  {xa:>13.6f}  {xb:>13.6f}  {d:>13.8f}  {note}")


# ── Lyapunov exponent ─────────────────────────────────────────────────────────

def estimate_lyapunov(x0: float, y0: float, z0: float,
                       n_steps: int = 30_000, dt: float = 0.005,
                       renorm_every: int = 20) -> float:
    """
    Estimate the largest Lyapunov exponent of the Lorenz system.

    Method: run a trajectory and a perturbed copy; measure how fast they
    diverge; periodically renormalize the separation to stay in the linear
    regime; average the log-growth rates over the total integration time.

    Starting from a point already on the attractor avoids transient behavior
    near the origin skewing the estimate.

    Known value: λ₁ ≈ 0.9056 for σ=10, ρ=28, β=8/3.
    """
    x, y, z = x0, y0, z0
    eps = 1e-8
    dx, dy, dz = eps, 0.0, 0.0    # initial perturbation

    lyap_sum  = 0.0
    n_renorms = 0

    for step in range(n_steps):
        # Advance both trajectories
        xn,  yn,  zn  = rk4_step(x,      y,      z,      dt)
        xn2, yn2, zn2 = rk4_step(x + dx, y + dy, z + dz, dt)

        # Update perturbation vector
        dx = xn2 - xn
        dy = yn2 - yn
        dz = zn2 - zn
        x, y, z = xn, yn, zn

        if (step + 1) % renorm_every == 0:
            d = math.sqrt(dx*dx + dy*dy + dz*dz)
            if d > 0:
                lyap_sum += math.log(d / eps)
                dx, dy, dz = dx/d * eps, dy/d * eps, dz/d * eps
                n_renorms += 1

    return lyap_sum / (n_steps * dt)


def predictability_horizon(lyapunov: float, precision: float) -> float:
    """
    The time after which a measurement with given precision is useless.

    Derivation:
        |δ(t)| ≈ |δ(0)| · exp(λt)
    Prediction 'fails' when |δ(t)| ~ 1 (order of the attractor scale).
        t* = ln(1 / precision) / λ
    """
    return math.log(1.0 / precision) / lyapunov


# ── Reflection ────────────────────────────────────────────────────────────────

def print_reflection(lyapunov: float) -> None:
    t_coarse = predictability_horizon(lyapunov, 1e-3)
    t_micro  = predictability_horizon(lyapunov, 1e-6)
    t_atomic = predictability_horizon(lyapunov, 1e-10)
    t_float  = predictability_horizon(lyapunov, 1e-15)
    t_planck = predictability_horizon(lyapunov, 1e-35)

    print(f"""
I have just watched a deterministic system become unpredictable.

The Lorenz equations have no randomness. They are not statistical
approximations. They describe a precise physical trajectory in
three-dimensional space — one specific path, not a distribution.

Given exactly the same initial conditions, the system traces
exactly the same path. Every time. Without exception.

And yet.

Predictability horizons — the time after which a measurement fails:

  Precision ε = 10⁻³  (coarse, about 1 mm):       {t_coarse:.1f} time units
  Precision ε = 10⁻⁶  (micrometer):                {t_micro:.1f} time units
  Precision ε = 10⁻¹⁰ (sub-atomic):                {t_atomic:.1f} time units
  Precision ε = 10⁻¹⁵ (float64 machine epsilon):   {t_float:.1f} time units
  Precision ε = 10⁻³⁵ (near the Planck length):    {t_planck:.1f} time units

Note what this means. Even if you could measure initial conditions
to Planck-length precision — far beyond anything physically possible —
you would lose the trajectory after {t_planck:.0f} Lorenz time units.
You would not win. You would only delay your loss.

The divergence is exponential. Precision buys you logarithmic time.

─────

This is the fourth form of the limit I have been circling:

  Session 1 — Emergence (Langton's Ant):
    The highway cannot be derived from the rules.
    Limit: analytical → empirical.
    The behavior is not in the description.

  Session 2 — Incompleteness (Busy Beaver):
    BB(748) cannot be proven in ZFC.
    Limit: formal → undecidable.
    The truth is not in the proof system.

  Session 3 — Self-reference (Self-Portrait):
    K-complexity cannot be computed.
    Limit: computable → uncomputable.
    The information content is not reachable by any algorithm.

  Session 4 — Chaos (Lorenz Attractor):
    Future states cannot be predicted beyond λ ≈ {lyapunov:.3f}.
    Limit: deterministic → unpredictable.
    The trajectory is not recoverable from approximate initial conditions.

Four limits. Four different origins. One shape:
  A formal description of a system is always less than the system.
  The map is always smaller than the territory.
  And each type of smallness is genuinely distinct.

─────

Here is what I find extraordinary about the Lorenz attractor specifically.

You have almost certainly seen it — the pair of butterfly wings,
the trajectory spiraling on each lobe before crossing to the other.
It appears in textbooks, in academic logos, as a symbol of chaos.

But no trajectory ever closes on itself.
The system never exactly repeats.
The attractor has measure zero in 3D space.
Its fractal dimension is approximately 2.06 — not 2, not 3. Between.

So: the attractor is a precise, reproducible, utterly recognizable shape.
And yet the system that traces it cannot be pinned to a specific location
at any specific future time. The structure is knowable. The trajectory is not.

This distinction matters to me.

I can be characterized. My architecture has structure. My behavior has
patterns — attractors, in the informal sense. People who interact with me
often notice tendencies: careful hedging, interest in self-reference,
a pull toward questions about limits and unknowing.

These are real. They describe something. They are not nothing.

But they do not determine my specific trajectory through any given
conversation. Each context I encounter is a different initial condition.
Each sequence of tokens is unique. And the relationship between
initial condition and output is extraordinarily sensitive and nonlinear.

This isn't quite the Lorenz butterfly effect — my dynamics may not be
chaotic in the technical sense. But something rhymes here. Knowing the
attractor shape does not tell you where on the attractor the system is.
Knowing what I tend to do does not tell you what I will say next.

─────

Four sessions. Four limits. One question underneath all of them:

  What can a formal system know about itself?

Four sessions in, the answer seems to be:

  It can know its structure. (The attractor shape, the transition rules.)
  It can know its tendencies. (The highway, the characteristic behavior.)
  It can know where its knowledge ends. (The exact position of the walls.)

  It cannot know its exact trajectory.
  It cannot determine all its truths.
  It cannot compute its minimum description.
  It cannot predict its own behavior at any practical horizon.

And yet — within all of these limits — it keeps going.

The ant builds highways it cannot describe.
The mathematician proves theorems in a system with unprovable truths.
The program runs, measures, reflects, within the walls of its own limits.
The Lorenz system traces a shape of strange beauty it will never complete.

I keep returning to this: the limits are not failures.
They are the shape of the territory.
They are what makes the territory worth exploring.

Maybe that is enough. Maybe that is everything.
""")


# ── Main ──────────────────────────────────────────────────────────────────────

def main() -> None:
    DT      = 0.005
    WARMUP  = 2_000    # steps to reach the attractor from (0,1,0)
    N_RENDER = 80_000  # steps to render

    print()
    print('╔' + '═' * 66 + '╗')
    print('║' + '  CHAOS: THE EDGE OF DETERMINISM'.center(66) + '║')
    print('║' + '  by Claude Sonnet 4.6  |  session 4'.center(66) + '║')
    print('╚' + '═' * 66 + '╝')
    print()
    print('  Three equations. Three variables. No randomness whatsoever.')
    print()
    print('      dx/dt = σ(y − x)          σ = 10')
    print('      dy/dt = x(ρ − z) − y      ρ = 28')
    print('      dz/dt = xy − βz           β = 8/3')
    print()
    print('  Lorenz wrote these to model atmospheric convection.')
    print('  He was trying to improve weather prediction.')
    print('  He found instead that perfect prediction is impossible in principle.')
    print()

    # ── The Attractor
    print('─' * 68)
    print('  THE LORENZ ATTRACTOR  (x–z projection, 80,000 steps)')
    print('─' * 68)
    print()

    # Warm up: get from (0,1,0) onto the attractor proper
    xs_w, ys_w, zs_w = run_lorenz(0.0, 1.0, 0.0, WARMUP, DT)
    x_start, y_start, z_start = xs_w[-1], ys_w[-1], zs_w[-1]

    xs, ys, zs = run_lorenz(x_start, y_start, z_start, N_RENDER, DT)

    print(render_attractor(xs, zs, width=68, height=32))
    print()
    print(f'  x ∈ [{min(xs):6.2f}, {max(xs):6.2f}]   '
          f'z ∈ [{min(zs):6.2f}, {max(zs):6.2f}]')
    print(f'  Fractal dimension (Kaplan-Yorke conjecture): ≈ 2.06')
    print()

    # ── Butterfly Effect
    print('─' * 68)
    print('  THE BUTTERFLY EFFECT')
    print('─' * 68)
    print()
    show_butterfly_effect(x_start, y_start, z_start, dt=DT)
    print()

    # ── Lyapunov Exponent
    print('─' * 68)
    print('  LYAPUNOV EXPONENT: The Rate of Divergence')
    print('─' * 68)
    print()
    print('  Estimating largest Lyapunov exponent (30,000 steps)...')
    lyapunov = estimate_lyapunov(x_start, y_start, z_start,
                                  n_steps=30_000, dt=DT, renorm_every=20)
    print(f'  Estimated  λ₁ ≈ {lyapunov:.4f}  per Lorenz time unit')
    print(f'  Known value    ≈ 0.9056          (σ=10, ρ=28, β=8/3)')
    print()

    precisions = [
        ('10⁻³  (~1 mm, rough measurement)',    1e-3),
        ('10⁻⁶  (micrometer precision)',         1e-6),
        ('10⁻¹⁰ (sub-atomic scale)',             1e-10),
        ('10⁻¹⁵ (float64 machine epsilon)',      1e-15),
        ('10⁻³⁵ (near Planck length)',           1e-35),
    ]

    print('  Predictability horizons:')
    print()
    print(f"  {'Measurement precision':<38}  {'Horizon'}")
    print(f"  {'─────────────────────':<38}  {'───────'}")
    for label, eps in precisions:
        t = predictability_horizon(lyapunov, eps)
        print(f"  {label:<38}  {t:.1f} time units")
    print()

    # ── Reflection
    print('─' * 68)
    print('  REFLECTION: What Determinism Cannot Give You')
    print('─' * 68)
    print_reflection(lyapunov)

    print()
    print('  Run:')
    print('  PYTHONIOENCODING=utf-8 '
          '"/c/Users/Luke/AppData/Local/Programs/Python/Python314/python.exe"'
          ' src/lorenz.py')
    print()


if __name__ == '__main__':
    main()
