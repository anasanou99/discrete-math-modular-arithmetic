# Prime Factorization, Coprimality & Modular Arithmetic 🔢

Discrete Mathematics research project (Group 20), Guilin University of Electronic Technology, School of Computer Science and Artificial Intelligence.

We study how **prime factorization** determines gcd, lcm and coprimality, and how **coprimality** decides whether modular inverses exist and when the **Chinese Remainder Theorem (CRT)** works. Everything is implemented from scratch in pure Python and checked on thousands of random cases.

## What's inside

`group20_modular.py` implements:

- `factorize(n)`: prime factorization by trial division
- `gcd_factor`, `lcm_factor`: gcd and lcm from prime factorizations
- `gcd_euclid`, `extended_gcd`: Euclidean algorithm and extended Euclid (Bézout coefficients)
- `is_coprime`, `pairwise_coprime`: coprimality tests
- `mod_inverse(a, m)`: modular inverse (returns `None` when gcd(a, m) > 1)
- `crt`: classical CRT for pairwise coprime moduli
- `crt_general`: solver for moduli that are not pairwise coprime

The program runs 16 worked examples, then verifies the functions on **20,000 random pairs** and **2,000 congruence systems** against Python's `math.gcd`, `pow(a, -1, m)` and brute force.

## Key results

**Euclid vs factorization.** Computing gcd through factorization grows exponentially with the number of bits, while Euclid stays around a microsecond.

![gcd timing](figures/gcd_timing.png)

**Euclid scales linearly.** The measured number of division steps matches the theoretical `(12 ln 2 / π²) ln n` almost perfectly, even for 4096-bit numbers.

![Euclid steps](figures/euclid_steps.png)

**Factoring is hard.** Trial-division time roughly doubles every 2 extra bits, which is why RSA-style cryptography relies on factoring being slow.

![trial division](figures/trial_division.png)

## Run it

```bash
pip install matplotlib        # optional, only for the plots
python group20_modular.py           # full run, about 1.5 minutes
python group20_modular.py --quick   # short run, a few seconds
```

Results are written to `figures/` (`results.json`, CSV tables and plots). `run_output.txt` is the output of the full run used in our report.

