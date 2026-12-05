
from pathlib import Path
import os

from dotenv import load_dotenv
import xml.etree.ElementTree as ET

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


# ==========================================
# DAY 8 - SOILGRIDS WCS CONNECTION TEST
# ==========================================

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env", override=False)

OUTPUT_DIR = ROOT / "data" / "raw" / "soilgrids"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

WCS_URL = os.environ.get(
    "CARBON_SOILGRIDS_WCS_URL",
    "https://maps.isric.org/mapserv"
)

# Start by testing SoilGrids soil pH.
PROPERTY = "phh2o"

PARAMS = {
    "map": f"/map/{PROPERTY}.map",
    "SERVICE": "WCS",
    "VERSION": "2.0.1",
    "REQUEST": "GetCapabilities",
}


def check_soilgrids_connection():

    print("=== DAY 8: SOILGRIDS WCS TEST ===")
    print("Provider: ISRIC SoilGrids")
    print("Property: Soil pH")
    print("Service: WCS 2.0.1")

    session = requests.Session()

    retry_strategy = Retry(
        total=2,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
    )

    session.mount(
        "https://",
        HTTPAdapter(max_retries=retry_strategy)
    )

    try:
        print("\nConnecting to SoilGrids WCS...")

        response = session.get(
            WCS_URL,
            params=PARAMS,
            timeout=30,
        )

        response.raise_for_status()

        # Check that the response is XML.
        root = ET.fromstring(response.content)

        root_name = root.tag.split("}")[-1]

        if root_name != "Capabilities":
            raise ValueError(
                f"Unexpected response: {root_name}"
            )

        # Find the available soil raster layers.
        coverage_ids = []

        for element in root.iter():

            tag_name = element.tag.split("}")[-1]

            if (
                tag_name == "CoverageId"
                and element.text
            ):
                coverage_ids.append(
                    element.text.strip()
                )

        if not coverage_ids:
            raise ValueError(
                "No SoilGrids coverage identifiers found"
            )

        print("\nSUCCESS: SoilGrids WCS connected")
        print("Available coverages:", len(coverage_ids))

        # Show the topsoil layers only.
        print("\n=== TOPSOIL COVERAGES (0-5 cm) ===")

        topsoil = [
            name for name in coverage_ids
            if "0-5cm" in name
        ]

        for name in topsoil:
            print(name)

        if not topsoil:
            raise ValueError(
                "No 0-5 cm soil layers found"
            )

        # Save service metadata for reference.
        output_file = (
            OUTPUT_DIR /
            "soilgrids_phh2o_wcs_capabilities.xml"
        )

        output_file.write_bytes(
            response.content
        )

        print("\nMetadata saved:", output_file)
        print("SoilGrids connection test complete")

    except requests.RequestException as error:
        print("\nSOILGRIDS CONNECTION FAILED")
        print("Reason:", error)
        print(
            "The service may be temporarily unavailable."
        )
        print(
            "No soil values were generated or guessed."
        )

    except (ET.ParseError, ValueError) as error:
        print("\nSOILGRIDS RESPONSE ERROR")
        print("Reason:", error)
        print(
            "The response was not usable soil metadata."
        )

    finally:
        session.close()


if __name__ == "__main__":
    check_soilgrids_connection()
