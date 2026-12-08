import matplotlib.pyplot as plt
from solution import *
def get_neighbors(a, b, c):
    points = [
        ('a+1', ((a + 1) % b, b, c)),
        ('a-1', ((a - 1) % b, b, c)),
        ('c+1', (a, b, (c + 1) % b)),
        ('c-1', (a, b, (c - 1) % b)),
        ('b+1', (a, b + 1, c))
    ]
    if b > 2:
        points.append(('b-1', (a % (b - 1), b - 1, c % (b - 1))))
    return points

def sensitivity(p, q, counter=count_iter):
    delta = 0
    for i in range(3):
        change = abs(q[i] - p[i]) / max(abs(p[i]), 1)
        delta = max(delta, change)
    if delta == 0:
        return None
    n = counter(*p)
    new_n = counter(*q)
    return abs(new_n - n) / max(n, 1) / delta


def condition_number(a, b, c, counter=count_iter):
    biggest = 0
    p = (a, b, c)
    for name, q in get_neighbors(a, b, c):
        s = sensitivity(p, q, counter)
        if s is not None and s > biggest:
            biggest = s
    return biggest

if __name__ == '__main__':
    tests = [(2, 7, 4, 2), (2, 7, 3, 0), (3, 11, 1, 3), (0, 7, 0, 6), (0, 7, 1, 1)]
    rows = []

    for a, b, c, expected in tests:
        values = [f(a, b, c) for f in [count_naive, count_fastpow, count_iter]]
        assert values == [expected] * 3
        rows.append([a, b, c] + values)

    print(*['a', 'b', 'c', 'naive', 'fastpow', 'iter'])
    for row in rows:
        print(*row)
    jumps = []

    for change in ['c+1', 'a+1', 'a-1', 'b+1', 'b-1']:
        rows = []
        for b in [7, 11, 13, 17]:
            for a in [2, 3, 5]:
                best = None
                for c in range(b):
                    p = (a, b, c)
                    q = dict(get_neighbors(*p))[change]
                    n, new_n = count_iter(*p), count_iter(*q)
                    row = [a, b, c, q, n, new_n]
                    if best is None or abs(new_n - n) > abs(best[-1] - best[-2]):
                        best = row
                    if change == 'c+1' and n != new_n and len(jumps) < 3:
                        jumps.append([p, q, n, new_n])
                rows.append(best)
        print(change)
        print(*['a', 'b', 'c', 'p_new', 'N', 'N_new'])
        for row in rows:
            print(*row)
        print()
    print('3 скачка по c:')

    print(*['p', 'p_new', 'N', 'N_new'])
    for row in jumps:
        print(*row)
    points = [(2, 7, 4), (2, 7, 3), (3, 11, 1), (0, 7, 0), (0, 7, 1),
              (5, 13, 2), (3, 17, 1), (2, 11, 0), (5, 7, 6), (3, 13, 3)]
    rows = [[p, count_iter(*p), round(condition_number(*p), 6)] for p in points]

    print(*['p', 'N', 'kappa'])
    for row in rows:
        print(*row)
    print('максимум:', max(rows, key=lambda r: r[2]))
    rows = []

    for p in [(2, 7, 0), (2, 7, 3), (2, 7, 5)]:
        for _, q in get_neighbors(*p):
            if count_iter(*p) == 0 and count_iter(*q) > 0:
                rows.append([p, q, count_iter(*p), count_iter(*q),
                             '+inf', sensitivity(p, q)])
                break

    print(*['p', 'p_new', 'N', 'N_new', 'S_strict', 'S_reg'])
    for row in rows:
        print(*row)
    histogram = [0] * 51
    fractions = []
    max_kappa = -1
    max_point = None
    stable = None

    for b in range(2, 51):
        changed = 0
        for a in range(b):
            for c in range(b):
                n = count_iter(a, b, c)
                histogram[n] += 1
                kappa = condition_number(a, b, c)
                if kappa > 0:
                    changed += 1
                elif b > 2 and stable is None:
                    stable = (a, b, c)
                if kappa > max_kappa:
                    max_kappa = kappa
                    max_point = (a, b, c)
        fractions.append(changed / (b * b))
    print('всего точек:', sum(histogram))
    print('N = 0:', histogram[0])
    print('N >= 2:', sum(histogram[2:]))
    print('максимум:', max_kappa, 'в точке', max_point)
    print('устойчивая точка:', stable)

    for name, q in get_neighbors(*stable):
        print(name, q, 'N =', count_iter(*q))
    plt.bar(range(51), histogram)
    plt.xlabel('N')
    plt.ylabel('кол-во точек')
    plt.tight_layout()
    plt.savefig('distribution.png')
    plt.close()
    plt.plot(range(2, 51), fractions)
    plt.xlabel('b')
    plt.ylabel('доля точек с изменением N')
    plt.tight_layout()
    plt.savefig('changed_fraction.png')
    plt.close()
    rows = []

    for b in [7, 1000, 100000]:
        for a, c in [(0, 0), (1, 1), (2, 1)]:
            values = [f(a, b, c) for f in (count_sp_naive, count_sp_fastpow, count_sp_iter)]
            assert values[0] == values[1] == values[2]
            rows.append([a, b, c] + values)

    print(*['a', 'b', 'c', 'naive', 'fastpow', 'iter'])
    for row in rows:
        print(*row)

    b0 = 10000
    t_naive = measure_time(count_sp_naive, 2, b0, 1)
    t_iter = measure_time(count_sp_iter, 2, b0, 1)
    rows = []

    for b in [10**3, 10**5, 10**7, 10**9, 10**12, 10**15]:
        estimates = [t_naive * sum(make_sparse_y(b)) / sum(make_sparse_y(b0)),
                     0, t_iter * b / b0]
        row = [b]
        for f, estimate in zip([count_sp_naive, count_sp_fastpow, count_sp_iter], estimates):
            if estimate > 60:
                row.append(f'не выполнять; оценка {estimate:.3g} с')
            else:
                row.append(f'{measure_time(f, 2, b, 1):.6f}')
        rows.append(row)

    print(*['b', 'naive, с', 'fastpow, с', 'iter, с'])
    for row in rows:
        print(*row)
    print('b, N, число обусловленности при a = 2, c = 1')
    for b in (10**6, 10**9, 10**12):
        print(b, count_sp_fastpow(2, b, 1), condition_number(2, b, 1, count_sp_fastpow))
    print('a = 1, N_sp =', count_sp_fastpow(1, 10**12, 1))
