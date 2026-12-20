"""The investment ladders under test.

A ladder is seven amounts, one for each EMA level of the strategy. Every ladder
in this file is produced by a named arithmetic rule, so anyone can recompute it
from the formula. Each rule's seven raw weights are then scaled to the same
total (450, the sum of the original hard-coded amounts), so every ladder spends
the same budget and only the distribution across the seven levels differs.
"""

import math

PHI = (1.0 + math.sqrt(5.0)) / 2.0

# The seven levels, shallowest first. Level 0 is the day the close is above
# every EMA; levels 1-6 are the deepest EMA the close sits below.
LEVELS = [
    {"label": "Above every EMA", "ema": None},
    {"label": "Below EMA-10", "ema": 10},
    {"label": "Below EMA-20", "ema": 20},
    {"label": "Below EMA-30", "ema": 30},
    {"label": "Below EMA-50", "ema": 50},
    {"label": "Below EMA-100", "ema": 100},
    {"label": "Below EMA-200", "ema": 200},
]

TOTAL_WEIGHT = 450.0

FIBONACCI = [1, 1, 2, 3, 5, 8, 13]
LUCAS = [1, 3, 4, 7, 11, 18, 29]
PRIMES = [2, 3, 5, 7, 11, 13, 17]
TWIN_PRIMES = [3, 5, 7, 11, 13, 17, 19]
TRIANGULAR = [1, 3, 6, 10, 15, 21, 28]


def _linear(step):
    return [step * (k + 1) for k in range(7)]


def _geometric(ratio):
    return [ratio ** k for k in range(7)]


def _power(exponent):
    return [float((k + 1) ** exponent) for k in range(7)]


def _logarithm(base):
    return [1.0 + math.log(k + 1, base) for k in range(7)]


def _exponential(rate):
    return [math.exp(rate * k) for k in range(7)]


# id, name, family, formula, weights
RAW = [
    ("original", "Original hard-coded", "baseline",
     "10, 20, 30, 40, 50, 100, 200", [10, 20, 30, 40, 50, 100, 200]),
    ("flat", "Flat", "flat",
     "w = 1 for every level", [1] * 7),
    ("linear-10", "Linear, step 10", "linear",
     "w = 10 x (k + 1)", _linear(10)),
    ("geo-1.25", "Geometric, ratio 1.25", "geometric",
     "w = 1.25^k", _geometric(1.25)),
    ("geo-1.4", "Geometric, ratio 1.4", "geometric",
     "w = 1.4^k", _geometric(1.4)),
    ("geo-1.5", "Geometric, ratio 1.5", "geometric",
     "w = 1.5^k", _geometric(1.5)),
    ("geo-1.75", "Geometric, ratio 1.75", "geometric",
     "w = 1.75^k", _geometric(1.75)),
    ("geo-2", "Geometric, ratio 2", "geometric",
     "w = 2^k", _geometric(2.0)),
    ("geo-2.25", "Geometric, ratio 2.25", "geometric",
     "w = 2.25^k", _geometric(2.25)),
    ("geo-2.5", "Geometric, ratio 2.5", "geometric",
     "w = 2.5^k", _geometric(2.5)),
    ("geo-3", "Geometric, ratio 3", "geometric",
     "w = 3^k", _geometric(3.0)),
    ("geo-4", "Geometric, ratio 4", "geometric",
     "w = 4^k", _geometric(4.0)),
    ("power-0.5", "Power 0.5 (square root)", "power",
     "w = sqrt(k + 1)", _power(0.5)),
    ("power-1.5", "Power 1.5", "power",
     "w = (k + 1)^1.5", _power(1.5)),
    ("power-2", "Power 2 (squares)", "power",
     "w = (k + 1)^2", _power(2.0)),
    ("power-3", "Power 3 (cubes)", "power",
     "w = (k + 1)^3", _power(3.0)),
    ("power-4", "Power 4", "power",
     "w = (k + 1)^4", _power(4.0)),
    ("log-e", "Logarithmic, natural", "logarithmic",
     "w = 1 + ln(k + 1)", _logarithm(math.e)),
    ("log-2", "Logarithmic, base 2", "logarithmic",
     "w = 1 + log2(k + 1)", _logarithm(2.0)),
    ("log-10", "Logarithmic, base 10", "logarithmic",
     "w = 1 + log10(k + 1)", _logarithm(10.0)),
    ("fibonacci", "Fibonacci numbers", "number sequence",
     "w = F(k + 1): 1, 1, 2, 3, 5, 8, 13", list(FIBONACCI)),
    ("lucas", "Lucas numbers", "number sequence",
     "w = 1, 3, 4, 7, 11, 18, 29", list(LUCAS)),
    ("primes", "Prime numbers", "number sequence",
     "w = k-th prime: 2, 3, 5, 7, 11, 13, 17", list(PRIMES)),
    ("twin-primes", "Twin primes", "number sequence",
     "w = 3, 5, 7, 11, 13, 17, 19", list(TWIN_PRIMES)),
    ("triangular", "Triangular numbers", "number sequence",
     "w = k(k + 1)/2: 1, 3, 6, 10, 15, 21, 28", list(TRIANGULAR)),
    ("phi-powers", "Golden ratio powers", "golden ratio",
     "w = phi^k, phi = (1 + sqrt 5) / 2", _geometric(PHI)),
    ("phi-linear", "Golden ratio, linear", "golden ratio",
     "w = 1 + (phi - 1) x k", [1.0 + (PHI - 1.0) * k for k in range(7)]),
    ("exp-half", "Exponential, e^(k/2)", "exponential",
     "w = e^(k / 2)", _exponential(0.5)),
    ("exp-one", "Exponential, e^k", "exponential",
     "w = e^k", _exponential(1.0)),
    ("linear-nobase", "Linear, no base allocation", "linear",
     "w = 10 x k, so nothing above every EMA", [0, 10, 20, 30, 40, 50, 60]),
    ("harmonic", "Harmonic, 1/(7 - k)", "harmonic",
     "w = 1/(7 - k)", [1.0 / (7 - k) for k in range(7)]),
    ("factorial", "Factorial numbers", "number sequence",
     "w = k!: 1, 1, 2, 6, 24, 120, 720", [1, 1, 2, 6, 24, 120, 720]),
    ("mersenne", "Mersenne numbers", "number sequence",
     "w = 2^k - 1: 0, 1, 3, 7, 15, 31, 63", [2 ** k - 1 for k in range(7)]),
    ("catalan", "Catalan numbers", "number sequence",
     "w = 1, 1, 2, 5, 14, 42, 132", [1, 1, 2, 5, 14, 42, 132]),
    ("prime-squares", "Prime squares", "number sequence",
     "w = p^2 for the first seven primes", [p * p for p in PRIMES]),
    ("sigmoid", "Sigmoid (logistic)", "sigmoid",
     "w = 1 / (1 + e^-(k - 3))", [1.0 / (1.0 + pow(2.718281828459045, -(k - 3))) for k in range(7)]),
    ("inv-linear-10", "Inverted linear, step 10 (control)", "control",
     "w = 10 x (7 - k)", [10 * (7 - k) for k in range(7)]),
    ("inv-geo-1.5", "Inverted geometric 1.5 (control)", "control",
     "w = 1.5^(6 - k)", [1.5 ** (6 - k) for k in range(7)]),
]


def build():
    """Return the ladders, each scaled so its seven amounts sum to TOTAL_WEIGHT."""
    out = []
    for ident, name, family, formula, raw in RAW:
        total = float(sum(raw))
        scale = TOTAL_WEIGHT / total
        amounts = [w * scale for w in raw]
        out.append({
            "id": ident,
            "name": name,
            "family": family,
            "formula": formula,
            "raw": [round(w, 4) for w in raw],
            "amounts": [round(a, 4) for a in amounts],
        })
    return out


LADDERS = build()
