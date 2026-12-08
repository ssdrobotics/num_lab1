from time import perf_counter
import matplotlib.pyplot as plt

def count_naive(a: int, b: int, c: int) -> int:
    count = 0
    for y in range(b):
        curr = 1
        for i in range(y):
            curr = curr * a % b
        if curr == c:
            count += 1
    return count


def count_fastpow(a: int, b: int, c: int) -> int:
    count = 0
    for y in range(b):
        if pow(a, y, b) == c:
            count += 1
    return count


def count_iter(a: int, b: int, c: int) -> int:
    count = 0
    curr = 1
    for y in range(b):
        if curr == c:
            count += 1
        curr = curr * a % b
    return count


def make_sparse_y(b: int, k: int = 500) -> set:
    if b < 2 or k < 2:
        raise ValueError('должно быть b >= 2 и k >= 2')
    return {i * (b - 1) // (k - 1) for i in range(k)}


def count_sp_naive(a: int, b: int, c: int) -> int:
    count = 0
    for y in make_sparse_y(b):
        curr = 1
        for _ in range(y):
            curr = curr * a % b
        if curr == c:
            count += 1
    return count


def count_sp_fastpow(a: int, b: int, c: int) -> int:
    count = 0
    for y in make_sparse_y(b):
        if pow(a, y, b) == c:
            count += 1
    return count


def count_sp_iter(a: int, b: int, c: int) -> int:
    selected = make_sparse_y(b)
    count = 0
    curr = 1
    for y in range(b):
        if y in selected and curr == c:
            count += 1
        curr = curr * a % b
    return count

def measure_time(func, a, b, c):
    start = perf_counter()
    func(a, b, c)
    return perf_counter() - start

if __name__ == '__main__':
    sizes = [100, 300, 1000, 3000, 10000]
    times = []
    print('b naive fastpow iter (с)')
    for b in sizes:
        row = [measure_time(f, 2, b, 1) for f in (count_naive, count_fastpow, count_iter)]
        times.append(row)
        print(b, *row)
    for i, name in enumerate(('naive', 'fastpow', 'iter')):
        plt.plot(sizes, [row[i] for row in times], 'o-', label=name)
    plt.xscale('log')
    plt.yscale('log')
    plt.xlabel('b')
    plt.ylabel('время, с')
    plt.legend()
    plt.tight_layout()
    plt.savefig('time.png')
    naive, _, iterative = times[-1]
    print('naive / iter при b = 10000:', naive / iterative)
    print('оценка naive при b = 100000, с:', naive * 100)
