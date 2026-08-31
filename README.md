
# Energy Data Quality Platform

### Data Quality Governance & Portfolio Intelligence for Energy Assets

An end-to-end Data Engineering and Data Quality platform designed to assess, validate, monitor and analyze metadata from an energy asset portfolio.

---

## Overview

**Energy Data Quality Platform** is a complete data-quality and analytics solution built around a controlled pipeline from raw data to business insights.

The platform combines:

- Data profiling
- Automated Data Quality controls
- Data transformation and standardization
- Post-transformation validation
- DuckDB analytical storage
- SQL-based quality checks and analytics
- Automated testing with Pytest
- Interactive Streamlit and Plotly dashboards

The objective is to ensure that energy metadata is **reliable, traceable and suitable for downstream analysis and decision-making**.

---

## Business Objective

Energy portfolio management relies on reliable information about assets, installed capacities, production indicators, geographical characteristics and monitoring periods.

Poor-quality metadata can directly affect:

- portfolio reporting;
- capacity aggregation;
- asset comparison;
- performance analysis;
- operational monitoring;
- downstream analytical processes.

The objective of this project is therefore to implement a reproducible process that:

1. Profiles the source data;
2. Detects structural and semantic quality issues;
3. Classifies issues by severity;
4. Applies controlled transformation rules;
5. Preserves data lineage;
6. Validates the transformed dataset;
7. Stores validated information in an analytical database;
8. Produces quality and business indicators;
9. Exposes the results through an interactive application.

---

## Solution Architecture

```text
                         RAW DATA
                            │
                            ▼
                     ┌──────────────┐
                     │   PROFILING  │
                     └──────┬───────┘
                            │
                            ▼
                  ┌─────────────────────┐
                  │ DATA QUALITY ENGINE │
                  │     14 RULES        │
                  └──────────┬──────────┘
                             │
                             ▼
                   ┌──────────────────┐
                   │  TRANSFORMATION  │
                   │  STANDARDIZATION │
                   └────────┬─────────┘
                            │
                  ┌─────────┴─────────┐
                  ▼                   ▼
           PROCESSED DATA       REJECTED DATA
                  │
                  ▼
           ┌──────────────┐
           │  VALIDATION  │
           └──────┬───────┘
                  │
                  ▼
           ┌──────────────┐
           │    DUCKDB    │
           └──────┬───────┘
                  │
          ┌───────┴────────┐
          ▼                ▼
    QUALITY CHECKS      ANALYTICS
          │                │
          └───────┬────────┘
                  ▼
       ┌──────────────────────┐
       │ STREAMLIT APPLICATION │
       │  Monitoring & BI      │
       └──────────────────────┘