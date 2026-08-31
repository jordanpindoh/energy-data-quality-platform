
-- ============================================================
-- ENERGY DATA QUALITY
-- DATABASE SCHEMA
-- ============================================================

-- ============================================================
-- DIMENSION : SITES
-- ============================================================

CREATE TABLE IF NOT EXISTS dim_site (

    site_id VARCHAR PRIMARY KEY,

    begin_timestamp TIMESTAMP WITH TIME ZONE NOT NULL,

    end_timestamp TIMESTAMP WITH TIME ZONE NOT NULL,

    coverage_hours DOUBLE,

    coverage_days DOUBLE,

    dc_capacity_kw DOUBLE NOT NULL,

    ac_capacity_kw DOUBLE NOT NULL,

    ac_dc_ratio DOUBLE,

    tilt DOUBLE,

    azimuth DOUBLE,

    annual_yield DOUBLE,

    north DOUBLE,

    south DOUBLE,

    west DOUBLE,

    east DOUBLE,

    geo_quality_status VARCHAR NOT NULL,

    data_quality_status VARCHAR NOT NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


-- ============================================================
-- DIMENSION : QUALITY RULES
-- ============================================================

CREATE TABLE IF NOT EXISTS dim_quality_rule (

    rule_id VARCHAR PRIMARY KEY,

    name VARCHAR NOT NULL,

    dimension VARCHAR NOT NULL,

    severity VARCHAR NOT NULL,

    action VARCHAR NOT NULL,

    description VARCHAR NOT NULL
);


-- ============================================================
-- FACT : QUALITY RESULTS
-- ============================================================

CREATE TABLE IF NOT EXISTS fact_quality_result (

    quality_result_id BIGINT PRIMARY KEY,

    run_id VARCHAR NOT NULL,

    rule_id VARCHAR NOT NULL,

    dataset VARCHAR NOT NULL,

    passed INTEGER NOT NULL,

    failed INTEGER NOT NULL,

    total INTEGER NOT NULL,

    failure_rate_pct DOUBLE NOT NULL,

    status VARCHAR NOT NULL,

    executed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (rule_id)
        REFERENCES dim_quality_rule(rule_id)
);


-- ============================================================
-- INDEXES
-- ============================================================

CREATE INDEX IF NOT EXISTS idx_site_quality_status
ON dim_site(data_quality_status);

CREATE INDEX IF NOT EXISTS idx_site_geo_status
ON dim_site(geo_quality_status);

CREATE INDEX IF NOT EXISTS idx_quality_run
ON fact_quality_result(run_id);

CREATE INDEX IF NOT EXISTS idx_quality_rule
ON fact_quality_result(rule_id);
