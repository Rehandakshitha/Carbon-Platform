
"""
DAY 19 - DISTRICT GEOMETRY RESTORATION

Default mode: READ-ONLY PREFLIGHT
Optional mode: --apply

All database changes are transactional.
Existing district geometries are never overwritten.
"""

import argparse
import json
import os
from pathlib import Path

from dotenv import load_dotenv
import psycopg
from shapely.geometry import shape


PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env", override=False)

SOURCE_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "gis"
    / "district_boundaries.geojson"
)

NAME_MAP = {
    "Moneragala": "Monaragala"
}


def load_boundaries():
    with SOURCE_FILE.open(
        "r", encoding="utf-8-sig"
    ) as file:
        document = json.load(file)

    assert document.get("type") == "FeatureCollection"

    features = document.get("features", [])
    assert len(features) == 25, "Expected 25 features"

    declared_crs = document.get("crs")

    if declared_crs is not None:
        raise ValueError(
            "Source declares CRS metadata. "
            "Review it before importing."
        )

    boundaries = {}

    for feature in features:
        props = feature.get("properties") or {}
        source_name = props.get("district_name")

        if not isinstance(source_name, str):
            raise ValueError("Missing district name")

        source_name = source_name.strip()
        db_name = NAME_MAP.get(source_name, source_name)

        if db_name in boundaries:
            raise ValueError(
                f"Duplicate normalized district: {db_name}"
            )

        source_geometry = feature.get("geometry")

        if not source_geometry:
            raise ValueError(
                f"Missing geometry: {source_name}"
            )

        geom = shape(source_geometry)

        if geom.geom_type not in (
            "Polygon", "MultiPolygon"
        ):
            raise ValueError(
                f"Unsupported geometry: {source_name}"
            )

        if geom.is_empty or not geom.is_valid:
            raise ValueError(
                f"Invalid geometry: {source_name}"
            )

        if geom.has_z:
            raise ValueError(
                f"Unexpected 3D geometry: {source_name}"
            )

        min_x, min_y, max_x, max_y = geom.bounds

        # Geographical sanity check only.
        # This does not independently certify the CRS.
        if not (
            79 <= min_x < max_x <= 83
            and 5 <= min_y < max_y <= 11
        ):
            raise ValueError(
                f"Unexpected coordinate bounds: "
                f"{source_name}: {geom.bounds}"
            )

        boundaries[db_name] = source_geometry

    return boundaries


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--apply",
        action="store_true",
        help="Commit the verified geometries",
    )

    args = parser.parse_args()

    print("=" * 55)
    print("DAY 19 - DISTRICT GEOMETRY RESTORATION")
    print("=" * 55)

    print(
        "Mode:",
        "APPLY" if args.apply else "READ-ONLY PREFLIGHT"
    )

    if not SOURCE_FILE.is_file():
        raise FileNotFoundError(SOURCE_FILE)

    boundaries = load_boundaries()

    print("Source features:", len(boundaries))
    print("Name aliases:", NAME_MAP)
    print("Source CRS assumption: WGS84 (EPSG:4326)")
    print("Source provenance status: provisional")

    database_url = os.environ.get(
        "CARBON_DATABASE_URL"
    )

    if not database_url:
        raise RuntimeError(
            "CARBON_DATABASE_URL is not configured."
        )

    with psycopg.connect(
        database_url,
        autocommit=True,
    ) as conn:

        with conn.cursor() as cursor:

            cursor.execute("""
                SELECT
                    district_name,
                    geom IS NOT NULL
                FROM carbon.districts
                ORDER BY district_name
            """)

            records = cursor.fetchall()

            cursor.execute("""
                SELECT format_type(
                    a.atttypid, a.atttypmod
                )
                FROM pg_attribute a
                JOIN pg_class c
                    ON c.oid = a.attrelid
                JOIN pg_namespace n
                    ON n.oid = c.relnamespace
                WHERE n.nspname = 'carbon'
                  AND c.relname = 'districts'
                  AND a.attname = 'geom'
                  AND a.attnum > 0
                  AND NOT a.attisdropped
            """)

            column_row = cursor.fetchone()

        if not column_row:
            raise RuntimeError(
                "District geometry column not found"
            )

        column_type = column_row[0]

        print("Database geometry type:", column_type)

        if column_type.lower() != (
            "geometry(multipolygon,4326)"
        ):
            raise RuntimeError(
                "Unexpected geometry column type"
            )

        db_names = [name for name, _ in records]

        if len(records) != 25:
            raise RuntimeError(
                "Expected exactly 25 district records"
            )

        if len(set(db_names)) != 25:
            raise RuntimeError(
                "Duplicate district names in database"
            )

        source_names = set(boundaries)
        database_names = set(db_names)

        missing_in_db = sorted(
            source_names - database_names
        )

        missing_in_source = sorted(
            database_names - source_names
        )

        existing_geometry = [
            name
            for name, has_geom in records
            if has_geom
        ]

        print("Database districts:", len(records))
        print("Matching districts:",
              len(source_names & database_names))
        print("Missing in database:", missing_in_db)
        print("Missing in source:", missing_in_source)
        print("Already populated:", existing_geometry)

        if missing_in_db or missing_in_source:
            raise RuntimeError(
                "District names do not match"
            )

        if existing_geometry:
            raise RuntimeError(
                "Import stopped: existing geometry "
                "would need separate review"
            )

        print("\nPASS: All 25 district names match")
        print("PASS: No existing geometry overwritten")
        print("PASS: Source geometries validated")
        print("PASS: Database column compatible")

        if not args.apply:
            print("\nDATABASE MODIFIED: NO")
            print("SUCCESS: Preflight checks passed")
            return

        print("\nImporting district geometries...")

        # One transaction for all 25 updates.
        # Any failure automatically rolls back.
        with conn.transaction():

            with conn.cursor() as cursor:

                for district_name, geometry in (
                    boundaries.items()
                ):

                    cursor.execute("""
                        UPDATE carbon.districts
                        SET geom = ST_Multi(
                            ST_SetSRID(
                                ST_GeomFromGeoJSON(%s),
                                4326
                            )
                        )
                        WHERE district_name = %s
                          AND geom IS NULL
                    """, (
                        json.dumps(geometry),
                        district_name,
                    ))

                    if cursor.rowcount != 1:
                        raise RuntimeError(
                            "Update failed for "
                            + district_name
                        )

                cursor.execute("""
                    SELECT
                        COUNT(*),
                        COUNT(*) FILTER (
                            WHERE geom IS NOT NULL
                        ),
                        COUNT(*) FILTER (
                            WHERE geom IS NOT NULL
                            AND NOT ST_IsValid(geom)
                        ),
                        COUNT(*) FILTER (
                            WHERE geom IS NOT NULL
                            AND (
                                ST_SRID(geom) <> 4326
                                OR GeometryType(geom)
                                   <> 'MULTIPOLYGON'
                            )
                        )
                    FROM carbon.districts
                """)

                total, populated, invalid, wrong_type = (
                    cursor.fetchone()
                )

                if (
                    total != 25
                    or populated != 25
                    or invalid != 0
                    or wrong_type != 0
                ):
                    raise RuntimeError(
                        "Post-import validation failed"
                    )

        print("District geometries restored:", 25)
        print("Invalid geometries:", 0)
        print("Wrong geometry type/SRID:", 0)
        print("DATABASE MODIFIED: YES")
        print("SUCCESS: Transaction committed")
        print(
            "NOTE: Boundaries remain provisional "
            "pending source and coverage review."
        )


if __name__ == "__main__":
    main()
