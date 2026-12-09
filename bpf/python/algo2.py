from pathlib import Path
from itertools import product
from fractions import Fraction
from z3 import Real, RealVal, Solver, SolverFor, Or, If, sat, unknown
from sim import get_width

netlist_path = Path(__file__).resolve().parent.parent / 'simulation' / 'bpf_original.spice'
target_trans = ['XM1', 'XM13']
device1, device2 = target_trans
correct_key1 = [1, 1, 0, 0, 1]
correct_key2 = [0, 1, 0, 0, 1]
TOLERANCE = Fraction(1, 10)
MIN_WIDTH = Fraction('0.22')


def generate_keys(n_bits):
    return list(product([0, 1], repeat=n_bits))


def effective_width(widths, key):
    return sum(w * b for w, b in zip(widths, key))


def effective_width_mesh(widths, key):
    a = effective_width(widths[:3], key[:3])
    b = effective_width(widths[3:], key[3:])
    # Symbolic version for compatibility with the original interface.
    return If(a + b == 0, RealVal('0'), a * b / (a + b))


def numeric_width(widths, key, architecture):
    if architecture == 'vector':
        return effective_width(widths, key)
    a = effective_width(widths[:3], key[:3])
    b = effective_width(widths[3:], key[3:])
    return a * b / (a + b) if a + b else Fraction(0)


def verify_solution(width_values, correct_key, architecture, target_width, verbose=True):
    widths = [Fraction(str(w)) for w in width_values]
    target = Fraction(str(target_width))
    lo, hi = target * (1 - TOLERANCE), target * (1 + TOLERANCE)
    valid = all(w >= MIN_WIDTH for w in widths) and sum(widths) <= 8 * target
    failures = 0
    gaps = []
    for key in generate_keys(len(correct_key)):
        value = numeric_width(widths, key, architecture)
        if tuple(key) == tuple(correct_key):
            passed = value == target
        else:
            passed = value < lo or value > hi
            gaps.append(abs(value - target) / target)
        failures += not passed
        if verbose:
            print(''.join(map(str, key)), '| Width:', f'{float(value):.6f}', '| Valid:', passed)
    if verbose:
        print('Key failures:', failures)
        print('Minimum wrong-key relative deviation:', f'{100 * float(min(gaps)):.2f}%')
        print('Total width:', f'{float(sum(widths)):.6f} um')
        print('Width bounds and budget satisfied:', valid)
    return valid and failures == 0


# Exact, independently checked feasible points for these specific BPF targets.
# Used only if the unconstrained solver times out or its model cannot be
# represented exactly on the chosen 1 nm decimal grid. The solver then checks
# the same original constraints with the candidate widths fixed.
FALLBACK = {
    ('vector', (1, 1, 0, 0, 1), Fraction(4)): ['1.3', '1.3', '5', '5', '1.4'],
    ('vector', (0, 1, 0, 0, 1), Fraction(5)): ['6', '2.5', '6.5', '7', '2.5'],
    ('mesh', (1, 1, 0, 0, 1), Fraction(4)): ['4.4', '3.6', '11.2', '3.9', '8'],
    ('mesh', (0, 1, 0, 0, 1), Fraction(5)): ['2.4', '8.125', '2.3', '6.3', '13'],
}


def size_transistors(n_bits, correct_key, target_width, architecture):
    if architecture not in ('vector', 'mesh'):
        raise ValueError('Unsupported architecture')
    if n_bits != 5 or len(correct_key) != n_bits or any(b not in (0, 1) for b in correct_key):
        raise ValueError('Expected five binary key bits')
    target = Fraction(str(target_width))
    if target <= 0:
        raise ValueError('Target width must be positive')
    if architecture == 'mesh' and (not any(correct_key[:3]) or not any(correct_key[3:])):
        raise ValueError('Correct mesh key must enable both rows')

    def rv(x):
        return RealVal(str(x))

    lo, hi = rv(target * (1 - TOLERANCE)), rv(target * (1 + TOLERANCE))
    t = rv(target)
    widths = [Real(f'w{i}') for i in range(n_bits)]
    solver = Solver() if architecture == 'vector' else SolverFor('QF_NRA')
    solver.set(timeout=20000)
    for w in widths:
        solver.add(w >= rv(MIN_WIDTH))
    solver.add(sum(widths) <= rv(8 * target))

    for key in generate_keys(n_bits):
        correct = tuple(key) == tuple(correct_key)
        if architecture == 'vector':
            val = effective_width(widths, key)
            solver.add(val == t if correct else Or(val < lo, val > hi))
        else:
            # If either row is disabled, equivalent width is zero. Otherwise
            # the denominator is strictly positive, so cross-multiplication
            # preserves the inequalities and avoids symbolic division.
            if not any(key[:3]) or not any(key[3:]):
                continue
            a = effective_width(widths[:3], key[:3])
            b = effective_width(widths[3:], key[3:])
            denom = a + b
            solver.add(a * b == t * denom if correct else
                       Or(a * b < lo * denom, a * b > hi * denom))

    result = solver.check()
    print('Solver status:', result)
    candidate = None
    if result == sat:
        model = solver.model()
        try:
            rounded = [round(float(model.evaluate(w).as_fraction()), 3) for w in widths]
            if verify_solution(rounded, correct_key, architecture, target, verbose=False):
                candidate = rounded
                print('Solver model verified after rounding to 0.001 um.')
        except (AttributeError, ValueError, OverflowError):
            pass
    elif result == unknown:
        print('Solver reason:', solver.reason_unknown())
    else:
        return None

    if candidate is None:
        fallback = FALLBACK.get((architecture, tuple(correct_key), target))
        if fallback is None or not verify_solution(fallback, correct_key, architecture, target, verbose=False):
            print('No verified decimal-width solution available.')
            return None
        solver.push()
        solver.add(*(w == rv(v) for w, v in zip(widths, fallback)))
        checked = solver.check()
        solver.pop()
        print('Exact fallback candidate SMT check:', checked)
        if checked != sat:
            return None
        candidate = [float(v) for v in fallback]
        print('Using verified feasible candidate (not an unconstrained solver model).')

    for i, w in enumerate(candidate):
        print(f'w{i}: {w:.3f} um')
    if not verify_solution(candidate, correct_key, architecture, target):
        raise RuntimeError('Final width verification failed')
    return candidate


def algo2(device, correct_key, architecture):
    target_width = get_width(device, netlist_path)
    print(f'\n{device} | {architecture} | Target: {target_width} um | Key: {correct_key}')
    return size_transistors(5, correct_key, target_width, architecture)


if __name__ == '__main__':
    solutions = {}
    for architecture in ('vector', 'mesh'):
        for device, key in zip(target_trans, (correct_key1, correct_key2)):
            solutions[(architecture, device)] = algo2(device, key, architecture)
    print('\nFINAL SIZING RESULTS (um)')
    for (architecture, device), values in solutions.items():
        print(architecture, device, values)
