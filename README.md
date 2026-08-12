# One-sample t-test — Female labor-force participation vs 60%

**Question:** Is Colombia's average **female** labor-force participation rate
significantly **lower than 60%**?

Because we compare **one sample mean against one fixed benchmark** (60%), this is
a **one-sample t-test**. Because the question is directional ("lower than"), it
is **one-tailed** (left tail):

```
H0: mu >= 60%
H1: mu <  60%          left-tailed, alpha = 0.05
```

The participation rate is DANE's **Tasa Global de Participación (TGP)** — the
share of the working-age population (PET) that is in the labor force. We use the
**female** annual series **2007–2025**.

> **Scope note.** The workbook only contains **Antioquia** and **Cundinamarca**,
> so "Colombia" is proxied by these two departments. The conclusion applies to
> the sampled data; it is not a full national random sample.

## Data

`AntCund-GEIHDepartamentos-2025.xlsx` (DANE GEIH, departmental annual), sheet
**`Departamentos anual mujeres`**. The sheet holds two stacked tables —
**Antioquia** (rows 1–15) and **Cundinamarca** (rows 17–31); the TGP row is the
3rd row of each table (absolute rows 3 and 19).

**Primary sample:** all department-year female TGP values pooled together →
2 departments × 19 years = **38 observations**.

## Method

- **One-sample, left-tailed t-test** of the mean against `mu0 = 60%` — the main
  answer, computed for the pooled sample and, as a breakdown, for each
  department separately.
- **95% CI** for the mean and the **one-sided 95% upper bound** — the effect in
  real units.
- **Cohen's d** vs the benchmark — practical size, not just significance.
- **Shapiro–Wilk** — checks the normality assumption behind the t-test.

## Run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python female_participation_test.py
```

## Results

| Sample | n | Mean | Δ vs 60% | t | p (one-tailed) | Decision |
|--------|--:|-----:|---------:|--:|---------------:|----------|
| **Antioquia** | 19 | 49.90% | −10.10 pp | −15.91 | 2.4×10⁻¹² | **Reject H₀** — below 60% |
| **Cundinamarca** | 19 | 60.33% | +0.33 pp | +0.38 | 0.65 | Fail to reject — not below |
| **Pooled (Colombia proxy)** | 38 | 55.12% | −4.88 pp | −4.84 | 1.2×10⁻⁵ | **Reject H₀** — below 60% |

**Conclusion.** For the pooled sample the one-tailed p-value (1.2×10⁻⁵) is far
below α = 0.05, so we **reject H₀**: Colombia's average female participation rate
(as measured by these two departments) is **significantly lower than 60%**, with
a mean of **55.1%** and a 95% CI of **[53.1%, 57.2%]** (one-sided 95% upper bound
μ ≤ 56.8%). The effect is medium-to-large (Cohen's d ≈ −0.78).

The department breakdown shows the result is **driven by Antioquia** (mean
49.9%, ~10 pp below the benchmark, a very large effect). **Cundinamarca sits
essentially at the benchmark** (60.3%) and is **not** significantly below 60% —
in fact its point estimate is marginally above it.

## Charts

`female_participation_60pct.png` contains the two requested views:

- **Line chart (top):** female TGP **by year** for **Antioquia** vs
  **Cundinamarca** (plus their average), against the 60% benchmark — compares
  years, departments and rate over time.
- **Bar chart (bottom):** the **mean** female TGP per department and pooled, with
  95% CI error bars, the 60% benchmark line, and the one-sample t-test verdict.

![Female participation vs 60%](female_participation_60pct.png)

## Why this test fits

- **One sample, one benchmark** → one-sample t-test (not two-sample).
- **"Lower than"** is directional → one-tailed (left) test.
- **Shapiro–Wilk** confirms the t-test's normality assumption is reasonable.
- **Cohen's d + 95% CI** report how far below 60% the mean is and how precisely.
