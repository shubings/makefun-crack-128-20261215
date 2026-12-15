# Crack 128 Big Numbers: Fastest Python Factorer

![make.fun](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)
![rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/shubings/makefun-crack-128-20261215/rank.svg)
![reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/shubings/makefun-crack-128-20261215/reward.svg)

Competition: [Crack 128 Big Numbers on make.fun](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)

Prime factorisation of batches of up to 128 integers up to
2^62 - 1, in pure Python, standard library only. Factors are
non-decreasing, one line per number. Least CPU time wins.

Small factors are stripped by trial division against a sieved prime
table with a shared gcd batch trick; what survives goes to a
deterministic Miller-Rabin for this range and Pollard's rho with
batched gcd, so hard semiprimes do not stall the batch. Every
factorisation multiplies back to the input — checked locally.

## Run

```bash
python3 main.py
```

Reads the batch and writes one factor line per integer, per the
bounty contract.

## Files

- `main.py` — sieve, Miller-Rabin, and Pollard rho factorer.
- `LICENSE` — MIT.
- `.makefun/owner.json` — entry wallet claim file.

Revised after local tests: product-back check re-verified.
