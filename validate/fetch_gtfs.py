"""
Download current GTFS for all 24 Clipper agencies from the 511 SF Bay Open-Data API.

Requires a free 511 token: https://511.org/open-data/token
Set it in the environment before running:

    export FIVEONEONE_API_TOKEN=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
    python3 fetch_gtfs.py            # writes ./gtfs511/<agency>.zip

Optionally set GTFS_DIR to change the output directory.
"""
import os, time, urllib.request

TOKEN = os.environ.get("FIVEONEONE_API_TOKEN")
if not TOKEN:
    raise SystemExit("Set FIVEONEONE_API_TOKEN (free token from https://511.org/open-data/token)")

OUT = os.environ.get("GTFS_DIR", "gtfs511")
os.makedirs(OUT, exist_ok=True)

# agency key -> 511 operator id
OPERATORS = {
    "santa_rosa": "SR", "smart": "SA", "petaluma": "PE", "sonoma_ct": "SO",
    "vine": "VN", "vacaville": "VC", "fast": "FS", "soltrans": "ST",
    "westcat": "WC", "ggt": "GG", "marin": "MA", "gg_ferry": "GF",
    "muni": "SF", "sf_ferry": "SB", "bart": "BA", "actransit": "AC",
    "county_conn": "CC", "tridelta": "3D", "wheels": "WH", "unioncity": "UC",
    "dumbarton": "DE", "samtrans": "SM", "caltrain": "CT", "vta": "SC",
}

for key, op in OPERATORS.items():
    url = f"https://api.511.org/transit/datafeeds?api_key={TOKEN}&operator_id={op}"
    dst = os.path.join(OUT, f"{key}.zip")
    try:
        urllib.request.urlretrieve(url, dst)
        print(f"{key:12} ({op}): {os.path.getsize(dst):>9} bytes")
    except Exception as e:
        print(f"{key:12} ({op}): ERROR {e}")
    time.sleep(1.0)  # be gentle with the API
