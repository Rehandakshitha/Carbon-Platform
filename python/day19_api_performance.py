
"""
CARBON PLATFORM - DAY 19
STEP 4.2 - API PERFORMANCE TESTING

Measures:
- Average response time
- Median response time
- Approximate 95th percentile
- Minimum and maximum time
- HTTP status
- Response size

Uses FastAPI TestClient.

IMPORTANT:
- Runs locally inside Python.
- Does not measure real internet latency.
- Does not perform concurrent load testing.
- Does not create database records.
- Uses temporary authentication tokens.
"""

import os
import secrets
import statistics
import time
from pathlib import Path

from dotenv import load_dotenv
from fastapi.testclient import TestClient

load_dotenv(
    Path(__file__).resolve().parents[1] / ".env",
    override=False
)


# ==========================================
# 1. CONFIGURATION
# ==========================================

REPEAT_COUNT = 10

API_TESTS = [
    {
        "name": "Tree Registry",
        "method": "GET",
        "url": "/api/trees?limit=50",
    },
    {
        "name": "Tree Map",
        "method": "GET",
        "url": "/api/tree-map?limit=50",
    },
    {
        "name": "District Summary",
        "method": "GET",
        "url": "/api/district-summary",
    },
    {
        "name": "GHG Observations",
        "method": "GET",
        "url": "/api/ghg-observations?limit=50",
    },
    {
        "name": "Scenario Options",
        "method": "GET",
        "url": "/api/scenario-planner/options",
    },
    {
        "name": "Scenario Calculation",
        "method": "POST",
        "url": "/api/scenario-planner/run",
        "payload": {
            "district": "Anuradhapura",
            "species": "Jackfruit",
            "number_of_trees": 100,
        },
    },
]


# ==========================================
# 2. PERCENTILE CALCULATION
# ==========================================

def percentile(values, percentage):
    """
    Linearly interpolated sample percentile.

    Small samples produce approximate
    percentile estimates only.
    """

    ordered = sorted(values)

    if not ordered:
        raise ValueError("No timing values")

    if len(ordered) == 1:
        return ordered[0]

    position = (
        percentage / 100.0
    ) * (len(ordered) - 1)

    lower = int(position)

    upper = min(
        lower + 1,
        len(ordered) - 1,
    )

    fraction = position - lower

    return (
        ordered[lower]
        + fraction * (
            ordered[upper] - ordered[lower]
        )
    )


# ==========================================
# 3. EXECUTE ONE REQUEST
# ==========================================

def execute_request(client, test, headers):

    method = test["method"]
    url = test["url"]

    start = time.perf_counter()

    if method == "GET":

        response = client.get(
            url,
            headers=headers,
        )

    elif method == "POST":

        response = client.post(
            url,
            json=test["payload"],
            headers=headers,
        )

    else:
        raise ValueError(
            "Unsupported HTTP method"
        )

    elapsed_ms = (
        time.perf_counter() - start
    ) * 1000

    if response.status_code != 200:

        raise RuntimeError(
            f"{test['name']} returned HTTP "
            f"{response.status_code}: "
            f"{response.text[:300]}"
        )

    data = response.json()

    # --------------------------------------
    # Data integrity checks
    # --------------------------------------

    if test["name"] == "GHG Observations":

        count = data["summary"][
            "total_matching_measurements"
        ]

        if count != 6:
            raise RuntimeError(
                "Unexpected GHG record count"
            )

    if test["name"] == "Scenario Calculation":

        metric = data["metric"]

        if (
            metric["is_verified"]
            or metric["is_net_removal"]
            or metric["is_carbon_credit"]
        ):
            raise RuntimeError(
                "Scenario scientific status changed"
            )

        if data["database_modified"] is not False:
            raise RuntimeError(
                "Scenario reports database modification"
            )

    return elapsed_ms, len(response.content)


# ==========================================
# 4. MAIN PERFORMANCE TEST
# ==========================================

def main():

    print("=" * 68)
    print("DAY 19 - API PERFORMANCE TEST")
    print("=" * 68)

    if not os.environ.get(
        "CARBON_DATABASE_URL"
    ):
        raise RuntimeError(
            "CARBON_DATABASE_URL is not configured"
        )

    # Configure temporary development tokens
    # before importing the application.

    for role in (
        "FARMER",
        "OFFICER",
        "ADMIN",
        "AUDITOR",
    ):

        os.environ[
            f"CARBON_{role}_TOKEN"
        ] = secrets.token_urlsafe(40)

    from app.main import app

    headers = {
        "Authorization": (
            "Bearer "
            + os.environ["CARBON_OFFICER_TOKEN"]
        )
    }

    print(
        "Measured requests per API:",
        REPEAT_COUNT
    )

    print(
        "Warm-up requests per API: 1"
    )

    print(
        "Measurement method: "
        "in-process FastAPI TestClient"
    )

    results = []

    with TestClient(app) as client:

        for test in API_TESTS:

            name = test["name"]

            print("\nTesting:", name)

            # Warm up once.
            # Warm-up timing is not counted.

            execute_request(
                client,
                test,
                headers,
            )

            durations = []
            response_sizes = []

            for iteration in range(
                REPEAT_COUNT
            ):

                elapsed, response_size = (
                    execute_request(
                        client,
                        test,
                        headers,
                    )
                )

                durations.append(elapsed)

                response_sizes.append(
                    response_size
                )

            result = {
                "name": name,
                "requests": len(durations),
                "average_ms": statistics.mean(
                    durations
                ),
                "median_ms": statistics.median(
                    durations
                ),
                "p95_ms": percentile(
                    durations, 95
                ),
                "min_ms": min(durations),
                "max_ms": max(durations),
                "average_bytes": statistics.mean(
                    response_sizes
                ),
            }

            results.append(result)

            print("PASS: All requests returned HTTP 200")

            print(
                "Average:",
                round(result["average_ms"], 2),
                "ms"
            )

            print(
                "Median:",
                round(result["median_ms"], 2),
                "ms"
            )

            print(
                "Approximate P95:",
                round(result["p95_ms"], 2),
                "ms"
            )

    # ======================================
    # 5. FINAL SUMMARY
    # ======================================

    print("\n" + "=" * 68)
    print("DAY 19 - PERFORMANCE SUMMARY")
    print("=" * 68)

    print(
        f"{'API':<23}"
        f"{'AVG ms':>10}"
        f"{'P95 ms':>10}"
        f"{'MAX ms':>10}"
    )

    print("-" * 53)

    for item in results:

        print(
            f"{item['name']:<23}"
            f"{item['average_ms']:>10.2f}"
            f"{item['p95_ms']:>10.2f}"
            f"{item['max_ms']:>10.2f}"
        )

    total_requests = (
        len(API_TESTS) * REPEAT_COUNT
    )

    total_warmups = len(API_TESTS)

    print("\nMeasured requests:", total_requests)
    print("Warm-up requests:", total_warmups)
    print("Failed requests: 0")

    slowest = max(
        results,
        key=lambda item: item["average_ms"]
    )

    print(
        "\nSlowest average:",
        slowest["name"],
        "-",
        round(slowest["average_ms"], 2),
        "ms"
    )

    print(
        "\nNOTE: These are local prototype "
        "measurements, not production benchmarks."
    )

    print(
        "NOTE: P95 values are approximate "
        "because the sample size is small."
    )

    print("\nSUCCESS: Day 19 API performance test passed")


if __name__ == "__main__":
    main()
