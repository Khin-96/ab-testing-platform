import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from ab_engine import power_analysis, srm_check, z_test, generate_experiments

# Page config
st.set_page_config(page_title="A/B Test Analysis Engine", layout="wide")

st.title("🧪 A/B Test Analysis Engine")
st.markdown("""
A robust platform for planning and analyzing A/B experiments, essential for product-led growth teams at companies like Glovo.
This tool includes pre-experiment power analysis, SRM (Sample Ratio Mismatch) detection, and automated statistical testing.
""")

# Sidebar for common configurations
st.sidebar.header("🔧 Settings (Significance Level: 0.05)")
alpha = 0.05
power_val = 0.8

# Tabs for different functionalities
tab1, tab2, tab3 = st.tabs(["🚀 Experiment Planning", "📊 Result Analysis", "🔬 Case Studies (Simulated)"])

with tab1:
    st.header("Pre-Experiment Power Analysis")
    st.info("💡 Always calculate your required sample size before starting an experiment to avoid 'p-hacking' and inconclusive results.")
    
    col_planning_1, col_planning_2 = st.columns(2)
    
    with col_planning_1:
        baseline_conv = st.number_input("Baseline Conversion Rate (%)", value=5.0, min_value=0.1, max_value=99.0) / 100
        mde = st.number_input("Minimum Detectable Effect (Relative % Change)", value=8.0, min_value=1.0) / 100
        
    with col_planning_2:
        required_n = power_analysis(baseline_conv, mde, power_val, alpha)
        st.metric("Total Required Sample Size", f"{required_n:,}")
        st.write(f"This means you need **{required_n // 2:,}** users per variation (Control & Variant).")

with tab2:
    st.header("Analyze Experiment Results")
    
    col_analysis_1, col_analysis_2 = st.columns(2)
    
    with col_analysis_1:
        st.subheader("Control Group")
        control_n = st.number_input("Control Count (n)", value=10000, step=1)
        control_conv_val = st.number_input("Control Conversions", value=1200, step=1)
        control_cr = control_conv_val / control_n if control_n > 0 else 0
        st.write(f"Current CR: {control_cr:.2%}")
        
    with col_analysis_2:
        st.subheader("Variant Group")
        variant_n = st.number_input("Variant Count (n)", value=10050, step=1)
        variant_conv_val = st.number_input("Variant Conversions", value=1350, step=1)
        variant_cr = variant_conv_val / variant_n if variant_n > 0 else 0
        st.write(f"Current CR: {variant_cr:.2%}")

    if st.button("Run Statistical Analysis"):
        # SRM Check
        srm_failed, srm_p_value = srm_check(control_n, variant_n)
        
        if srm_failed:
            st.error(f"⚠️ SRM (Sample Ratio Mismatch) detected! (p = {srm_p_value:.4f}).")
            st.write("The distribution of users between control and variant is biased. This suggests an issue with randomization or data logging.")
        else:
            p_val, z_stat, (ci_low, ci_high) = z_test(control_cr, control_n, variant_cr, variant_n)
            uplift = (variant_cr - control_cr) / control_cr if control_cr > 0 else 0
            
            st.success("✅ No SRM detected. Proceeding with analysis.")
            
            # Metrics display
            col_res_1, col_res_2, col_res_3 = st.columns(3)
            col_res_1.metric("Relative Uplift %", f"{uplift:.2%}")
            col_res_2.metric("P-Value", f"{p_val:.4f}")
            col_res_3.metric("Z-Statistic", f"{z_stat:.2f}")

            # Verdict logic
            if p_val < alpha:
                verdict = "Significant!" if uplift > 0 else "Significantly Negative!"
                st.balloons() if uplift > 0 else None
                st.markdown(f"**Verdict: {verdict}**")
                st.write(f"Uplift is within 95% CI: [{ci_low:.4%}, {ci_high:.4%}]")
            else:
                st.markdown("**Verdict: Not Significant.**")
                st.write(f"The observed difference could be due to noise. We recommend continuing the test until target sample size is reached or reconsidering the hypothesis.")

with tab3:
    st.header("Simulated Case Studies")
    simulated_exps = generate_experiments()
    
    for exp in simulated_exps:
        with st.expander(f"Case Study: {exp['name']}"):
            st.write(f"Metric: {exp['metric']}")
            
            # Calculate results
            p_val, _, _ = z_test(exp['control_cr'], exp['control_n'], exp['variant_cr'], exp['variant_n'])
            srm_failed, _ = srm_check(exp['control_n'], exp['variant_n'])
            
            st.write(f"Control: n={exp['control_n']}, CR={exp['control_cr']:.1%}")
            st.write(f"Variant: n={exp['variant_n']}, CR={exp['variant_cr']:.1%}")
            
            if srm_failed:
                st.warning("Experiment Status: BIAS DETECTED (SRM)")
            elif p_val < alpha:
                st.success("Experiment Status: SUCCESS (Significant Uplift)")
            else:
                st.info("Experiment Status: NEUTRAL (No Signal)")
