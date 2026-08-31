

-- ============================================================
-- ENERGY DATA QUALITY
-- SQL DATA QUALITY CHECKS
-- ============================================================


-- ============================================================
-- 1. MISSING SITE IDs
-- ============================================================

CREATE OR REPLACE VIEW vw_dq_missing_site_id AS

SELECT *

FROM dim_site

WHERE site_id IS NULL;


-- ============================================================
-- 2. DUPLICATE SITE IDs
-- ============================================================

CREATE OR REPLACE VIEW vw_dq_duplicate_site_id AS

SELECT
    site_id,
    COUNT(*) AS occurrence_count

FROM dim_site

GROUP BY site_id

HAVING COUNT(*) > 1;


-- ============================================================
-- 3. INVALID TEMPORAL PERIODS
-- ============================================================

CREATE OR REPLACE VIEW vw_dq_invalid_period AS

SELECT *

FROM dim_site

WHERE begin_timestamp >= end_timestamp;


-- ============================================================
-- 4. INVALID DC CAPACITY
-- ============================================================

CREATE OR REPLACE VIEW vw_dq_invalid_dc_capacity AS

SELECT *

FROM dim_site

WHERE dc_capacity_kw IS NULL
   OR dc_capacity_kw <= 0;


-- ============================================================
-- 5. INVALID AC CAPACITY
-- ============================================================

CREATE OR REPLACE VIEW vw_dq_invalid_ac_capacity AS

SELECT *

FROM dim_site

WHERE ac_capacity_kw IS NULL
   OR ac_capacity_kw <= 0;


-- ============================================================
-- 6. MISSING GEOGRAPHIC DATA
-- ============================================================

CREATE OR REPLACE VIEW vw_dq_missing_coordinates AS

SELECT

    site_id,
    north,
    south,
    west,
    east

FROM dim_site

WHERE north IS NULL
   OR south IS NULL
   OR west IS NULL
   OR east IS NULL;


-- ============================================================
-- 7. AC GREATER THAN DC
-- ============================================================

CREATE OR REPLACE VIEW vw_dq_ac_greater_than_dc AS

SELECT

    site_id,

    dc_capacity_kw,

    ac_capacity_kw,

    ac_dc_ratio

FROM dim_site

WHERE ac_capacity_kw > dc_capacity_kw;


-- ============================================================
-- 8. EXTREME AC/DC RATIO
-- ============================================================

CREATE OR REPLACE VIEW vw_dq_extreme_ac_dc_ratio AS

SELECT

    site_id,

    dc_capacity_kw,

    ac_capacity_kw,

    ac_dc_ratio

FROM dim_site

WHERE ac_dc_ratio > 1.20
   OR ac_dc_ratio < 0.50;


-- ============================================================
-- 9. INVALID COVERAGE
-- ============================================================

CREATE OR REPLACE VIEW vw_dq_invalid_coverage AS

SELECT *

FROM dim_site

WHERE coverage_days IS NULL
   OR coverage_days <= 0;


-- ============================================================
-- 10. QUALITY STATUS CONSISTENCY
-- ============================================================

CREATE OR REPLACE VIEW vw_dq_status_inconsistency AS

SELECT *

FROM dim_site

WHERE
    (
        geo_quality_status = 'MISSING'
        AND data_quality_status = 'VALID'
    )

    OR

    (
        geo_quality_status = 'VALID'
        AND data_quality_status = 'REJECTED'
    );