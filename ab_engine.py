import pandas as pd
import numpy as np
import scipy.stats as stats
import statsmodels.stats.power as power
from faker import Faker

# Logic for A/B Testing Engine

def power_analysis(baseline_conversion, mde, power_val=0.8, alpha=0.05):
    """
    Calculate required sample size for an A/B test.
    baseline_conversion: Current conversion rate (e.g., 0.1)
    mde: Minimum Detectable Effect as a relative percentage (e.g., 0.1 for 10% relative uplift)
    alpha: Significance level
    power_val: Power level
    """
    # Relative to absolute uplift
    effect_size = (baseline_conversion * (1 + mde)) - baseline_conversion
    # Cohen's h for proportions
    h = 2 * (np.arcsin(np.sqrt(baseline_conversion + effect_size)) - np.arcsin(np.sqrt(baseline_conversion)))
    
    analysis = power.TTestIndPower()
    sample_size = analysis.solve_power(effect_size=h, alpha=alpha, power=power_val, ratio=1.0)
    
    return int(np.ceil(sample_size))

def srm_check(control_count, variant_count, expected_ratio=0.5):
    """
    Check for Sample Ratio Mismatch (SRM) using Chi-Squared test.
    """
    total = control_count + variant_count
    expected = [total * expected_ratio, total * (1 - expected_ratio)]
    observed = [control_count, variant_count]
    
    # Chi-squared goodness of fit test
    chi2, p_value = stats.chisquare(observed, f_exp=expected)
    
    return p_value < 0.05, p_value # True if SRM exists (p < 0.05)

def z_test(control_conv, control_count, variant_conv, variant_count):
    """
    Perform a two-proportion Z-test.
    """
    # Standard errors
    p_pool = (control_conv * control_count + variant_conv * variant_count) / (control_count + variant_count)
    se = np.sqrt(p_pool * (1 - p_pool) * (1 / control_count + 1 / variant_count))
    
    # Z-statistic
    z_stat = (variant_conv - control_conv) / se
    p_value = 2 * (1 - stats.norm.cdf(abs(z_stat)))
    
    # Confidence Interval (Approximate)
    diff = variant_conv - control_conv
    ci_low = diff - 1.96 * se
    ci_high = diff + 1.96 * se
    
    return p_value, z_stat, (ci_low, ci_high)

def generate_experiments():
    """
    Generate three Glovo-style experiment scenarios.
    """
    experiments = [
        {
            'name': 'Free Delivery Threshold Change',
            'control_cr': 0.12,
            'variant_cr': 0.135,
            'control_n': 5000,
            'variant_n': 5000,
            'metric': 'Conversion Rate'
        },
        {
            'name': 'New Carousel Design in App',
            'control_cr': 0.08,
            'variant_cr': 0.085,
            'control_n': 12000,
            'variant_n': 11950,
            'metric': 'Order Frequency (Conversion)'
        },
        {
            'name': 'Post-order Gamification Feature',
            'control_cr': 0.25,
            'variant_cr': 0.26,
            'control_n': 2000,
            'variant_n': 1800, # Potential SRM here
            'metric': 'Retention Rate'
        }
    ]
    return experiments

if __name__ == "__main__":
    print("Pre-experiment power analysis (Baseline 10%, MDE 5%):", power_analysis(0.1, 0.05))
