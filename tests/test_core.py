import math
import unittest

from osl_age_tools import dose_rate, luminescence_age, water_attenuation


class TestAge(unittest.TestCase):
    def test_simple_age(self):
        r = luminescence_age(25.0, 0.0, 2.5, 0.0)
        self.assertAlmostEqual(r.age_ka, 10.0)
        self.assertAlmostEqual(r.uncertainty_ka, 0.0)

    def test_uncertainty_quadrature(self):
        # 4% De error and 6% dose-rate error -> sqrt(4^2+6^2)=7.21%
        r = luminescence_age(25.0, 1.0, 2.5, 0.15)
        self.assertAlmostEqual(r.relative_uncertainty_percent, math.hypot(4, 6), places=6)
        self.assertAlmostEqual(r.uncertainty_ka, 10 * math.hypot(0.04, 0.06), places=6)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            luminescence_age(10, 1, 0, 0)
        with self.assertRaises(ValueError):
            luminescence_age(-1, 0, 2, 0)


class TestDoseRate(unittest.TestCase):
    def test_components(self):
        r = dose_rate(alpha_gy_per_ka=10, beta_gy_per_ka=1.0,
                      gamma_gy_per_ka=0.8, cosmic_gy_per_ka=0.2,
                      a_value=0.04, beta_attenuation=0.9)
        self.assertAlmostEqual(r.components_gy_per_ka["alpha"], 0.4)
        self.assertAlmostEqual(r.components_gy_per_ka["beta"], 0.9)
        self.assertAlmostEqual(r.total_gy_per_ka, 0.4 + 0.9 + 0.8 + 0.2)

    def test_uncertainty_scaled(self):
        r = dose_rate(beta_gy_per_ka=1.0, beta_attenuation=0.5, beta_uncertainty=0.2)
        self.assertAlmostEqual(r.uncertainty_gy_per_ka, 0.1)

    def test_invalid_attenuation(self):
        with self.assertRaises(ValueError):
            dose_rate(beta_gy_per_ka=1.0, beta_attenuation=1.5)



class TestWaterAttenuation(unittest.TestCase):
    def test_dry_is_unity(self):
        self.assertEqual(water_attenuation(0.0),
                         {"alpha": 1.0, "beta": 1.0, "gamma": 1.0})

    def test_hand_calculated_20_percent(self):
        # W = 0.20: alpha 1/(1+1.50*0.2)=1/1.30, beta 1/1.25, gamma 1/1.228
        f = water_attenuation(0.20)
        self.assertAlmostEqual(f["alpha"], 1 / 1.30, places=12)
        self.assertAlmostEqual(f["beta"], 0.8, places=12)
        self.assertAlmostEqual(f["gamma"], 1 / 1.228, places=12)

    def test_negative_rejected(self):
        with self.assertRaises(ValueError):
            water_attenuation(-0.05)
        with self.assertRaises(ValueError):
            dose_rate(beta_gy_per_ka=1.0, water_content=-0.05)

    def test_dose_rate_applies_water_on_top(self):
        # Dry beta 1.25 Gy/ka at W=0.20 -> 1.25 * 0.8 = 1.0 wet;
        # cosmic is not attenuated; explicit factors still multiply.
        r = dose_rate(beta_gy_per_ka=1.25, cosmic_gy_per_ka=0.2,
                      water_content=0.20)
        self.assertAlmostEqual(r.components_gy_per_ka["beta"], 1.0)
        self.assertAlmostEqual(r.components_gy_per_ka["cosmic"], 0.2)
        r2 = dose_rate(beta_gy_per_ka=1.25, beta_attenuation=0.9,
                       water_content=0.20)
        self.assertAlmostEqual(r2.components_gy_per_ka["beta"], 0.9)

    def test_default_unchanged_without_water(self):
        # No water_content -> identical to the pre-existing explicit path.
        a = dose_rate(alpha_gy_per_ka=10, beta_gy_per_ka=1.0,
                      gamma_gy_per_ka=0.8, cosmic_gy_per_ka=0.2,
                      beta_attenuation=0.9)
        b = dose_rate(alpha_gy_per_ka=10, beta_gy_per_ka=1.0,
                      gamma_gy_per_ka=0.8, cosmic_gy_per_ka=0.2,
                      beta_attenuation=0.9, water_content=0.0)
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()
