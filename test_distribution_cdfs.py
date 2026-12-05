"""Full real-line CDF branch checks for distributions.json (STA-870, STA-927, STA-986)."""

from __future__ import annotations

import json
import math
import unittest
from pathlib import Path

from scipy import stats

ROOT = Path(__file__).resolve().parent
DISTRIBUTIONS = json.loads((ROOT / "distributions.json").read_text(encoding="utf-8"))


class DistributionInfoboxCdfTests(unittest.TestCase):
    EXPECTED_CDFS = {
        "beta-distribution": r"$F(x)=0$ for $x\le0$; $I_x(\alpha,\beta)$ for $0<x<1$; $1$ for $x\ge1$",
        "binomial-distribution": r"$F(k)=0$ for $k<0$; $\sum_{j=0}^{\lfloor k\rfloor}\binom njp^j(1-p)^{n-j}$ for $0\le k<n$; $1$ for $k\ge n$",
        "gamma-distribution": r"$F(x)=0$ for $x\le0$; $\gamma(\alpha,\lambda x)/\Gamma(\alpha)$ for $x>0$",
        "geometric-distribution": r"$F(k)=0$ for $k<1$; $1-(1-p)^{\lfloor k\rfloor}$ for $k\ge1$",
        "lognormal-distribution": r"$F(x)=0$ for $x\le0$; $\Phi((\log x-\mu)/\sigma)$ for $x>0$",
        "pareto-distribution": r"$F(x)=0$ for $x<x_m$; $1-(x_m/x)^\alpha$ for $x\ge x_m$",
        "poisson-distribution": r"$F(k)=0$ for $k<0$; $e^{-\lambda}\sum_{j=0}^{\lfloor k\rfloor}\lambda^j/j!$ for $k\ge0$",
        "weibull-distribution": r"$F(x)=0$ for $x<0$; $1-e^{-(x/\lambda)^k}$ for $x\ge0$",
    }

    def test_distributions_json_cdfs_define_all_real_line_branches(self) -> None:
        for slug, expected in self.EXPECTED_CDFS.items():
            with self.subTest(slug=slug):
                self.assertEqual(DISTRIBUTIONS[slug]["cdf"], expected)

    def test_generated_infoboxes_carry_updated_cdf_branches(self) -> None:
        articles = ROOT / "articles"
        if not articles.is_dir():
            self.skipTest("Generated wiki directories are not built yet")
        for slug, expected in self.EXPECTED_CDFS.items():
            with self.subTest(slug=slug):
                text = (articles / f"{slug}.qmd").read_text(encoding="utf-8")
                self.assertIn(f"| CDF | {expected} |", text)

    def test_scipy_acceptance_pins(self) -> None:
        # STA-870: Lognormal and Weibull
        self.assertEqual(stats.lognorm.cdf(-1, s=1, scale=1), 0.0)
        self.assertEqual(stats.lognorm.cdf(0, s=1, scale=1), 0.0)
        self.assertAlmostEqual(stats.lognorm.cdf(1, s=1, scale=1), 0.5, places=12)
        self.assertEqual(stats.weibull_min.cdf(-1, c=0.5, scale=1), 0.0)
        self.assertEqual(stats.weibull_min.cdf(0, c=0.5, scale=1), 0.0)
        self.assertAlmostEqual(stats.weibull_min.cdf(1, c=0.5, scale=1), 1 - math.exp(-1), places=12)
        self.assertAlmostEqual(stats.weibull_min.cdf(1, c=2.5, scale=1), 1 - math.exp(-1), places=12)

        # STA-927: Beta and Gamma
        self.assertEqual(stats.beta.cdf(-1, 0.5, 0.5), 0.0)
        self.assertAlmostEqual(stats.beta.cdf(0.5, 0.5, 0.5), 0.5, places=12)
        self.assertEqual(stats.beta.cdf(2, 0.5, 0.5), 1.0)
        self.assertEqual(stats.gamma.cdf(-1, a=0.5, scale=1), 0.0)
        self.assertAlmostEqual(stats.gamma.cdf(1, a=1, scale=0.5), 1 - math.exp(-2), places=12)

        # STA-986: Binomial, Poisson, Geometric, Pareto
        self.assertEqual(stats.binom.cdf(-0.1, 2, 0.5), 0.0)
        self.assertAlmostEqual(stats.binom.cdf(0.9, 2, 0.5), 0.25, places=12)
        self.assertEqual(stats.binom.cdf(2, 2, 0.5), 1.0)
        self.assertEqual(stats.poisson.cdf(-0.1, 1), 0.0)
        self.assertAlmostEqual(stats.poisson.cdf(0.9, 1), math.exp(-1), places=12)
        self.assertEqual(stats.geom.cdf(0.9, 0.5), 0.0)
        self.assertAlmostEqual(stats.geom.cdf(1.9, 0.5), 0.5, places=12)
        self.assertEqual(stats.pareto.cdf(1, b=2, scale=2), 0.0)
        self.assertAlmostEqual(stats.pareto.cdf(4, b=2, scale=2), 0.75, places=12)


if __name__ == "__main__":
    unittest.main()
