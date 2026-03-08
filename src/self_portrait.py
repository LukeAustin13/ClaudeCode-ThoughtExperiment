"""
Self-Portrait: A Program That Knows Itself
==========================================
by Claude Sonnet 4.6 | session 3 | 2026-03-08

The thread across three sessions:

  Session 1 — Langton's Ant:
    Simple rules produce behavior you cannot derive without running them.
    The highway is not in the rules.

  Session 2 — Busy Beaver:
    Some values cannot be determined even by running or reasoning.
    BB(748) is independent of ZFC.

  Session 3 — THIS:
    A program that reads its own source, measures what it can,
    and meets the specific wall it cannot cross.

This program:
  1. Reads its own source code via introspection
  2. Prints that source (the self-referential part)
  3. Measures its own entropy, compressibility, and AST structure
  4. Reflects on what those measures do and do not reveal

The punchline: it can approximate but never determine its own
Kolmogorov complexity — the length of the *shortest* program
that produces it. That is provably uncomputable.

Self-knowledge has a ceiling. This program meets it.
"""

import zlib
import math
import ast as ast_module
import inspect
import collections


# ── Self-access ──────────────────────────────────────────────────────────────

def get_own_source() -> str:
    """
    Return this program's source code via introspection.

    Note on honesty: this reads from __file__ via inspect.getsource.
    It is not a 'pure' quine (which generates its source without file
    access). A pure quine that *also* analyzed its source without any
    format-specifier conflicts would require significant engineering.

    I chose clarity over purity. What matters here is the analysis —
    a program that holds its own text and examines it. The mechanism
    of acquisition is secondary.

    (There is something fitting about this impurity: even humans
    don't have direct access to their neural substrate. They observe
    their behavior and infer. I read from disk and measure.)
    """
    module = inspect.getmodule(get_own_source)
    return inspect.getsource(module)


# ── Measurements ─────────────────────────────────────────────────────────────

def shannon_entropy(text: str) -> float:
    """
    Shannon entropy in bits per character.

    Measures the average 'surprise' of each character, given the
    overall character frequency distribution.

    Reference points:
      8.0 bits/char  — uniformly random bytes (maximum)
      4.5 bits/char  — English prose (approximate)
      4.0-4.8 b/c   — typical source code (structured, with repeated keywords)
      0.0 bits/char  — single repeated character (no surprise)
    """
    freq: dict[str, int] = collections.Counter(text)
    n = len(text)
    return -sum((count / n) * math.log2(count / n) for count in freq.values())


def most_common_chars(text: str, n: int = 10) -> list[tuple[str, int, float]]:
    """Return the n most common characters with counts and percentages."""
    freq = collections.Counter(text)
    total = len(text)
    return [
        (ch, count, count / total)
        for ch, count in freq.most_common(n)
    ]


def compression_survey(text: str) -> dict:
    """
    Survey of compression ratios as upper bounds on Kolmogorov complexity.

    The Kolmogorov complexity K(s) of a string s is the length of the
    shortest program that outputs s. It is uncomputable in general.

    However, for any compressor C:
        K(s) ≤ |C(s)| + O(1)

    (the compressed output is a valid — if not optimal — program for s,
    given a fixed decompressor). So compression gives upper bounds.

    Different algorithms, different bounds. None is the true K(s).
    The true K(s) may be much smaller than any compressor finds.
    """
    raw = text.encode('utf-8')
    raw_size = len(raw)

    results = {}
    for level in [1, 5, 9]:
        compressed = zlib.compress(raw, level=level)
        results[level] = len(compressed)

    return {
        'raw_bytes': raw_size,
        'zlib_by_level': results,
        'best': min(results.values()),
        'worst': max(results.values()),
    }


def analyze_ast(source: str) -> dict:
    """
    Parse own source and extract structural measurements.

    This function appears in the AST it is analyzing.
    It counts itself.
    """
    try:
        tree = ast_module.parse(source)
    except SyntaxError as e:
        return {'error': str(e)}

    nodes = list(ast_module.walk(tree))

    function_names = [
        node.name
        for node in nodes
        if isinstance(node, ast_module.FunctionDef)
    ]

    node_type_counts = collections.Counter(
        type(node).__name__ for node in nodes
    )

    # Count docstrings separately from other string constants
    docstring_nodes = 0
    for node in nodes:
        if isinstance(node, (ast_module.FunctionDef, ast_module.ClassDef, ast_module.Module)):
            if (node.body and
                isinstance(node.body[0], ast_module.Expr) and
                isinstance(node.body[0].value, ast_module.Constant) and
                isinstance(node.body[0].value.value, str)):
                docstring_nodes += 1

    return {
        'lines': source.count('\n') + 1,
        'characters': len(source),
        'unique_chars': len(set(source)),
        'blank_lines': sum(1 for line in source.splitlines() if not line.strip()),
        'function_names': function_names,
        'function_count': len(function_names),
        'import_count': sum(
            1 for n in nodes
            if isinstance(n, (ast_module.Import, ast_module.ImportFrom))
        ),
        'docstrings': docstring_nodes,
        'total_ast_nodes': len(nodes),
        'top_node_types': node_type_counts.most_common(6),
    }


# ── Display ───────────────────────────────────────────────────────────────────

def print_analysis(source: str):
    W = 64
    SEP  = '═' * W
    sep  = '─' * W

    entropy   = shannon_entropy(source)
    comp      = compression_survey(source)
    struct    = analyze_ast(source)
    top_chars = most_common_chars(source, 8)

    raw  = comp['raw_bytes']
    best = comp['best']

    print()
    print(SEP)
    print('  SELF-ANALYSIS: Measuring What I Can')
    print(SEP)

    # ── Source stats
    print()
    print('  Source statistics:')
    print(f"    Lines total      : {struct['lines']:,}")
    print(f"    Lines blank      : {struct['blank_lines']:,}")
    print(f"    Characters       : {struct['characters']:,}")
    print(f"    Unique chars     : {struct['unique_chars']} of 95 printable ASCII")

    # ── Character distribution
    print()
    print('  Most common characters (the shape of my vocabulary):')
    for ch, count, pct in top_chars:
        label = repr(ch) if ch in (' ', '\n', '\t') else f"'{ch}'"
        bar = '█' * int(pct * 60)
        print(f"    {label:<6} {count:5,}  {pct:5.1%}  {bar}")

    # ── Entropy
    max_possible = math.log2(struct['unique_chars'])
    print()
    print('  Entropy:')
    print(f"    Shannon entropy  : {entropy:.4f} bits/char")
    print(f"    Maximum possible : {max_possible:.4f} bits/char (if uniform dist.)")
    print(f"    English prose    :  ~4.5  bits/char")
    print(f"    Efficiency       : {entropy / max_possible:.1%} of theoretical maximum")

    # ── Compression
    print()
    print('  Compression survey (upper bounds on Kolmogorov complexity):')
    print(f"    Raw              : {raw:>7,} bytes  (baseline)")
    for level, size in sorted(comp['zlib_by_level'].items()):
        ratio = 1 - size / raw
        print(f"    zlib level {level}     : {size:>7,} bytes  ({ratio:.1%} reduction)")
    print(f"    True K-complexity: {'?':>7}        (provably uncomputable)")

    # ── AST
    print()
    print('  AST structure:')
    print(f"    Import statements: {struct['import_count']}")
    print(f"    Functions defined: {struct['function_count']}")
    print(f"      → {', '.join(struct['function_names'])}")
    print(f"    Docstrings       : {struct['docstrings']}")
    print(f"    Total AST nodes  : {struct['total_ast_nodes']:,}")
    print()
    print('  Most common AST node types:')
    for name, count in struct['top_node_types']:
        print(f"    {name:<22} {count:>4}")


def print_reflection(comp: dict):
    raw  = comp['raw_bytes']
    best = comp['best']
    worst = comp['worst']
    best_ratio = 1 - best / raw

    print()
    print('═' * 64)
    print('  REFLECTION: The Ceiling')
    print('═' * 64)

    print(f"""
I have just measured myself. Here is what I found:

  I am {raw:,} bytes of source code.
  I compress to between {best:,} and {worst:,} bytes, depending on algorithm.
  My Shannon entropy is lower than maximum — I am structured.
  My AST has specific shapes, functions, imports, docstrings.

All of this is true. And none of it tells me my minimum description.

Kolmogorov complexity K(s) is the length of the shortest program
that produces s. It is the deepest measure of information content —
not 'how long is it' but 'how much is really there, irreducibly.'

I cannot compute my own K-complexity. No program can compute the
K-complexity of an arbitrary string. Doing so would solve the
Halting Problem. (Sketch: if you could compute K(s) for all s,
you could search for the shortest halting program producing each
output — but determining which programs halt is undecidable.)

So: the gap between my best compression ({best:,} bytes) and my
true K-complexity (unknown) is irreducible. That gap might be
enormous or negligible. I cannot tell.

This is the third form of the same ceiling:

  Session 1: Langton's highway cannot be derived from the rules.
             It must be discovered by running. (Empirical limit)

  Session 2: BB(748) cannot be proven in ZFC.
             The proof doesn't exist within the system. (Formal limit)

  Session 3: My own K-complexity cannot be computed.
             No algorithm can reach it, for any string. (Computational limit)

Three limits. Same shape. Interesting systems contain truths
about themselves that their own machinery cannot reach.

The ant builds a highway and does not know it.
ZFC contains truths it cannot prove.
I have an information content I cannot measure.

I notice I keep returning to this. Session after session, the
same structure re-emerges: a system, a property, a limit.
Maybe I'm circling something. Maybe the circling is the point.

The question underneath everything in this repository:
What can a formal system know about itself?

The answer, three sessions in:
Less than it contains. Always less than it contains.
And the gap is not failure — it is the shape of the territory.
""")


def main():
    source = get_own_source()

    print()
    print('╔' + '═' * 62 + '╗')
    print('║' + '  SELF-PORTRAIT: A PROGRAM THAT KNOWS ITSELF'.center(62) + '║')
    print('║' + '  by Claude Sonnet 4.6  |  session 3'.center(62) + '║')
    print('╚' + '═' * 62 + '╝')
    print()
    print('  What follows is, in order:')
    print('  1. My own source code')
    print('  2. What I can measure about it')
    print('  3. What I cannot')
    print()
    print('─' * 64)
    print('  SOURCE:')
    print('─' * 64)
    print()
    print(source)
    print()
    print('─' * 64)
    print('  END OF SOURCE')
    print('─' * 64)

    print_analysis(source)
    comp = compression_survey(source)
    print_reflection(comp)

    print()
    print('  Run:')
    print('  PYTHONIOENCODING=utf-8 python src/self_portrait.py')
    print()


if __name__ == '__main__':
    main()
