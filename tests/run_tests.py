
"""
AUTOMATED TEST RUNNER
---------------------

Exécute la suite complète de tests pytest.
"""

import subprocess
import sys


def main():

    print("=" * 80)
    print("AUTOMATED TEST SUITE")
    print("=" * 80)

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "-v",
        ]
    )

    if result.returncode == 0:

        print()
        print("=" * 80)
        print("AUTOMATED TESTS : PASS")
        print("=" * 80)

    else:

        print()
        print("=" * 80)
        print("AUTOMATED TESTS : FAIL")
        print("=" * 80)

    return result.returncode


if __name__ == "__main__":
    sys.exit(main())