
"""Region configuration. Only allow-listed regions can reach an API call."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Region:
    key: str
    name: str
    lat: float
    lon: float
    south: float
    north: float
    west: float
    east: float
    enabled: bool
    note: str

    @property
    def wkt(self) -> str:
        w, e, s, n = self.west, self.east, self.south, self.north
        return f"POLYGON(({w} {s},{e} {s},{e} {n},{w} {n},{w} {s}))"


REGIONS = {
    "gulf_of_mannar": Region(
        "gulf_of_mannar", "Gulf of Mannar, Tamil Nadu",
        8.9, 79.0, 8.7, 9.35, 78.1, 79.35, True,
        "Primary pilot region. Bounding box is approximate."
    ),

    "palk_bay": Region(
        "palk_bay", "Palk Bay, Tamil Nadu",
        9.6, 79.45, 9.2, 10.3, 79.2, 79.9, True,
        "Expansion region. Bounding box is approximate; verify data coverage."
    ),

    "gulf_of_kachchh": Region(
        "gulf_of_kachchh", "Gulf of Kachchh, Gujarat",
        22.95, 69.5, 22.25, 23.67, 68.33, 70.67, True,
        "Regional profile. Approximate geographic extent; verify data coverage."
    ),

    "lakshadweep": Region(
        "lakshadweep", "Lakshadweep Islands",
        10.56, 72.64, 8.0, 12.5, 71.0, 74.0, True,
        "Island-group profile. Broad bounding box includes open water; verify data coverage."
    ),

    "andaman_nicobar": Region(
        "andaman_nicobar", "Andaman and Nicobar Islands",
        11.6, 92.7, 6.0, 14.0, 92.0, 94.0, True,
        "Island-group profile. Broad bounding box includes open water; verify data coverage."
    ),

    "chilika": Region(
        "chilika", "Chilika Lagoon, Odisha",
        19.72, 85.32, 19.46, 19.90, 85.08, 85.63, True,
        "Lagoon profile. Approximate extent; marine and lagoon data coverage may differ."
    ),
}


DEFAULT_REGION = "gulf_of_mannar"


def get_region(key: str) -> Region:
    region = REGIONS.get(key)
    if region is None or not region.enabled:
        return REGIONS[DEFAULT_REGION]
    return region
