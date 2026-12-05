
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

# 1. Project folders
ROOT = Path(__file__).resolve().parent.parent
GIS = ROOT / "data" / "raw" / "gis"
OUTPUT = ROOT / "data" / "districts"

# 2. Load geographical datasets
districts = gpd.read_file(
    GIS / "district_boundaries.geojson"
)

zones = gpd.read_file(
    GIS / "agroecological_zones.geojson"
)

# Use projected coordinates for area calculations
districts = districts.to_crs(epsg=32644)
zones = zones.to_crs(epsg=32644)

# Repair invalid geometries
districts["geometry"] = districts.geometry.make_valid()
zones["geometry"] = zones.geometry.make_valid()

# 3. Combine agroecological polygons
zone_union = zones.geometry.union_all()

# 4. Districts needing priority review
priority_districts = [
    "Jaffna",
    "Kilinochchi",
    "Batticaloa"
]

# 5. Create three maps
fig, axes = plt.subplots(
    1, 3, figsize=(15, 6)
)

for ax, name in zip(axes, priority_districts):

    selected = districts[
        districts["district_name"] == name
    ]

    if selected.empty:
        raise ValueError(
            f"District not found: {name}"
        )

    district_geom = selected.geometry.iloc[0]

    # Covered area
    covered = district_geom.intersection(
        zone_union
    )

    # Uncovered area
    uncovered = district_geom.difference(
        zone_union
    )

    # Display covered regions
    if not covered.is_empty:
        gpd.GeoSeries(
            [covered],
            crs=districts.crs
        ).plot(
            ax=ax,
            color="#72B77B"
        )

    # Display uncovered regions
    if not uncovered.is_empty:
        gpd.GeoSeries(
            [uncovered],
            crs=districts.crs
        ).plot(
            ax=ax,
            color="#E85C5C"
        )

    # District boundary
    selected.boundary.plot(
        ax=ax,
        color="black",
        linewidth=1
    )

    # Calculate coverage
    total_area = district_geom.area

    covered_pct = (
        100 * covered.area / total_area
    )

    uncovered_km2 = (
        uncovered.area / 1_000_000
    )

    ax.set_title(
        f"{name}\n"
        f"Coverage: {covered_pct:.2f}%\n"
        f"Gap: {uncovered_km2:.2f} km²"
    )

    ax.set_axis_off()
    ax.set_aspect("equal")

# 6. Add legend
legend_items = [
    Patch(
        facecolor="#72B77B",
        label="Covered"
    ),
    Patch(
        facecolor="#E85C5C",
        label="Uncovered"
    ),
    Line2D(
        [0], [0],
        color="black",
        label="District boundary"
    )
]

fig.legend(
    handles=legend_items,
    loc="lower center",
    ncol=3
)

fig.suptitle(
    "Sri Lanka - Priority District GIS Coverage Review",
    fontsize=15
)

plt.tight_layout(rect=[0, 0.08, 1, 0.94])

# 7. Save the map
OUTPUT.mkdir(parents=True, exist_ok=True)

map_file = (
    OUTPUT / "district_priority_gap_map_v0.png"
)

plt.savefig(
    map_file,
    dpi=200,
    bbox_inches="tight"
)

plt.close(fig)

print("\n=== GIS MAP VALIDATION ===")
print("Districts visualized: 3")
print("Map saved:", map_file)
print("Original district master CSV unchanged.")
