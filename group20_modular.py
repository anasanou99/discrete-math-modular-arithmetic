import csv
import json
import math
import os
import platform
import random
import sys
import time

SEED = 2026
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figures")


def factorize(n):
    factors = {}
    while n % 2 == 0:
        factors[2] = factors.get(2, 0) + 1
        n //= 2
    d = 3
    while d * d <= n:
        while n % d == 0:
            factors[d] = factors.get(d, 0) + 1
            n //= d
        d += 2
    if n > 1:
        factors[n] = factors.get(n, 0) + 1
    return factors


def show_factors(f):
    if not f:
        return "1"
    parts = []
    for p in sorted(f):
        if f[p] > 1:
            parts.append(f"{p}^{f[p]}")
        else:
            parts.append(str(p))
    return " * ".join(parts)


def gcd_factor(a, b):
    if a == 0 or b == 0:
        return abs(a) or abs(b)
    fa = factorize(abs(a))
    fb = factorize(abs(b))
    g = 1
    for p in fa:
        if p in fb:
            g *= p ** min(fa[p], fb[p])
    return g


def lcm_factor(a, b):
    fa = factorize(abs(a))
    fb = factorize(abs(b))
    l = 1
    for p in set(fa) | set(fb):
        l *= p ** max(fa.get(p, 0), fb.get(p, 0))
    return l


def gcd_euclid(a, b):
    a, b = abs(a), abs(b)
    while b != 0:
        a, b = b, a % b
    return a


def euclid_steps(a, b):
    count = 0
    while b != 0:
        a, b = b, a % b
        count += 1
    return count


def extended_gcd(a, b):
    r0, r1 = a, b
    x0, x1 = 1, 0
    y0, y1 = 0, 1
    while r1 != 0:
        q = r0 // r1
        r0, r1 = r1, r0 - q * r1
        x0, x1 = x1, x0 - q * x1
        y0, y1 = y1, y0 - q * y1
    if r0 < 0:
        r0, x0, y0 = -r0, -x0, -y0
    return r0, x0, y0


def is_coprime(a, b):
    return gcd_euclid(a, b) == 1


def pairwise_coprime(mods):
    for i in range(len(mods)):
        for j in range(i + 1, len(mods)):
            if not is_coprime(mods[i], mods[j]):
                return False
    return True


def mod_inverse(a, m):
    g, x, y = extended_gcd(a % m, m)
    if g != 1:
        return None
    return x % m


def crt(res, mods):
    if not pairwise_coprime(mods):
        raise ValueError("moduli are not pairwise coprime")
    M = 1
    for m in mods:
        M *= m
    x = 0
    for r, m in zip(res, mods):
        Mi = M // m
        yi = mod_inverse(Mi, m)
        x += r * Mi * yi
    return x % M, M


def crt_general(res, mods):
    x, L = 0, 1
    for r, m in zip(res, mods):
        g, p, q = extended_gcd(L, m)
        if (r - x) % g != 0:
            return None
        t = ((r - x) // g * p) % (m // g)
        x = x + L * t
        L = L // g * m
        x = x % L
    return x, L


def worked_examples():
    print("\n=== Worked examples ===")
    ex = []

    for a, b in [(360, 84), (1001, 770), (2016, 7128)]:
        g = gcd_factor(a, b)
        l = lcm_factor(a, b)
        print(f"{a} = {show_factors(factorize(a))},  {b} = {show_factors(factorize(b))}"
              f"  ->  gcd = {g}, lcm = {l}")
        ex.append({"a": a, "b": b, "gcd": g, "lcm": l})

    for a, m in [(3, 11), (17, 43), (7, 26), (35, 64), (6, 15), (12, 18), (14, 49), (101, 2026)]:
        g, x, y = extended_gcd(a, m)
        inv = mod_inverse(a, m)
        line = f"a={a}, m={m}: gcd={g}, Bezout {a}*({x}) + {m}*({y}) = {g};  "
        if inv is None:
            line += f"NO inverse, because gcd = {g} > 1"
        else:
            line += f"inverse = {inv}  (check: {a}*{inv} = {a * inv} = 1 mod {m})"
        print(line)
        ex.append({"a": a, "m": m, "gcd": g, "x": x, "y": y, "inv": inv})

    for res, mods in [([2, 3, 2], [3, 5, 7]), ([1, 4, 6], [4, 9, 25])]:
        x, M = crt(res, mods)
        print(f"CRT {list(zip(res, mods))}: x = {x} (mod {M})")
        ex.append({"r": res, "m": mods, "x": x, "M": M})

    for res, mods in [([3, 5], [6, 8]), ([3, 4], [6, 8]), ([1, 3, 5], [4, 6, 10])]:
        try:
            crt(res, mods)
            msg = "applied"
        except ValueError:
            msg = "refused (not pairwise coprime)"
        sol = crt_general(res, mods)
        if sol is None:
            ans = "no solution"
        else:
            ans = f"x = {sol[0]} (mod {sol[1]})"
        print(f"System {list(zip(res, mods))}: classical CRT {msg}; general solver -> {ans}")
        ex.append({"r": res, "m": mods, "classical": msg, "sol": sol})
    return ex


def run_tests(rng, n_pairs, n_sys):
    print("\n=== Randomized tests ===")
    s = {"pairs": n_pairs, "gcd_agree": 0, "bezout_ok": 0, "lcm_ok": 0,
         "coprime_pairs": 0, "inverse_ok": 0, "no_inverse_ok": 0}

    for _ in range(n_pairs):
        a = rng.randint(1, 10**6)
        b = rng.randint(2, 10**6)
        g = math.gcd(a, b)

        if gcd_factor(a, b) == g and gcd_euclid(a, b) == g:
            s["gcd_agree"] += 1
        g2, x, y = extended_gcd(a, b)
        if g2 == g and a * x + b * y == g:
            s["bezout_ok"] += 1
        if lcm_factor(a, b) * g == a * b:
            s["lcm_ok"] += 1

        inv = mod_inverse(a, b)
        if g == 1:
            s["coprime_pairs"] += 1

            if inv is not None and a * inv % b == 1 and inv == pow(a, -1, b):
                s["inverse_ok"] += 1
        else:
            ok = inv is None
            if b <= 2000:
                for t in range(b):
                    if a * t % b == 1:
                        ok = False
            if ok:
                s["no_inverse_ok"] += 1
    s["noncoprime_pairs"] = n_pairs - s["coprime_pairs"]


    crt_ok = 0
    checked = 0
    unique = 0
    for _ in range(n_sys):
        k = rng.randint(2, 4)
        mods = []
        while len(mods) < k:
            m = rng.randint(2, 60)
            if all(is_coprime(m, t) for t in mods):
                mods.append(m)
        res = [rng.randrange(m) for m in mods]
        x, M = crt(res, mods)
        if 0 <= x < M and all(x % m == r for r, m in zip(res, mods)):
            crt_ok += 1
        if M <= 200000:
            checked += 1
            sols = [t for t in range(M) if all(t % m == r for r, m in zip(res, mods))]
            if sols == [x]:
                unique += 1


    gen_ok = 0
    for _ in range(n_sys):
        mods = [rng.randint(2, 30) for _ in range(rng.randint(2, 3))]
        res = [rng.randrange(m) for m in mods]
        L = 1
        for m in mods:
            L = L * m // math.gcd(L, m)
        sols = [t for t in range(L) if all(t % m == r for r, m in zip(res, mods))]
        ans = crt_general(res, mods)
        if (ans is None and sols == []) or (ans is not None and sols == [ans[0]]):
            gen_ok += 1

    s.update({"crt_systems": n_sys, "crt_ok": crt_ok, "crt_brute_checked": checked,
              "crt_brute_unique": unique, "general_systems": n_sys, "general_ok": gen_ok})
    for key in s:
        print(f"  {key:20s} {s[key]}")
    return s


def is_prime(n):
    if n < 2:
        return False
    bases = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41]
    for p in bases:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in bases:
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def random_prime(rng, bits):
    while True:
        p = rng.getrandbits(bits) | (1 << (bits - 1)) | 1
        if is_prime(p):
            return p


def measure(f, repeat=3):
    best = None
    for _ in range(repeat):
        n = 0
        start = time.perf_counter()
        while True:
            f()
            n += 1
            t = time.perf_counter() - start
            if t >= 0.02:
                break
        if best is None or t / n < best:
            best = t / n
    return best


def median(lst):
    return sorted(lst)[len(lst) // 2]


def timing_gcd(rng, sizes, trials):
    print("\n=== Timing: factorization gcd vs Euclid (hard inputs) ===")
    rows = []
    for bits in sizes:
        tf, te = [], []
        for _ in range(trials):
            p = random_prime(rng, bits // 2)
            q = random_prime(rng, bits // 2)
            r = random_prime(rng, bits // 2)
            a, b = p * q, p * r
            assert gcd_factor(a, b) == gcd_euclid(a, b)
            tf.append(measure(lambda: gcd_factor(a, b), 1 if bits > 36 else 3))
            te.append(measure(lambda: gcd_euclid(a, b)))
        row = {"bits": bits, "factor_s": median(tf), "euclid_s": median(te)}
        row["ratio"] = row["factor_s"] / row["euclid_s"]
        rows.append(row)
        print(f"  {bits:3d}-bit inputs: factorization {row['factor_s']:.3e} s, "
              f"Euclid {row['euclid_s']:.3e} s, ratio {row['ratio']:.1f}x")
    return rows


def timing_euclid_big(rng, sizes, trials):
    print("\n=== Timing: Euclid on large random integers ===")
    rows = []
    for bits in sizes:
        ts, steps = [], []
        for _ in range(trials):
            a = rng.getrandbits(bits) | (1 << (bits - 1))
            b = rng.getrandbits(bits) | (1 << (bits - 1))
            ts.append(measure(lambda: gcd_euclid(a, b)))
            steps.append(euclid_steps(a, b))
        row = {"bits": bits, "euclid_s": median(ts), "mean_steps": sum(steps) / len(steps)}
        rows.append(row)
        print(f"  {bits:5d} bits: Euclid {row['euclid_s']:.3e} s, mean steps {row['mean_steps']:.1f}")
    return rows


def timing_trial_division(rng, sizes, trials):
    print("\n=== Timing: trial division on balanced semiprimes n = p*q ===")
    rows = []
    for bits in sizes:
        ts = []
        for _ in range(trials):
            p = random_prime(rng, bits // 2)
            q = random_prime(rng, bits - bits // 2)
            start = time.perf_counter()
            factorize(p * q)
            ts.append(time.perf_counter() - start)
        rows.append({"bits": bits, "time_s": median(ts),
                     "approx_divisions": math.isqrt(1 << bits) // 2})
        print(f"  {bits:3d}-bit n: {median(ts):.3e} s (~{math.isqrt(1 << bits) // 2:.2e} trial divisions)")


    xs = [r["bits"] for r in rows if r["bits"] >= 24]
    ys = [math.log2(r["time_s"]) for r in rows if r["bits"] >= 24]
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    c = my - slope * mx
    print(f"  fit: time ~ 2^({c:.2f} + {slope:.3f}*bits)   (theory: slope 0.5)")


    extra = {}
    for k in [64, 128, 256, 512, 1024, 2048]:
        extra[k] = (c + slope * k) * math.log10(2)
        years = extra[k] - math.log10(3.156e7)
        print(f"    extrapolated {k:5d}-bit: 10^{extra[k]:.1f} s = 10^{years:.1f} years")
    return rows, {"intercept": c, "slope": slope, "extrapolated_log10_seconds": extra}


def make_plots(gcd_rows, big_rows, td_rows, fit):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not found, no plots")
        return
    plt.rcParams.update({"font.family": "serif", "font.size": 9,
                         "axes.spines.top": False, "axes.spines.right": False})
    blue, red = "#2a5c8a", "#c0504d"

    fig, ax = plt.subplots(figsize=(4.2, 3.0))
    x = [r["bits"] for r in gcd_rows]
    ax.semilogy(x, [r["factor_s"] for r in gcd_rows], "o-", color=red, ms=3.5, label="gcd via factorization")
    ax.semilogy(x, [r["euclid_s"] for r in gcd_rows], "s-", color=blue, ms=3.5, label="Euclidean algorithm")
    ax.set_xlabel("size of inputs a, b (bits)")
    ax.set_ylabel("time per gcd (s, log scale)")
    ax.legend(frameon=False)
    ax.grid(alpha=0.25, lw=0.5)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "gcd_timing.png"), dpi=220)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(4.2, 3.0))
    x = [r["bits"] for r in td_rows]
    ax.semilogy(x, [r["time_s"] for r in td_rows], "o", color=red, ms=3.5, label="measured")
    x2 = [b for b in x if b >= 24]
    ax.semilogy(x2, [2 ** (fit["intercept"] + fit["slope"] * b) for b in x2], "-", color="0.3",
                lw=1, label=f"fit: slope {fit['slope']:.2f} per bit")
    ax.set_xlabel("size of n = p*q (bits)")
    ax.set_ylabel("trial-division time (s, log scale)")
    ax.legend(frameon=False)
    ax.grid(alpha=0.25, lw=0.5)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "trial_division.png"), dpi=220)
    plt.close(fig)


    fig, ax = plt.subplots(figsize=(4.2, 3.0))
    x = [r["bits"] for r in big_rows]
    ax.plot(x, [r["mean_steps"] for r in big_rows], "o-", color=blue, ms=3.5, label="measured mean steps")
    ax.plot(x, [12 * math.log(2) / math.pi ** 2 * b * math.log(2) for b in x], "--",
            color="0.4", lw=1, label=r"$(12\ln 2/\pi^2)\,\ln n$")
    ax.set_xlabel("size of inputs (bits)")
    ax.set_ylabel("Euclid division steps")
    ax.legend(frameon=False)
    ax.grid(alpha=0.25, lw=0.5)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "euclid_steps.png"), dpi=220)
    plt.close(fig)
    print("plots saved in", OUT)


def save_csv(name, rows):
    with open(os.path.join(OUT, name), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def main():
    quick = "--quick" in sys.argv
    os.makedirs(OUT, exist_ok=True)
    rng = random.Random(SEED)
    env = {"python": platform.python_version(), "system": platform.system(),
           "machine": platform.machine(), "seed": SEED, "quick": quick}
    print("Environment:", env)

    ex = worked_examples()
    if quick:
        tests = run_tests(rng, 2000, 200)
        gcd_rows = timing_gcd(rng, range(16, 41, 4), 3)
        big_rows = timing_euclid_big(rng, [64, 128, 256, 512, 1024, 2048, 4096], 5)
        td_rows, fit = timing_trial_division(rng, range(16, 41, 4), 3)
    else:
        tests = run_tests(rng, 20000, 1000)
        gcd_rows = timing_gcd(rng, range(16, 53, 4), 5)
        big_rows = timing_euclid_big(rng, [64, 128, 256, 512, 1024, 2048, 4096], 20)
        td_rows, fit = timing_trial_division(rng, range(16, 53, 2), 5)

    save_csv("gcd_timing.csv", gcd_rows)
    save_csv("euclid_large.csv", big_rows)
    save_csv("trial_division.csv", td_rows)
    with open(os.path.join(OUT, "results.json"), "w") as f:
        json.dump({"environment": env, "examples": ex, "tests": tests, "gcd_timing": gcd_rows,
                   "euclid_large": big_rows, "trial_division": td_rows, "fit": fit}, f, indent=2)
    make_plots(gcd_rows, big_rows, td_rows, fit)
    print("\nDone, results are in", OUT)


main()
