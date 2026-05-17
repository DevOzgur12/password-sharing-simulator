import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# Page title and description
st.set_page_config(page_title="Password Sharing Ethics Simulator", layout="wide")
st.title("🔐 Password Sharing Ethics Simulator")
st.markdown("""
This simulator shows how **password sharing** among employees leads to **data breaches** over time.
Use the controls below to adjust the parameters and see the results.
""")

# Sidebar for user inputs
st.sidebar.header("📊 Simulation Parameters")

# Input parameters
N = st.sidebar.number_input("Number of Employees (N)", min_value=1, max_value=1000, value=20, step=5)
S = st.sidebar.slider("Weekly Password Sharing Rate (S)", min_value=0.0, max_value=1.0, value=0.3, step=0.05)
B = st.sidebar.slider("Breach Risk per Sharing Event (B)", min_value=0.0, max_value=1.0, value=0.2, step=0.05)
weeks = st.sidebar.slider("Number of Weeks to Simulate", min_value=1, max_value=52, value=12, step=1)

# Show current parameters
st.sidebar.markdown("---")
st.sidebar.markdown("### Current Values")
st.sidebar.write(f"🏢 Employees: **{N}**")
st.sidebar.write(f"📤 Sharing Rate: **{S*100:.0f}%**")
st.sidebar.write(f"💥 Breach Risk: **{B*100:.0f}%**")
st.sidebar.write(f"📅 Weeks: **{weeks}**")

# Run simulation button
run_button = st.sidebar.button("🔄 Run Simulation", use_container_width=True)

# Initialize or run simulation
if run_button or 'results' not in st.session_state:
    # Calculate results
    sharers_per_week = N * S
    breaches_per_week = sharers_per_week * B
    weekly_breaches = [breaches_per_week] * weeks
    cumulative_breaches = np.cumsum(weekly_breaches)
    
    # Create dataframe
    results_df = pd.DataFrame({
        "Week": range(1, weeks + 1),
        "Employees Who Share": [sharers_per_week] * weeks,
        "Breaches This Week": weekly_breaches,
        "Cumulative Breaches": cumulative_breaches
    })
    
    st.session_state.results = results_df
    st.session_state.total_breaches = cumulative_breaches[-1]
    st.session_state.sharers = sharers_per_week
    st.session_state.breaches_weekly = breaches_per_week

# Display results if they exist
if 'results' in st.session_state:
    results_df = st.session_state.results
    total_breaches = st.session_state.total_breaches
    sharers = st.session_state.sharers
    breaches_weekly = st.session_state.breaches_weekly
    
    # Main results area
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("📤 Employees Sharing Per Week", f"{sharers:.1f}", 
                  help=f"{S*100:.0f}% of {N} employees")
    
    with col2:
        st.metric("💥 Expected Breaches Per Week", f"{breaches_weekly:.2f}",
                  help=f"{breaches_weekly:.2f} breaches each week")
    
    with col3:
        st.metric("⚠️ Total Expected Breaches", f"{total_breaches:.2f}",
                  help=f"Over {weeks} weeks")
    
    st.markdown("---")
    
    # Two columns: table and graph
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📋 Simulation Results Table")
        st.dataframe(results_df.style.format({
            "Employees Who Share": "{:.1f}",
            "Breaches This Week": "{:.2f}",
            "Cumulative Breaches": "{:.2f}"
        }), use_container_width=True)
    
    with col2:
        st.subheader("📈 Cumulative Breaches Over Time")
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.plot(results_df["Week"], results_df["Cumulative Breaches"], 
                marker='o', linewidth=2, markersize=6, color='red')
        ax.set_xlabel("Week")
        ax.set_ylabel("Cumulative Expected Breaches")
        ax.set_title(f"Password Sharing Impact Over {weeks} Weeks")
        ax.grid(True, linestyle='--', alpha=0.7)
        ax.axhline(y=total_breaches, color='gray', linestyle=':', alpha=0.5, 
                   label=f"Final: {total_breaches:.1f}")
        ax.legend()
        st.pyplot(fig)
    
    st.markdown("---")
    
    # What-If Scenarios Section
    st.subheader("🔍 What-If Scenario Analysis")
    st.markdown("Compare how different sharing rates affect total breaches:")
    
    # Different sharing rates to test
    test_rates = [0.05, 0.1, 0.2, 0.3, 0.4, 0.5]
    scenario_results = []
    
    for rate in test_rates:
        total = N * rate * B * weeks
        scenario_results.append({
            "Sharing Rate": f"{rate*100:.0f}%",
            "Total Expected Breaches": round(total, 2)
        })
    
    scenario_df = pd.DataFrame(scenario_results)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.dataframe(scenario_df, use_container_width=True)
    
    with col2:
        fig2, ax2 = plt.subplots(figsize=(5, 4))
        rates_pct = [r*100 for r in test_rates]
        totals = [r for r in scenario_df["Total Expected Breaches"]]
        bars = ax2.bar(rates_pct, totals, color='steelblue')
        ax2.set_xlabel("Sharing Rate (%)")
        ax2.set_ylabel("Total Expected Breaches")
        ax2.set_title("Impact of Sharing Rate on Breaches")
        
        # Add value labels on bars
        for bar, val in zip(bars, totals):
            ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5, 
                    f'{val:.1f}', ha='center', va='bottom', fontsize=9)
        
        st.pyplot(fig2)
    
    # Interpretation section
    st.markdown("---")
    st.subheader("💡 Interpretation & Ethical Implications")
    
    if total_breaches < 5:
        st.success(f"✅ With a sharing rate of {S*100:.0f}%, the risk is relatively low ({total_breaches:.1f} expected breaches over {weeks} weeks). However, any password sharing violates confidentiality ethics.")
    elif total_breaches < 15:
        st.warning(f"⚠️ With a sharing rate of {S*100:.0f}%, the expected {total_breaches:.1f} breaches over {weeks} weeks is moderate. Ethics training could reduce this risk.")
    else:
        st.error(f"🔴 CRITICAL: With a sharing rate of {S*100:.0f}%, the expected {total_breaches:.1f} breaches over {weeks} weeks is dangerously high. Immediate ethics training and policy enforcement are required!")
    
    st.markdown(f"""
    **Key Takeaways:**
    - Each week, **{sharers:.1f} employees** share passwords ({S*100:.0f}% of {N} employees)
    - This leads to **{breaches_weekly:.2f} expected breaches per week**
    - Over {weeks} weeks, that is **{total_breaches:.2f} total expected breaches**
    - **Reducing sharing rate** through ethics training dramatically lowers risk
    
    **Ethical Principle Violated:** Confidentiality - The right to keep information private and only accessible to authorized individuals.
    """)

else:
    st.info("👈 Click the **Run Simulation** button in the sidebar to see results!")

# Footer
st.markdown("---")
st.caption("CS 4500: Ethics in Information Technology - Password Sharing Simulation Project")