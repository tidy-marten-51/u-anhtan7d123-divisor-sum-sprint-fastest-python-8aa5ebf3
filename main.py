import os
from math import gcd, isqrt

# Primes up to 43; their product fits in 62 bits, so one C-level gcd
# tells us whether any of them divides n, sparing a Python-level
# trial-division loop on the (common) prime / hard-semiprime inputs.
SMALL = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43)
PRIMORIAL = 1
for _p in SMALL:
    PRIMORIAL *= _p


def is_prime(n):
    # Deterministic Miller-Rabin.  Five small bases settle n < 2.2e12;
    # the seven-base set is exact for every n < 2^64.
    d = n - 1
    r = (d & -d).bit_length() - 1
    d >>= r
    if n < 2152302898747:
        bases = (2, 3, 5, 7, 11)
    else:
        bases = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
    for a in bases:
        if a % n == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def rho(n):
    # Pollard's rho, Brent cycle search, gcd batched 256 steps at a time
    # (measured fastest on 2^31-factor semiprimes; larger batches overshoot).
    # The sign of (x - y) is irrelevant to the gcd, so skip abs().
    if n % 2 == 0:
        return 2
    c = 1
    while True:
        y, r, q, g = 2, 1, 1, 1
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                steps = 256 if r - k > 256 else r - k
                for _ in range(steps):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += steps
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if g != n:
            return g
        c += 1


def factor(n, out):
    # Iterative splitting; prime factors accumulate into out (dict p->exp).
    stack = [n]
    while stack:
        m = stack.pop()
        if m == 1:
            continue
        if is_prime(m):
            out[m] = out.get(m, 0) + 1
            continue
        s = isqrt(m)
        if s * s == m:
            stack.append(s)
            stack.append(s)
            continue
        d = rho(m)
        stack.append(d)
        stack.append(m // d)


def sigma(n):
    fac = {}
    if gcd(n, PRIMORIAL) > 1:
        for p in SMALL:
            if p * p > n:
                break
            while n % p == 0:
                fac[p] = fac.get(p, 0) + 1
                n //= p
            if n == 1:
                break
    if n > 1:
        factor(n, fac)
    total = 1
    for p, e in fac.items():
        # Geometric series 1 + p + ... + p^e, exact in Python ints.
        total *= (pow(p, e + 1) - 1) // (p - 1)
    return total


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        nums = list(map(int, f.read().split()))
    count = nums[0]
    cache = {}
    lines = []
    for x in nums[1:1 + count]:
        ans = cache.get(x)
        if ans is None:
            ans = sigma(x)
            cache[x] = ans
        lines.append(str(ans))
    out_name = name.rsplit(".", 1)[0] + ".out"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
