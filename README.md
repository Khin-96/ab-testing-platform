# A/B Test Analysis Engine (Glovo-style)

This is a comprehensive A/B testing analysis toolkit designed for growth and product analysts. It provides beyond-the-basics analysis, including pre-experiment power analysis and SRM detection, common in fast-scaling tech companies.

## Key Features
- **Pre-Experiment Power Analysis**: Calculates required sample size and duration based on historical conversion rates and desired Minimum Detectable Effect (MDE).
- **Statistical Testing**: Implements two-proportion Z-tests with 95% confidence intervals and p-value calculation.
- **SRM Detection (Sample Ratio Mismatch)**: Automatically checks for biased user assignment using Chi-squared tests, signaling data quality issues or randomization bias.
- **Automated Verdicts**: Translates complex statistics into actionable "plain-English" recommendations for stakeholders.

## Sample Ratio Mismatch (SRM) Implementation
Many A/B tests suffer from SRM, which invalidates results. This project implements a Chi-squared goodness-of-fit test to detect if the observed sample size deviates significantly from the expected ratio.

```python
def srm_check(control_count, variant_count, expected_ratio=0.5):
    """
    Check for Sample Ratio Mismatch (SRM) using Chi-Squared test.
    Returns: True if SRM exists (p < 0.05).
    """
    total = control_count + variant_count
    expected = [total * expected_ratio, total * (1 - expected_ratio)]
    observed = [control_count, variant_count]
    
    # Chi-squared goodness of fit test
    chi2, p_value = stats.chisquare(observed, f_exp=expected)
    
    return p_value < 0.05, p_value 
```

## How to Run
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Launch the dashboard:
   ```bash
   streamlit run app.py
   ```

## Technologies Used
- **Python**: `scipy.stats`, `statsmodels`, `pandas`, `numpy`
- **Dashboard**: `streamlit`, `plotly`
- **Analytics**: A/B Testing, Power Analysis, SRM Detection
