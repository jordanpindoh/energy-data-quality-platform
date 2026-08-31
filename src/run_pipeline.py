
"""
ENERGY DATA QUALITY PIPELINE
----------------------------

Orchestrateur principal du pipeline.

Architecture :

RAW
 ↓
Profiling
 ↓
Data Quality
 ↓
Transformation
 ↓
Validation
 ↓
DuckDB
 ↓
Quality History
 ↓
SQL Views
 ↓
Analytics
 ↓
SQL Data Quality
"""

from pathlib import Path
import subprocess
import sys
from datetime import datetime, timezone


# ============================================================
# CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

PYTHON = sys.executable


# ============================================================
# PIPELINE STEPS
# ============================================================

STEPS = [

    (
    "Profiling",
    "src/profiling/profile_metadata.py",
    ),
    

    (
        "Data Quality",
        "src/quality/metadata_quality.py",
    ),

    (
        "Transformation",
        "src/transformation/transform_metadata.py",
    ),

    (
        "Post-transformation validation",
        "src/quality/validate_metadata.py",
    ),

    (
        "Database schema",
        "src/database/create_schema.py",
    ),

    (
        "Site loading",
        "src/database/load_metadata.py",
    ),

    (
        "Quality rules loading",
        "src/database/load_quality_rules.py",
    ),

    (
        "Quality results loading",
        "src/database/load_quality_results.py",
    ),

    (
        "Quality views",
        "src/database/create_views.py",
    ),

    (
        "Business analytics",
        "src/database/create_analytics.py",
    ),

    (
        "SQL Data Quality checks",
        "src/database/create_dq_checks.py",
    ),

    (
       "Automated tests",
       "tests/run_tests.py",
    ),
]


# ============================================================
# EXECUTION ENGINE
# ============================================================

def run_step(
    step_number: int,
    total_steps: int,
    name: str,
    script: str,
) -> dict:
    """
    Exécute une étape du pipeline.

    Retourne un dictionnaire contenant :
    - step
    - name
    - script
    - status
    - return_code
    - duration
    """

    start = datetime.now(
        timezone.utc
    )

    print()
    print("=" * 80)
    print(
        f"[{step_number:02d}/{total_steps:02d}] {name}"
    )
    print("=" * 80)

    print(
        f"Script : {script}"
    )

    result = subprocess.run(
        [
            PYTHON,
            script,
        ],
        cwd=PROJECT_ROOT,
        env={
            **__import__("os").environ,
            "PYTHONPATH": str(
                PROJECT_ROOT / "src"
            ),
        },
    )

    end = datetime.now(
        timezone.utc
    )

    duration = (
        end - start
    ).total_seconds()

    status = (
        "PASS"
        if result.returncode == 0
        else "FAIL"
    )

    print()
    print(
        f"Step status : {status}"
    )

    print(
        f"Duration    : {duration:.2f}s"
    )

    return {
        "step": step_number,
        "name": name,
        "script": script,
        "status": status,
        "return_code": result.returncode,
        "duration_seconds": duration,
    }


# ============================================================
# PIPELINE
# ============================================================

def run_pipeline() -> list[dict]:
    """Exécute toutes les étapes du pipeline."""

    total_steps = len(STEPS)

    results = []

    pipeline_start = datetime.now(
        timezone.utc
    )

    print()
    print("=" * 80)
    print("ENERGY DATA QUALITY PIPELINE")
    print("=" * 80)

    print(
        f"Project root : {PROJECT_ROOT}"
    )

    print(
        f"Python       : {PYTHON}"
    )

    print(
        f"Steps        : {total_steps}"
    )

    print("=" * 80)

    for index, (name, script) in enumerate(
        STEPS,
        start=1,
    ):

        result = run_step(
            index,
            total_steps,
            name,
            script,
        )

        results.append(
            result
        )

        # ----------------------------------------------------
        # FAIL FAST
        # ----------------------------------------------------

        if result["status"] == "FAIL":

            print()
            print("=" * 80)
            print("PIPELINE FAILED")
            print("=" * 80)

            print(
                f"Failed step : "
                f"{result['step']:02d} - "
                f"{result['name']}"
            )

            print(
                f"Return code : "
                f"{result['return_code']}"
            )

            return results

    pipeline_end = datetime.now(
        timezone.utc
    )

    duration = (
        pipeline_end - pipeline_start
    ).total_seconds()

    # ========================================================
    # FINAL SUMMARY
    # ========================================================

    print()
    print("=" * 80)
    print("PIPELINE EXECUTION SUMMARY")
    print("=" * 80)

    for result in results:

        print(
            f"[{result['step']:02d}] "
            f"{result['name']:<35} "
            f"{result['status']:<6} "
            f"{result['duration_seconds']:.2f}s"
        )

    print()
    print(
        f"Total duration : {duration:.2f}s"
    )

    print()
    print("=" * 80)
    print("PIPELINE EXECUTION : SUCCESS")
    print("=" * 80)

    return results


# ============================================================
# MAIN
# ============================================================

def main():

    results = run_pipeline()

    failed = [
        result
        for result in results
        if result["status"] == "FAIL"
    ]

    if failed:
        sys.exit(1)

    sys.exit(0)


if __name__ == "__main__":
    main()