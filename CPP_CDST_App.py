#!/usr/bin/env python3
"""
CPP Comorbidity Clinical Decision Support Tool (CDST)
=====================================================
Streamlit app for clinicians to input patient conditions and receive
a personalised comorbidity risk profile with cost estimates.

Based on: Master CPP Cost Model v3 (Refined DAC)
Methodology: Tewhaiti-Smith, Gannott et al. 2025

Usage:
    pip install streamlit plotly pandas
    streamlit run CPP_CDST_App.py
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from math import prod

# ══════════════════════════════════════════════════════════════
# PAGE CONFIG
# ══════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="CPP Comorbidity CDST",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ══════════════════════════════════════════════════════════════
# MODEL DATA (embedded from v3)
# ══════════════════════════════════════════════════════════════

CONDITIONS = {
    'Endometriosis': {
        'tier': 1, 'label': 'Primary pathology',
        'prev': 0.10, 'prev_dac': 0.0825,
        'color': '#E74C3C', 'icon': '🔴',
        'desc': 'Endometrial-like tissue outside the uterus causing chronic pain and inflammation.'
    },
    'PCOS': {
        'tier': 1, 'label': 'Primary pathology',
        'prev': 0.12, 'prev_dac': 0.12,
        'color': '#27AE60', 'icon': '🟢',
        'desc': 'Polycystic ovary syndrome — hormonal disorder with metabolic and reproductive effects.'
    },
    'BPS/IC': {
        'tier': 1, 'label': 'Primary pathology',
        'prev': 0.046, 'prev_dac': 0.0368,
        'color': '#3498DB', 'icon': '🔵',
        'desc': 'Bladder pain syndrome / interstitial cystitis — chronic bladder pain without infection.'
    },
    'Fibroids': {
        'tier': 2, 'label': 'Structural pathology',
        'prev': 0.25, 'prev_dac': 0.20,
        'color': '#F39C12', 'icon': '🟠',
        'desc': 'Uterine fibroids — benign smooth muscle tumours of the uterus.'
    },
    'HMB': {
        'tier': 3, 'label': 'Clinical presentation',
        'prev': 0.25, 'prev_dac': 0.0375,
        'color': '#9B59B6', 'icon': '🟣',
        'desc': 'Heavy menstrual bleeding — excessive menstrual blood loss affecting quality of life.'
    },
    'Infertility': {
        'tier': 3, 'label': 'Clinical presentation',
        'prev': 0.10, 'prev_dac': 0.015,
        'color': '#1ABC9C', 'icon': '🩵',
        'desc': 'Female infertility — inability to conceive after 12 months of unprotected intercourse.'
    },
}

# Comorbidities: (name, category, US annual cost $M, study year, {condition: RR})
COMORBIDITIES = [
    ('Depression (MDD)', 'Mental Health', 326000, 2018, {
        'Endometriosis': 1.86, 'Infertility': 2.36, 'HMB': 1.67,
        'Fibroids': 1.12, 'PCOS': 2.79, 'BPS/IC': 2.4}),
    ('Anxiety Disorders', 'Mental Health', 42000, 2019, {
        'Endometriosis': 1.49, 'Infertility': 2.10, 'HMB': 1.45,
        'PCOS': 2.75, 'BPS/IC': 2.4}),
    ('Insomnia / Sleep Disorders', 'Mental Health', 94900, 2018, {
        'Endometriosis': 1.50, 'HMB': 1.40, 'Fibroids': 1.30,
        'PCOS': 9.52, 'BPS/IC': 2.1}),
    ('Bipolar Disorder', 'Mental Health', 45200, 2019, {
        'PCOS': 1.78, 'Infertility': 1.50}),
    ('Eating Disorders', 'Mental Health', 4600, 2019, {
        'PCOS': 1.96, 'Infertility': 1.60}),
    ('PTSD', 'Mental Health', 42800, 2019, {
        'Endometriosis': 1.60, 'BPS/IC': 1.50}),
    ('Panic Disorder', 'Mental Health', 8000, 2015, {'BPS/IC': 3.0}),
    ('Suicidal Ideation (treatment)', 'Mental Health', 12500, 2020, {
        'BPS/IC': 2.50, 'PCOS': 1.80, 'Infertility': 2.00}),
    ('Coronary Heart Disease / MI', 'Cardiovascular', 219000, 2020, {
        'Endometriosis': 1.52, 'PCOS': 2.50, 'Fibroids': 1.37, 'BPS/IC': 1.65}),
    ('Stroke', 'Cardiovascular', 56200, 2020, {
        'Endometriosis': 1.34, 'PCOS': 1.71, 'Fibroids': 1.24}),
    ('Hypertension', 'Cardiovascular', 131000, 2018, {
        'PCOS': 1.70, 'Fibroids': 1.15, 'Endometriosis': 1.14}),
    ('Venous Thromboembolism', 'Cardiovascular', 9800, 2019, {
        'PCOS': 1.89, 'Endometriosis': 1.39}),
    ('Heart Failure', 'Cardiovascular', 43600, 2020, {
        'PCOS': 1.50, 'Fibroids': 1.20}),
    ('Atrial Fibrillation', 'Cardiovascular', 28200, 2020, {
        'Fibroids': 1.30, 'PCOS': 1.40}),
    ('Type 2 Diabetes', 'Metabolic', 327000, 2020, {
        'PCOS': 2.87, 'Fibroids': 1.15, 'Endometriosis': 1.21}),
    ('Metabolic Syndrome', 'Metabolic', 48000, 2019, {'PCOS': 2.88}),
    ('NAFLD / Fatty Liver', 'Metabolic', 32400, 2019, {
        'PCOS': 2.50, 'Endometriosis': 1.20}),
    ('Dyslipidemia', 'Metabolic', 28000, 2019, {'PCOS': 2.35}),
    ('Obesity (as comorbidity)', 'Metabolic', 173100, 2019, {'PCOS': 1.60}),
    ('Autoimmune Thyroid / Hashimoto', 'Autoimmune', 8600, 2019, {
        'PCOS': 3.27, 'BPS/IC': 2.77, 'Endometriosis': 1.64}),
    ('Rheumatoid Arthritis', 'Autoimmune', 41600, 2018, {
        'BPS/IC': 1.52, 'Endometriosis': 1.35}),
    ('Sjogren Syndrome', 'Autoimmune', 2500, 2018, {
        'BPS/IC': 1.96, 'Endometriosis': 1.40}),
    ('SLE (Lupus)', 'Autoimmune', 13000, 2019, {
        'BPS/IC': 1.60, 'Endometriosis': 1.40}),
    ('Inflammatory Bowel Disease', 'Autoimmune', 25800, 2020, {
        'BPS/IC': 1.50, 'Endometriosis': 1.50}),
    ('Celiac Disease', 'Autoimmune', 4600, 2019, {
        'Endometriosis': 1.50, 'Infertility': 1.80}),
    ('Endometrial Cancer', 'Cancer', 3600, 2020, {
        'PCOS': 4.07, 'Fibroids': 2.46, 'HMB': 1.50, 'Endometriosis': 1.40}),
    ('Ovarian Cancer', 'Cancer', 5800, 2020, {
        'Endometriosis': 1.93, 'Infertility': 1.52, 'PCOS': 1.40}),
    ('Breast Cancer', 'Cancer', 18700, 2020, {
        'Infertility': 1.15, 'PCOS': 1.30}),
    ('Bladder Cancer', 'Cancer', 5300, 2020, {'BPS/IC': 2.95}),
    ('Thyroid Cancer', 'Cancer', 2800, 2020, {
        'PCOS': 1.50, 'Endometriosis': 1.40}),
    ('All-Site Cancer (excess)', 'Cancer', 208000, 2020, {'Fibroids': 1.40}),
    ('Irritable Bowel Syndrome', 'Pain / COPC', 28000, 2020, {
        'Endometriosis': 2.50, 'BPS/IC': 7.40, 'PCOS': 1.30}),
    ('Fibromyalgia', 'Pain / COPC', 35200, 2019, {
        'Endometriosis': 2.00, 'BPS/IC': 6.80}),
    ('Chronic Fatigue Syndrome', 'Pain / COPC', 24000, 2020, {
        'BPS/IC': 7.50, 'Endometriosis': 1.80}),
    ('Migraine / Headache', 'Pain / COPC', 36000, 2020, {
        'Endometriosis': 1.60, 'BPS/IC': 2.68, 'PCOS': 1.30}),
    ('TMJ Disorders', 'Pain / COPC', 4000, 2018, {
        'BPS/IC': 3.00, 'Endometriosis': 1.50}),
    ('Low Back Pain', 'Pain / COPC', 134800, 2016, {
        'Endometriosis': 1.30, 'BPS/IC': 1.50}),
    ('Vulvodynia', 'Gynecologic Pain', 5000, 2018, {
        'BPS/IC': 2.30, 'Endometriosis': 1.80}),
    ('Iron Deficiency Anemia', 'Hematologic', 5400, 2019, {
        'HMB': 4.12, 'Fibroids': 2.50, 'Endometriosis': 1.60}),
    ('Gestational Hypertension', 'Obstetric', 8200, 2020, {
        'PCOS': 2.58, 'Fibroids': 1.69}),
    ('Preeclampsia', 'Obstetric', 6200, 2020, {
        'PCOS': 1.87, 'Fibroids': 1.49, 'Endometriosis': 1.30}),
    ('Gestational Diabetes', 'Obstetric', 7800, 2020, {
        'PCOS': 2.83, 'Fibroids': 1.30, 'Endometriosis': 1.20}),
    ('Preterm Birth', 'Obstetric', 26200, 2020, {
        'Fibroids': 1.56, 'PCOS': 1.52, 'Endometriosis': 1.50, 'Infertility': 1.40}),
    ('Cesarean Delivery (excess)', 'Obstetric', 12600, 2020, {
        'Fibroids': 3.70, 'PCOS': 1.39, 'Endometriosis': 1.60, 'Infertility': 1.50}),
    ('Placenta Previa', 'Obstetric', 1800, 2020, {
        'Fibroids': 2.81, 'Endometriosis': 1.70}),
    ('Miscarriage / Pregnancy Loss', 'Obstetric', 8400, 2020, {
        'PCOS': 1.50, 'Endometriosis': 1.76, 'Fibroids': 1.40, 'Infertility': 1.60}),
    ('Female Sexual Dysfunction', 'Sexual / QoL', 12000, 2019, {
        'BPS/IC': 3.00, 'Endometriosis': 2.00, 'HMB': 1.50}),
    ('Pelvic Floor Dysfunction', 'Sexual / QoL', 26300, 2019, {
        'BPS/IC': 2.50, 'Endometriosis': 1.80, 'Fibroids': 1.50}),
    ('Opioid Use Disorder', 'Substance Use', 78500, 2019, {
        'BPS/IC': 1.75, 'Endometriosis': 1.50, 'Fibroids': 1.20}),
    ('Gallbladder Disease', 'Hepatic', 6300, 2019, {
        'PCOS': 1.50, 'Endometriosis': 1.30}),
    ('Acne (severe)', 'Dermatologic', 3200, 2019, {'PCOS': 2.50}),
    ('Hirsutism', 'Dermatologic', 1800, 2019, {'PCOS': 3.00}),
    ('Alopecia (androgenic)', 'Dermatologic', 4800, 2019, {'PCOS': 2.00}),
    ('Urinary Retention / Hydronephrosis', 'Urologic', 4200, 2019, {'Fibroids': 2.50}),
    ('Fatigue (chronic)', 'Fatigue', 18200, 2019, {
        'HMB': 4.12, 'BPS/IC': 2.00, 'Endometriosis': 1.80, 'PCOS': 1.60}),
]

CPI = {
    2000: 2.10, 2002: 1.87, 2004: 1.72, 2006: 1.63, 2008: 1.52,
    2010: 1.43, 2012: 1.35, 2014: 1.27, 2015: 1.24, 2016: 1.21,
    2017: 1.18, 2018: 1.15, 2019: 1.12, 2020: 1.10, 2021: 1.07,
    2022: 1.03, 2023: 1.00, 2024: 0.97, 2025: 1.00,
}

CATEGORIES = sorted(set(c[1] for c in COMORBIDITIES))
CAT_COLORS = {
    'Mental Health': '#E74C3C',
    'Cardiovascular': '#3498DB',
    'Metabolic': '#F39C12',
    'Autoimmune': '#9B59B6',
    'Cancer': '#2C3E50',
    'Pain / COPC': '#E67E22',
    'Gynecologic Pain': '#E91E63',
    'Hematologic': '#C0392B',
    'Obstetric': '#1ABC9C',
    'Sexual / QoL': '#8E44AD',
    'Substance Use': '#7F8C8D',
    'Hepatic': '#16A085',
    'Dermatologic': '#D4AC0D',
    'Urologic': '#2980B9',
    'Fatigue': '#A04000',
}

# ══════════════════════════════════════════════════════════════
# COMPUTATION
# ══════════════════════════════════════════════════════════════

def af(p, rr):
    """Attributable fraction (Levin formula)."""
    if rr <= 1 or p <= 0:
        return 0.0
    return p * (rr - 1) / (p * (rr - 1) + 1)

def compute_profile(selected_conditions, use_dac=True):
    """Compute comorbidity risk profile for selected conditions."""
    results = []
    for (name, cat, us_cost, yr, cond_rrs) in COMORBIDITIES:
        cpi_f = CPI.get(yr, 1.0)
        cost_2025 = us_cost * cpi_f

        individual_afs = {}
        relevant_rrs = {}
        for cond in selected_conditions:
            if cond in cond_rrs:
                p = CONDITIONS[cond]['prev_dac'] if use_dac else CONDITIONS[cond]['prev']
                a = af(p, cond_rrs[cond])
                individual_afs[cond] = a
                relevant_rrs[cond] = cond_rrs[cond]

        active = [a for a in individual_afs.values() if a > 0]
        if active:
            joint = 1 - prod(1 - a for a in active)
        else:
            joint = 0

        excess = cost_2025 * joint
        max_rr = max(relevant_rrs.values()) if relevant_rrs else 1.0
        driver = max(relevant_rrs, key=relevant_rrs.get) if relevant_rrs else ''

        results.append({
            'Comorbidity': name,
            'Category': cat,
            'US Cost 2025 ($M)': round(cost_2025, 0),
            'Joint AF': round(joint, 5),
            'Excess Cost ($M)': round(excess, 1),
            'Highest RR': round(max_rr, 2),
            'Primary Driver': driver,
            'N Conditions': len(active),
            'individual_afs': individual_afs,
            'relevant_rrs': relevant_rrs,
        })

    results.sort(key=lambda x: -x['Joint AF'])
    return results

# ══════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════

st.sidebar.title("Patient Conditions")
st.sidebar.markdown("Select the patient's diagnosed conditions:")

selected = []
for cond, info in CONDITIONS.items():
    tier_label = f"T{info['tier']}"
    if st.sidebar.checkbox(
        f"{info['icon']} {cond} ({tier_label})",
        key=cond,
        help=info['desc']
    ):
        selected.append(cond)

st.sidebar.divider()

use_dac = st.sidebar.toggle(
    "Apply DAC correction",
    value=True,
    help="Diagnostic Attribution Correction adjusts prevalences to avoid double-counting "
         "patients across overlapping conditions (Tewhaiti-Smith, Gannott et al. 2025)."
)

show_all = st.sidebar.toggle(
    "Show all comorbidities",
    value=False,
    help="Show comorbidities even if they have zero attributable fraction for selected conditions."
)

st.sidebar.divider()
st.sidebar.markdown("**Model**: Master CPP v3 (Refined DAC)")
st.sidebar.markdown("**Method**: Tewhaiti-Smith, Gannott et al. 2025")
st.sidebar.markdown("**AF Formula**: Yadav & Azziz 2023 (eLife)")
st.sidebar.caption("For clinical decision support only. Not a substitute for clinical judgement.")

# ══════════════════════════════════════════════════════════════
# MAIN CONTENT
# ══════════════════════════════════════════════════════════════

st.title("CPP Comorbidity Risk Profile")
st.markdown("*Clinical Decision Support Tool — Chronic Pelvic Pain Conditions*")

if not selected:
    st.info("Select one or more conditions from the sidebar to generate a risk profile.")
    st.markdown("---")

    # Show overview when nothing selected
    st.subheader("Model Overview")
    col1, col2, col3 = st.columns(3)
    col1.metric("Conditions", "6")
    col2.metric("Comorbidities", "53")
    col3.metric("Clinical Domains", "12")

    st.markdown("""
    This tool uses the **Attributable Fraction (AF) framework** from Yadav & Azziz (2023)
    combined with the **Diagnostic Attribution Correction (DAC)** from Tewhaiti-Smith,
    Gannott et al. (2025) to compute a personalised comorbidity risk profile based on
    a patient's diagnosed CPP-related conditions.

    **How it works:**
    1. Select the patient's diagnosed conditions in the sidebar
    2. The model computes the attributable fraction for each of 53 downstream comorbidities
    3. Where conditions overlap, a joint AF prevents double-counting
    4. Results are ranked by risk magnitude and displayed with interactive charts

    **Clinical hierarchy:**
    - **Tier 1** (Primary pathologies): Endometriosis, PCOS, BPS/IC
    - **Tier 2** (Structural): Fibroids
    - **Tier 3** (Presentations): HMB, Infertility
    """)
    st.stop()

# ── Compute ──
results = compute_profile(selected, use_dac=use_dac)
if not show_all:
    results = [r for r in results if r['Joint AF'] > 0]

total_excess = sum(r['Excess Cost ($M)'] for r in results)

# ── Header metrics ──
st.markdown("### Patient Profile")
cond_chips = " + ".join([f"**{CONDITIONS[c]['icon']} {c}**" for c in selected])
st.markdown(f"Conditions: {cond_chips}")
dac_status = "DAC-adjusted" if use_dac else "Raw prevalences"
st.caption(f"Prevalence mode: {dac_status}")

st.markdown("---")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Conditions Selected", len(selected))
col2.metric("Comorbidities at Risk", len([r for r in results if r['Joint AF'] > 0]))
col3.metric("Total Excess Cost", f"${total_excess/1000:,.1f}B")
col4.metric("Highest Risk",
            f"{results[0]['Comorbidity']}" if results else "None",
            f"AF = {results[0]['Joint AF']:.1%}" if results else "")

# ══════════════════════════════════════════════════════════════
# TAB LAYOUT
# ══════════════════════════════════════════════════════════════

tab1, tab2, tab3, tab4 = st.tabs([
    "Risk Profile", "Cost Breakdown", "Category Analysis", "Data Table"
])

# ── TAB 1: Risk Profile (horizontal bar chart) ──
with tab1:
    st.subheader("Comorbidity Risk Ranking")
    st.caption("Ranked by joint attributable fraction (AF). Higher AF = stronger association.")

    top_n = min(20, len(results))
    top = results[:top_n]

    fig_risk = go.Figure()
    fig_risk.add_trace(go.Bar(
        y=[r['Comorbidity'] for r in reversed(top)],
        x=[r['Joint AF'] * 100 for r in reversed(top)],
        orientation='h',
        marker_color=[CAT_COLORS.get(r['Category'], '#95A5A6') for r in reversed(top)],
        text=[f"{r['Joint AF']:.1%} ({r['Primary Driver']})" for r in reversed(top)],
        textposition='outside',
        hovertemplate='%{y}<br>AF: %{x:.2f}%<br>Driver: %{text}<extra></extra>'
    ))
    fig_risk.update_layout(
        height=max(400, top_n * 28),
        xaxis_title="Joint Attributable Fraction (%)",
        yaxis_title="",
        margin=dict(l=10, r=200, t=30, b=40),
        showlegend=False,
    )
    st.plotly_chart(fig_risk, width='stretch')

    # Risk alerts
    high_risk = [r for r in results if r['Joint AF'] > 0.10]
    if high_risk:
        st.warning(f"**{len(high_risk)} comorbidities with AF > 10%** — consider targeted screening:")
        for r in high_risk[:10]:
            rr_parts = ", ".join([f"{c}: RR {rr}" for c, rr in r['relevant_rrs'].items()])
            st.markdown(f"- **{r['Comorbidity']}** (AF {r['Joint AF']:.1%}) — {rr_parts}")

# ── TAB 2: Cost Breakdown (treemap) ──
with tab2:
    st.subheader("Excess Cost Attribution")
    st.caption("Size = excess cost attributable to selected conditions. Color = clinical category.")

    cost_data = [r for r in results if r['Excess Cost ($M)'] > 0]
    if cost_data:
        df_cost = pd.DataFrame(cost_data)
        fig_tree = px.treemap(
            df_cost,
            path=['Category', 'Comorbidity'],
            values='Excess Cost ($M)',
            color='Category',
            color_discrete_map=CAT_COLORS,
            hover_data=['Joint AF', 'Highest RR', 'Primary Driver'],
        )
        fig_tree.update_layout(height=600, margin=dict(l=10, r=10, t=30, b=10))
        st.plotly_chart(fig_tree, width='stretch')

        # Top 10 costs
        st.markdown("**Top 10 by excess cost:**")
        for i, r in enumerate(sorted(cost_data, key=lambda x: -x['Excess Cost ($M)'])[:10], 1):
            st.markdown(
                f"{i}. **{r['Comorbidity']}** — ${r['Excess Cost ($M)']:,.0f}M "
                f"(AF {r['Joint AF']:.1%}, driver: {r['Primary Driver']})"
            )
    else:
        st.info("No excess costs for selected conditions.")

# ── TAB 3: Category Analysis ──
with tab3:
    st.subheader("Risk by Clinical Category")

    cat_totals = {}
    for r in results:
        cat = r['Category']
        if cat not in cat_totals:
            cat_totals[cat] = {'cost': 0, 'count': 0, 'max_af': 0}
        cat_totals[cat]['cost'] += r['Excess Cost ($M)']
        cat_totals[cat]['count'] += 1
        cat_totals[cat]['max_af'] = max(cat_totals[cat]['max_af'], r['Joint AF'])

    cat_df = pd.DataFrame([
        {
            'Category': cat,
            'Excess Cost ($M)': round(d['cost'], 0),
            'N Comorbidities': d['count'],
            'Highest AF': f"{d['max_af']:.1%}",
        }
        for cat, d in sorted(cat_totals.items(), key=lambda x: -x[1]['cost'])
    ])

    fig_cat = go.Figure()
    fig_cat.add_trace(go.Bar(
        x=[c for c in cat_df['Category']],
        y=[c for c in cat_df['Excess Cost ($M)']],
        marker_color=[CAT_COLORS.get(c, '#95A5A6') for c in cat_df['Category']],
        text=[f"${v/1000:,.1f}B" for v in cat_df['Excess Cost ($M)']],
        textposition='outside',
    ))
    fig_cat.update_layout(
        height=400,
        yaxis_title="Excess Cost ($M)",
        xaxis_title="",
        margin=dict(l=10, r=10, t=30, b=80),
        xaxis_tickangle=-45,
    )
    st.plotly_chart(fig_cat, width='stretch')
    st.dataframe(cat_df, width='stretch', hide_index=True)

    # Condition contribution breakdown
    st.markdown("---")
    st.subheader("Per-Condition Contribution")
    st.caption("How much does each selected condition contribute to the total risk?")

    cond_excess = {c: 0 for c in selected}
    for r in results:
        for c in selected:
            if c in r['individual_afs']:
                p = CONDITIONS[c]['prev_dac'] if use_dac else CONDITIONS[c]['prev']
                cond_excess[c] += r['US Cost 2025 ($M)'] * r['individual_afs'][c]

    fig_cond = go.Figure()
    fig_cond.add_trace(go.Bar(
        x=list(cond_excess.keys()),
        y=list(cond_excess.values()),
        marker_color=[CONDITIONS[c]['color'] for c in cond_excess],
        text=[f"${v/1000:,.1f}B" for v in cond_excess.values()],
        textposition='outside',
    ))
    fig_cond.update_layout(
        height=350,
        yaxis_title="Individual Excess Cost ($M)",
        margin=dict(l=10, r=10, t=30, b=40),
    )
    st.plotly_chart(fig_cond, width='stretch')
    st.caption("Note: individual contributions sum to more than the de-duplicated total because the joint AF removes overlap.")

# ── TAB 4: Data Table ──
with tab4:
    st.subheader("Full Results Table")
    df_display = pd.DataFrame([
        {
            'Comorbidity': r['Comorbidity'],
            'Category': r['Category'],
            'RRs': ", ".join([f"{c}:{rr}" for c, rr in r['relevant_rrs'].items()]),
            'Joint AF': f"{r['Joint AF']:.3%}",
            'Excess Cost ($M)': f"${r['Excess Cost ($M)']:,.0f}",
            'Primary Driver': r['Primary Driver'],
            '# Conditions': r['N Conditions'],
        }
        for r in results
    ])
    st.dataframe(df_display, width='stretch', hide_index=True, height=600)

    csv = df_display.to_csv(index=False)
    st.download_button(
        "Download as CSV",
        csv,
        "cpp_comorbidity_profile.csv",
        "text/csv",
    )

# ── Footer ──
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #7f8c8d; font-size: 0.85em;'>
<b>CPP Comorbidity CDST v1.0</b><br>
Model: Master CPP Cost Model v3 (Refined DAC) | AF: Yadav & Azziz 2023 (eLife)<br>
DAC: Tewhaiti-Smith, Gannott et al. 2025 (Women, MDPI)<br>
For clinical decision support only. Not a substitute for clinical judgement.
</div>
""", unsafe_allow_html=True)
