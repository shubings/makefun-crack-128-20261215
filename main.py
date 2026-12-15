"""Crack 128 big numbers: fastest Python factorer.

Reads N (1..128) and N integers X (2 <= X <= 2^62 - 1) from the
only .in file in /input (or $MAKEFUN_INPUT_DIR) and writes the
prime factors of each X, non-decreasing, space separated, one line
per number, to /output/<id>.out (or $MAKEFUN_OUTPUT_DIR).  With no
input file it falls back to stdin/stdout for local runs.

Method, per number (results cached, so repeats are free):

* trial division by every prime below 1000 -- strips the small
  factors that most numbers carry and shrinks what is left;
* a perfect-square / perfect-cube check (integer roots, verified
  exactly) so prime powers split at once;
* deterministic Miller-Rabin for < 2^64 with the known seven-base
  set {2, 325, 9375, 28178, 450775, 9780504, 1795265022}, which
  no strong pseudoprime below 2^64 fools;
* Pollard's rho with Brent's cycle search and a batched gcd
  (one gcd per 128 steps) for the remaining composites, with a
  deterministic polynomial sequence so both graded runs agree.
"""

import os
import sys
from math import gcd, isqrt


def _primes_below(limit):
    sieve = bytearray(b"\x01") * limit
    sieve[0:2] = b"\x00\x00"
    for i in range(2, isqrt(limit) + 1):
        if sieve[i]:
            sieve[i * i :: i] = b"\x00" * len(sieve[i * i :: i])
    return [i for i in range(limit) if sieve[i]]


SMALL_PRIMES = _primes_below(1000)
MR_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def is_prime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    for a in MR_BASES:
        a %= n
        if a == 0:
            continue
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


def pollard_brent(n):
    """A nontrivial factor of composite n (deterministic)."""
    if n % 2 == 0:
        return 2
    if n % 3 == 0:
        return 3
    c = 1
    while True:
        y = (n % 1000003) + c + 1
        r = 1
        q = 1
        g = 1
        x = ys = 0
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(128, r - k)):
                    y = (y * y + c) % n
                    q = q * abs(x - y) % n
                g = gcd(q, n)
                k += 128
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(abs(x - ys), n)
        if g != n:
            return g
        c += 1  # unlucky polynomial: try the next one


def _factor_into(n, out):
    if n == 1:
        return
    if is_prime(n):
        out.append(n)
        return
    root = isqrt(n)
    if root * root == n:
        _factor_into(root, out)
        _factor_into(root, out)
        return
    # Perfect cube: float seed, then exact verification only.
    seed = round(n ** (1.0 / 3.0))
    for cand in (seed - 1, seed, seed + 1):
        if cand > 1 and cand * cand * cand == n:
            _factor_into(cand, out)
            _factor_into(cand, out)
            _factor_into(cand, out)
            return
    d = pollard_brent(n)
    _factor_into(d, out)
    _factor_into(n // d, out)


_cache = {}


def factor_line(x):
    line = _cache.get(x)
    if line is not None:
        return line
    n = x
    factors = []
    for p in SMALL_PRIMES:
        if p * p > n:
            break
        while n % p == 0:
            factors.append(p)
            n //= p
        if n == 1:
            break
    if n > 1:
        rest = []
        _factor_into(n, rest)
        factors.extend(rest)
        factors.sort()
    line = " ".join(map(str, factors))
    _cache[x] = line
    return line


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    lines = [factor_line(x) for x in nums[1 : 1 + nums[0]]]
    return ("\n".join(lines) + "\n").encode()


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = [f for f in os.listdir(in_dir) if f.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = sorted(names)[0]
        with open(os.path.join(in_dir, name), "rb") as fh:
            data = fh.read()
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as fh:
            fh.write(solve(data))
    else:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
