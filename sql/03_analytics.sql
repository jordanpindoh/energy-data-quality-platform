

-- ============================================================
-- ENERGY DATA QUALITY
-- BUSINESS ANALYTICS
-- ============================================================


-- ============================================================
-- 1. PORTFOLIO OVERVIEW
-- ============================================================

CREATE OR REPLACE VIEW vw_portfolio_overview AS

SELECT

    COUNT(*) AS total_sites,

    ROUND(
        SUM(dc_capacity_kw),
        2
    ) AS total_dc_capacity_kw,

    ROUND(
        SUM(ac_capacity_kw),
        2
    ) AS total_ac_capacity_kw,

    ROUND(
        AVG(dc_capacity_kw),
        2
    ) AS avg_dc_capacity_kw,

    ROUND(
        AVG(ac_capacity_kw),
        2
    ) AS avg_ac_capacity_kw,

    ROUND(
        AVG(ac_dc_ratio),
        4
    ) AS avg_ac_dc_ratio,

    ROUND(
        AVG(annual_yield),
        2
    ) AS avg_annual_yield

FROM dim_site;


-- ============================================================
-- 2. TEMPORAL COVERAGE
-- ============================================================

CREATE OR REPLACE VIEW vw_temporal_coverage AS

SELECT

    COUNT(*) AS total_sites,

    ROUND(
        AVG(coverage_days),
        2
    ) AS avg_coverage_days,

    ROUND(
        MIN(coverage_days),
        2
    ) AS min_coverage_days,

    ROUND(
        MAX(coverage_days),
        2
    ) AS max_coverage_days,

    ROUND(
        AVG(coverage_hours),
        2
    ) AS avg_coverage_hours

FROM dim_site;


-- ============================================================
-- 3. QUALITY DISTRIBUTION
-- ============================================================

CREATE OR REPLACE VIEW vw_site_quality_distribution AS

SELECT

    data_quality_status,

    COUNT(*) AS site_count,

    ROUND(
        100.0 * COUNT(*) /
        SUM(COUNT(*)) OVER (),
        2
    ) AS percentage

FROM dim_site

GROUP BY data_quality_status

ORDER BY site_count DESC;


-- ============================================================
-- 4. GEOGRAPHIC QUALITY
-- ============================================================

CREATE OR REPLACE VIEW vw_geographic_quality AS

SELECT

    geo_quality_status,

    COUNT(*) AS site_count,

    ROUND(
        100.0 * COUNT(*) /
        SUM(COUNT(*)) OVER (),
        2
    ) AS percentage

FROM dim_site

GROUP BY geo_quality_status

ORDER BY site_count DESC;


-- ============================================================
-- 5. CAPACITY SEGMENTATION
-- ============================================================

CREATE OR REPLACE VIEW vw_capacity_segments AS

SELECT

    CASE

        WHEN dc_capacity_kw < 1000
            THEN '< 1 MW'

        WHEN dc_capacity_kw < 2000
            THEN '1 - 2 MW'

        WHEN dc_capacity_kw < 3000
            THEN '2 - 3 MW'

        WHEN dc_capacity_kw < 5000
            THEN '3 - 5 MW'

        ELSE '>= 5 MW'

    END AS capacity_segment,

    COUNT(*) AS site_count,

    ROUND(
        SUM(dc_capacity_kw),
        2
    ) AS total_dc_capacity_kw,

    ROUND(
        AVG(annual_yield),
        2
    ) AS avg_annual_yield

FROM dim_site

GROUP BY capacity_segment

ORDER BY
    MIN(dc_capacity_kw);


-- ============================================================
-- 6. YIELD STATISTICS
-- ============================================================

CREATE OR REPLACE VIEW vw_yield_statistics AS

SELECT

    COUNT(*) AS total_sites,

    ROUND(
        AVG(annual_yield),
        2
    ) AS avg_annual_yield,

    ROUND(
        MIN(annual_yield),
        2
    ) AS min_annual_yield,

    ROUND(
        MAX(annual_yield),
        2
    ) AS max_annual_yield,

    ROUND(
        MEDIAN(annual_yield),
        2
    ) AS median_annual_yield,

    ROUND(
        STDDEV(annual_yield),
        2
    ) AS stddev_annual_yield

FROM dim_site;


-- ============================================================
-- 7. QUALITY KPI
-- ============================================================

CREATE OR REPLACE VIEW vw_quality_kpi AS

SELECT

    COUNT(*) AS total_sites,

    COUNT(*) FILTER (
        WHERE data_quality_status = 'VALID'
    ) AS valid_sites,

    COUNT(*) FILTER (
        WHERE data_quality_status = 'WARNING'
    ) AS warning_sites,

    COUNT(*) FILTER (
        WHERE data_quality_status = 'REJECTED'
    ) AS rejected_sites,

    ROUND(
        100.0
        * COUNT(*) FILTER (
            WHERE data_quality_status = 'VALID'
        )
        / COUNT(*),
        2
    ) AS valid_site_rate_pct,

    ROUND(
        100.0
        * COUNT(*) FILTER (
            WHERE data_quality_status != 'VALID'
        )
        / COUNT(*),
        2
    ) AS anomaly_rate_pct

FROM dim_site;