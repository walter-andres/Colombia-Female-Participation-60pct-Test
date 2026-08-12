"""
One-sample, one-tailed t-test — Female labor-force participation vs 60%
=======================================================================

Research question
-----------------
    Is Colombia's average female labor-force participation rate significantly
    LOWER than 60%?

    The labor-force participation rate is DANE's "Tasa Global de Participación
    (TGP)": the share of the working-age population (PET) that is in the labor
    force (employed + unemployed). Here we use the FEMALE series
    ("Departamentos anual mujeres"), reported annually 2007-2025 for the two
    departments available in the workbook, Antioquia and Cundinamarca.

Design
------
    We compare one sample mean against one fixed benchmark (60%), so this is a
    ONE-SAMPLE t-test. Because the question is directional ("lower than"), it is
    ONE-TAILED (left tail):

        H0: mu >= 60%
        H1: mu <  60%            (left-tailed, alpha = 0.05)

    Primary sample
        All department-year female TGP observations pooled together:
            {TGP_female(dept, year) : dept in {Antioquia, Cundinamarca},
                                      year in 2007..2025}
        -> 2 x 19 = 38 observations. This is our estimate of "Colombia's average
        female participation" given the data at hand.

    We also report the same one-sample test SEPARATELY for each department as a
    breakdown, and check normality with Shapiro-Wilk.

Scope note
----------
    The workbook only contains Antioquia and Cundinamarca, so "Colombia" here is
    proxied by these two departments. The conclusion is stated for the sampled
    data; it is not a full national random sample.
"""

from __future__ import annotations

import os
# keep matplotlib's cache inside the project (default ~/.matplotlib may not be
# writable); must be set BEFORE matplotlib is imported.
os.environ.setdefault(
    "MPLCONFIGDIR",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), ".mplcache"),
)

from dataclasses import dataclass

import numpy as np
import openpyxl
from scipy import stats

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


# --------------------------------------------------------------------------- #
# Configuration
# --------------------------------------------------------------------------- #
HERE = os.path.dirname(os.path.abspath(__file__))
XLSX_PATH = os.path.join(HERE, "AntCund-GEIHDepartamentos-2025.xlsx")

ALPHA = 0.05
BENCHMARK = 60.0          # the fixed reference value (%)

WOMEN_SHEET = "Departamentos anual mujeres"

# Each sheet holds two stacked tables. Row 1 = Antioquia header, row 17 =
# Cundinamarca header. "Tasa Global de Participación (TGP)" is the 3rd row of
# every table -> absolute rows 3 and 19 (1-based, as openpyxl uses).
TGP_ROW_ANTIOQUIA = 3
TGP_ROW_CUNDINAMARCA = 19
HEADER_ROW = 1
FIRST_DATA_COL = 2        # column A is the label; years start at column B


# --------------------------------------------------------------------------- #
# Data loading
# --------------------------------------------------------------------------- #
def _row_values(ws, row: int) -> np.ndarray:
    vals = []
    for c in range(FIRST_DATA_COL, ws.max_column + 1):
        v = ws.cell(row, c).value
        if isinstance(v, (int, float)):
            vals.append(float(v))
    return np.array(vals, dtype=float)


def load_female_tgp(path: str):
    """Return years, Antioquia and Cundinamarca female TGP annual series."""
    wb = openpyxl.load_workbook(path, data_only=True)
    ws = wb[WOMEN_SHEET]
    years = np.array(
        [ws.cell(HEADER_ROW, c).value
         for c in range(FIRST_DATA_COL, ws.max_column + 1)
         if isinstance(ws.cell(HEADER_ROW, c).value, (int, float))],
        dtype=int,
    )
    ant = _row_values(ws, TGP_ROW_ANTIOQUIA)
    cun = _row_values(ws, TGP_ROW_CUNDINAMARCA)
    n = min(len(years), len(ant), len(cun))
    return years[:n], ant[:n], cun[:n]


# --------------------------------------------------------------------------- #
# The test
# --------------------------------------------------------------------------- #
@dataclass
class OneSampleResult:
    label: str
    n: int
    mean: float
    sd: float
    se: float
    mu0: float
    t: float
    df: int
    p_left: float          # one-tailed (H1: mu < mu0)
    ci_low: float          # two-sided (1-alpha) CI for the mean
    ci_high: float
    ci_upper_one_sided: float  # one-sided upper bound (mean is below this)
    cohens_d: float
    shapiro_p: float
    reject: bool


def one_sample_left_test(label: str, x: np.ndarray, mu0: float = BENCHMARK,
                         alpha: float = ALPHA) -> OneSampleResult:
    n = len(x)
    mean = float(x.mean())
    sd = float(x.std(ddof=1))
    se = sd / np.sqrt(n)
    df = n - 1

    # scipy gives the two-sided p; convert to the left-tailed p.
    t, p_two = stats.ttest_1samp(x, mu0)
    p_left = p_two / 2 if t < 0 else 1 - p_two / 2

    tcrit_two = stats.t.ppf(1 - alpha / 2, df)
    ci_low = mean - tcrit_two * se
    ci_high = mean + tcrit_two * se
    # one-sided (upper) confidence bound: we are 95% confident mu <= this value
    tcrit_one = stats.t.ppf(1 - alpha, df)
    ci_upper = mean + tcrit_one * se

    cohens_d = (mean - mu0) / sd            # signed effect size vs benchmark
    shapiro_p = float(stats.shapiro(x).pvalue) if n >= 3 else float("nan")

    return OneSampleResult(
        label=label, n=n, mean=mean, sd=sd, se=se, mu0=mu0,
        t=float(t), df=df, p_left=float(p_left),
        ci_low=float(ci_low), ci_high=float(ci_high),
        ci_upper_one_sided=float(ci_upper),
        cohens_d=float(cohens_d), shapiro_p=shapiro_p,
        reject=bool(p_left < alpha and t < 0),
    )


def print_result(r: OneSampleResult, alpha: float = ALPHA):
    print(f"\n=== One-sample t-test (left-tailed) — {r.label} ===")
    print(f"  H0: mu >= {r.mu0:.0f}%   vs   H1: mu < {r.mu0:.0f}%   "
          f"(alpha = {alpha})")
    print(f"  n = {r.n}    mean = {r.mean:.2f}%    sd = {r.sd:.2f}    "
          f"se = {r.se:.2f}")
    print(f"  Mean - benchmark = {r.mean - r.mu0:+.2f} pp")
    print(f"  t({r.df}) = {r.t:.3f}    one-tailed p = {r.p_left:.3e}")
    print(f"  95% CI for the mean            = "
          f"[{r.ci_low:.2f}, {r.ci_high:.2f}] %")
    print(f"  95% one-sided upper bound      =  mu <= {r.ci_upper_one_sided:.2f} %")
    print(f"  Cohen's d (vs benchmark)       = {r.cohens_d:+.2f}")
    print(f"  Shapiro-Wilk normality p       = {r.shapiro_p:.3f} "
          f"({'OK' if r.shapiro_p > alpha else 'flag'})")
    if r.reject:
        print(f"  Decision: REJECT H0 -> the mean IS significantly below "
              f"{r.mu0:.0f}%.")
    else:
        print(f"  Decision: fail to reject H0 -> NOT significantly below "
              f"{r.mu0:.0f}%.")


# --------------------------------------------------------------------------- #
# Plot: a line chart and a bar chart comparing years, departments and rate
# --------------------------------------------------------------------------- #
COL_ANT = "#c0392b"        # Antioquia (red)
COL_CUN = "#2c3e50"        # Cundinamarca (dark blue)
COL_POOL = "#8e44ad"       # pooled / Colombia proxy (purple)
COL_BENCH = "#27ae60"      # benchmark line (green)


def make_plot(years, ant, cun, pooled_result, dept_results, out_path: str):
    fig = plt.figure(figsize=(15, 9))
    gs = fig.add_gridspec(2, 1, height_ratios=[1.0, 1.0], hspace=0.35)

    # ---- Top: LINE CHART — female TGP by year, per department ------------- #
    ax1 = fig.add_subplot(gs[0])
    ax1.plot(years, ant, "-o", ms=4, lw=1.9, color=COL_ANT, label="Antioquia")
    ax1.plot(years, cun, "-o", ms=4, lw=1.9, color=COL_CUN, label="Cundinamarca")
    mean_by_year = (ant + cun) / 2.0
    ax1.plot(years, mean_by_year, "--s", ms=3.5, lw=1.6, color=COL_POOL,
             label="Two-dept average")
    ax1.axhline(BENCHMARK, color=COL_BENCH, ls="-", lw=2,
                label=f"Benchmark = {BENCHMARK:.0f}%")
    ax1.set_title("Female labor-force participation (TGP) by year — "
                  "Antioquia vs Cundinamarca",
                  fontsize=12, weight="bold")
    ax1.set_xlabel("Year")
    ax1.set_ylabel("Female participation rate (%)")
    ax1.set_xticks(years)
    ax1.tick_params(axis="x", labelrotation=45, labelsize=8)
    ax1.grid(alpha=0.25)
    ax1.legend(loc="lower right", fontsize=9, ncol=2)

    # ---- Bottom: BAR CHART — mean rate vs benchmark, per department + pool  #
    ax2 = fig.add_subplot(gs[1])
    labels = ["Antioquia", "Cundinamarca", "Two-dept\n(pooled)"]
    means = [dept_results["Antioquia"].mean,
             dept_results["Cundinamarca"].mean,
             pooled_result.mean]
    errs = [stats.t.ppf(1 - ALPHA / 2, dept_results["Antioquia"].df)
            * dept_results["Antioquia"].se,
            stats.t.ppf(1 - ALPHA / 2, dept_results["Cundinamarca"].df)
            * dept_results["Cundinamarca"].se,
            stats.t.ppf(1 - ALPHA / 2, pooled_result.df) * pooled_result.se]
    colors = [COL_ANT, COL_CUN, COL_POOL]
    x = np.arange(len(labels))

    bars = ax2.bar(x, means, 0.55, yerr=errs, capsize=6, color=colors,
                   alpha=0.9)
    ax2.bar_label(bars, fmt="%.1f", padding=4, fontsize=10, weight="bold")
    ax2.axhline(BENCHMARK, color=COL_BENCH, ls="-", lw=2,
                label=f"Benchmark = {BENCHMARK:.0f}%")

    ax2.set_xticks(x)
    ax2.set_xticklabels(labels, fontsize=11, weight="bold")
    ax2.set_ylabel("Mean female participation (%)\n"
                   "(2007-2025, error bars = 95% CI)")
    ax2.set_ylim(0, max(means + [BENCHMARK]) * 1.25)
    ax2.set_title("Mean female TGP vs 60% benchmark — one-sample t-test verdict",
                  fontsize=12, weight="bold")
    ax2.grid(axis="y", alpha=0.25)
    ax2.legend(loc="upper right", fontsize=10)

    ymax = ax2.get_ylim()[1]
    order = ["Antioquia", "Cundinamarca"]
    for i, name in enumerate(order):
        r = dept_results[name]
        verdict = "below 60%\n(reject H0)" if r.reject else "n.s."
        ax2.text(i, ymax * 0.30,
                 f"Δ={r.mean - r.mu0:+.1f} pp\np={r.p_left:.1e}\n{verdict}",
                 ha="center", va="center", fontsize=9,
                 bbox=dict(boxstyle="round,pad=0.35",
                           fc="#fdeaea" if r.reject else "#eaf2f8",
                           ec=colors[i], lw=1.2))
    r = pooled_result
    verdict = "below 60%\n(reject H0)" if r.reject else "n.s."
    ax2.text(2, ymax * 0.30,
             f"Δ={r.mean - r.mu0:+.1f} pp\np={r.p_left:.1e}\n{verdict}",
             ha="center", va="center", fontsize=9,
             bbox=dict(boxstyle="round,pad=0.35",
                       fc="#f5eef8" if r.reject else "#eaf2f8",
                       ec=COL_POOL, lw=1.2))

    fig.suptitle(
        "Is Colombia's average female labor-force participation significantly "
        "lower than 60%?   (H0: μ ≥ 60%   vs   H1: μ < 60%)",
        fontsize=14, weight="bold", y=0.975,
    )
    fig.savefig(out_path, dpi=130, bbox_inches="tight")
    print(f"\nChart saved to: {out_path}")


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
def main():
    years, ant, cun = load_female_tgp(XLSX_PATH)
    pooled = np.concatenate([ant, cun])

    print("#" * 74)
    print("  FEMALE LABOR-FORCE PARTICIPATION (TGP) vs 60% BENCHMARK")
    print("  One-sample, one-tailed (left) t-test")
    print("#" * 74)
    print(f"\nPeriod: {years[0]}-{years[-1]}  "
          f"({len(years)} annual observations per department)")
    print(f"Sample: {len(pooled)} pooled department-year observations "
          f"(Antioquia + Cundinamarca)")

    dept_results = {
        "Antioquia": one_sample_left_test("Antioquia (female TGP)", ant),
        "Cundinamarca": one_sample_left_test("Cundinamarca (female TGP)", cun),
    }
    pooled_result = one_sample_left_test(
        "Colombia proxy — pooled (female TGP)", pooled)

    for r in dept_results.values():
        print_result(r)
    print_result(pooled_result)

    # ---- Summary table ---------------------------------------------------- #
    print("\n" + "=" * 74)
    print("  SUMMARY  (H0: mu >= 60%   vs   H1: mu < 60%,   alpha = 0.05)")
    print("=" * 74)
    print(f"  {'Sample':<26} {'n':>3} {'mean':>7} {'Δ(pp)':>7} "
          f"{'t':>8} {'p(one-tail)':>12}  Decision")
    for name in ("Antioquia", "Cundinamarca"):
        r = dept_results[name]
        dec = "below 60% (reject H0)" if r.reject else "not below (fail)"
        print(f"  {r.label:<26} {r.n:>3} {r.mean:>6.2f}% {r.mean - r.mu0:>+7.2f} "
              f"{r.t:>8.3f} {r.p_left:>12.2e}  {dec}")
    r = pooled_result
    dec = "below 60% (reject H0)" if r.reject else "not below (fail)"
    print(f"  {'POOLED (Colombia proxy)':<26} {r.n:>3} {r.mean:>6.2f}% "
          f"{r.mean - r.mu0:>+7.2f} {r.t:>8.3f} {r.p_left:>12.2e}  {dec}")

    make_plot(years, ant, cun, pooled_result, dept_results,
              os.path.join(HERE, "female_participation_60pct.png"))


if __name__ == "__main__":
    main()
