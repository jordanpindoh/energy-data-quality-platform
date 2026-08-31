

-- ============================================================
-- ENERGY DATA QUALITY
-- QUALITY ANALYTICAL VIEWS
-- ============================================================


-- ============================================================
-- VIEW 1 : QUALITY SUMMARY
-- ============================================================

CREATE OR REPLACE VIEW vw_quality_summary AS

SELECT

    run_id,

    COUNT(*) AS rules_executed,

    SUM(passed) AS total_passed,

    SUM(failed) AS total_failures,

    COUNT(*) FILTER (
        WHERE status = 'PASS'
    ) AS pass_rules,

    COUNT(*) FILTER (
        WHERE status = 'WARNING'
    ) AS warning_rules,

    COUNT(*) FILTER (
        WHERE status = 'FAIL'
    ) AS fail_rules,

    ROUND(
        100.0
        * COUNT(*) FILTER (
            WHERE status = 'PASS'
        )
        / COUNT(*),
        2
    ) AS rule_pass_rate_pct

FROM fact_quality_result

GROUP BY run_id;


-- ============================================================
-- VIEW 2 : SITE QUALITY
-- ============================================================

CREATE OR REPLACE VIEW vw_site_quality AS

SELECT

    site_id,

    dc_capacity_kw,

    ac_capacity_kw,

    ac_dc_ratio,

    annual_yield,

    coverage_hours,

    coverage_days,

    geo_quality_status,

    data_quality_status,

    begin_timestamp,

    end_timestamp

FROM dim_site;


-- ============================================================
-- VIEW 3 : QUALITY ISSUES
-- ============================================================

CREATE OR REPLACE VIEW vw_quality_issues AS

SELECT

    q.run_id,

    q.rule_id,

    r.name AS rule_name,

    r.dimension,

    r.severity,

    r.action,

    q.dataset,

    q.passed,

    q.failed,

    q.total,

    q.failure_rate_pct,

    q.status,

    q.executed_at

FROM fact_quality_result q

INNER JOIN dim_quality_rule r

    ON q.rule_id = r.rule_id

WHERE q.status IN (
    'WARNING',
    'FAIL'
);