# CPP Comorbidity CDST: Clinical Decision Support Tool
## Personalised Comorbidity Risk Profiling for Chronic Pelvic Pain Conditions

### Overview

The CPP Comorbidity CDST is an interactive clinical decision support tool that generates personalised comorbidity risk profiles for patients with chronic pelvic pain (CPP) conditions. Built on the Master CPP Cost Model v3 (Refined DAC), the tool computes joint attributable fractions across 55 downstream comorbidities for any combination of six primary CPP-related conditions, enabling clinicians to identify elevated-risk comorbidities and prioritise screening.

The underlying model represents the most comprehensive cost-of-illness analysis of CPP conditions to date, quantifying a US national excess burden of $529.8 billion across six conditions and 55 comorbidities with diagnostic attribution correction (DAC) to prevent double-counting of patients across overlapping diagnoses.

### Clinical Conditions Modelled

The tool supports six conditions organised in a three-tier diagnostic hierarchy:

| Tier | Condition | Raw Prevalence | DAC-Adjusted |
|------|-----------|---------------|--------------|
| 1 — Primary Pathology | Endometriosis | 10.0% | 8.25% |
| 1 — Primary Pathology | PCOS | 12.0% | 12.0% |
| 1 — Primary Pathology | BPS/IC | 4.6% | 3.68% |
| 2 — Structural | Fibroids | 25.0% | 20.0% |
| 3 — Clinical Presentation | HMB | 25.0% | 3.75% |
| 3 — Clinical Presentation | Infertility | 10.0% | 1.5% |

### Methodology

**Attributable Fraction Framework**
Each comorbidity's risk is quantified using the Levin attributable fraction formula:

    AF = p(RR - 1) / [p(RR - 1) + 1]

where p is the condition prevalence and RR is the relative risk from published epidemiological studies. When multiple conditions are selected, a joint AF is computed using the probabilistic independence formula to prevent double-counting:

    Joint AF = 1 - Product(1 - AF_i) for all i

**Diagnostic Attribution Correction (DAC)**
The DAC methodology, published in Tewhaiti-Smith, Gannott et al. (2025), adjusts raw prevalences downward for conditions that overlap diagnostically (e.g., fibroids causing HMB) to avoid counting the same patient twice across conditions. This is a key methodological innovation enabling multi-condition cost modelling without inflation.

**Cost Adjustment**
All US cost data are adjusted to 2025 dollars using CPI multipliers from the study year of each source, ensuring consistent dollar-year comparisons across the 55 comorbidities.

### Functionality

The tool provides four integrated modules:

**1. Risk Profile (Horizontal Bar Chart)**
Ranks all comorbidities by joint attributable fraction for the selected condition combination. Colour-coded by clinical category. Identifies the primary driver condition for each comorbidity. Alerts when comorbidities exceed 10% AF threshold, warranting targeted screening.

**2. Cost Breakdown (Treemap)**
Interactive treemap visualisation showing excess cost attributable to selected conditions, grouped by clinical category. Enables rapid identification of the highest-cost comorbidity clusters. Top 10 by excess cost listed with AF and driver condition.

**3. Category Analysis**
Aggregated view by clinical domain (Mental Health, Cardiovascular, Metabolic, Autoimmune, Cancer, Pain/COPC, Obstetric, etc.) with per-condition contribution breakdown. Reveals which selected condition drives the most downstream burden.

**4. Data Table**
Full results table with joint AF, excess cost, relative risks, primary driver, and number of contributing conditions. Downloadable as CSV for external analysis.

### Comorbidity Coverage

55 comorbidities across 14 clinical categories:

- **Mental Health** (8): MDD, Anxiety, Insomnia, Bipolar, Eating Disorders, PTSD, Panic, Suicidal Ideation
- **Cardiovascular** (6): CHD/MI, Stroke, Hypertension, VTE, Heart Failure, AF
- **Metabolic** (5): T2DM, Metabolic Syndrome, NAFLD, Dyslipidemia, Obesity
- **Autoimmune** (5): Hashimoto, RA, Sjogren, SLE, IBD, Celiac
- **Cancer** (6): Endometrial, Ovarian, Breast, Bladder, Thyroid, All-Site
- **Pain/COPC** (6): IBS, Fibromyalgia, CFS, Migraine, TMJ, Low Back Pain
- **Obstetric** (7): Gestational Hypertension, Preeclampsia, GDM, Preterm Birth, Cesarean, Placenta Previa, Miscarriage
- **Other** (12): Vulvodynia, Iron Deficiency Anemia, Sexual Dysfunction, Pelvic Floor Dysfunction, Opioid Use Disorder, Gallbladder Disease, Acne, Hirsutism, Alopecia, Urinary Retention, Fatigue

### Clinical Use Cases

1. **Single-condition screening prioritisation:** Select one condition (e.g., Endometriosis) to see which comorbidities have highest AF and should be screened for
2. **Multi-morbidity risk assessment:** Select 2-3 co-occurring conditions to see how joint risk escalates (e.g., Endometriosis + PCOS yields very high depression AF)
3. **Cost-driven resource allocation:** Identify which comorbidity clusters drive the highest excess cost for a given patient profile
4. **DAC impact assessment:** Toggle DAC on/off to see the effect of diagnostic attribution correction on risk estimates

### Key Findings from the Underlying Model

- **Total US national excess burden:** $529.8 billion (DAC-adjusted, 2025 dollars)
- **Highest single-comorbidity excess cost:** Depression/MDD ($94.8B across all 6 conditions)
- **Highest-risk single association:** CFS in BPS/IC patients (AF 23.1%, RR 7.5)
- **Most costly condition as driver:** PCOS (drives highest AF in metabolic, cardiovascular, and endocrine comorbidities)
- **Multi-condition amplification:** Selecting all 6 conditions yields joint AFs exceeding 25% for depression, IBS, and iron deficiency anaemia

### Technical Requirements

```
pip install streamlit plotly pandas
streamlit run CPP_CDST_App.py
```

### Key References

- Tewhaiti-Smith JMK, Gannott M, et al. (2025). The cost of endometriosis and chronic pelvic pain burden in New Zealand. *Women (MDPI)*, 5(4):47.
- Yadav A, Azziz R (2023). Attributable fraction methodology for estimating comorbidity burden. *eLife*.
- Individual comorbidity RRs sourced from 55+ peer-reviewed publications (2015-2024). Full citation list embedded in model.

### Disclaimer

For clinical decision support only. Not a substitute for clinical judgement. The attributable fraction methodology quantifies population-level excess risk, not individual patient probability. Relative risk estimates are derived from observational studies and may not reflect causal relationships. Cost estimates are US-based and require jurisdiction-specific adjustment for international application.

---
*Developed by M. Gannott (Adjunct Fellow, NICM Health Research Institute, Western Sydney University)*
*Model: Master CPP Cost Model v3 (Refined DAC)*
