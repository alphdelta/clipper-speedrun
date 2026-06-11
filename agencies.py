"""
The 24 Bay Area transit agencies that accept Clipper (per MTC Clipper BayPass program).
For each agency we store:
  - a representative boarding HUB (used for route optimization)
  - an approximate service-area POLYGON (used for the coverage map)
  - region grouping, color, and a short note.
Coordinates are [lat, lng].
"""

AGENCIES = [
    {
        "id": "vta", "name": "VTA", "full": "Santa Clara Valley Transportation Authority",
        "region": "South Bay", "color": "#e6194B",
        "hub": [37.3297, -121.9020],  # San Jose Diridon
        "hub_name": "San Jose Diridon",
        "note": "Light rail + buses across Santa Clara County (San Jose, Santa Clara, Mountain View, Milpitas).",
        "area": [[37.486,-122.000],[37.412,-121.870],[37.300,-121.720],[37.230,-121.760],
                 [37.265,-121.945],[37.345,-122.040],[37.420,-122.110],[37.486,-122.000]]
    },
    {
        "id": "caltrain", "name": "Caltrain", "full": "Caltrain commuter rail",
        "region": "Peninsula", "color": "#3cb44b",
        "hub": [37.4419, -122.1700],  # Palo Alto area
        "hub_name": "Palo Alto Caltrain",
        "note": "Commuter rail along the Peninsula corridor: San Francisco \u2013 San Jose \u2013 Gilroy.",
        "area": [[37.776,-122.395],[37.657,-122.405],[37.486,-122.232],[37.392,-122.080],
                 [37.329,-121.902],[37.345,-121.880],[37.420,-122.030],[37.560,-122.300],
                 [37.700,-122.400],[37.776,-122.395]]
    },
    {
        "id": "samtrans", "name": "SamTrans", "full": "San Mateo County Transit District",
        "region": "Peninsula", "color": "#4363d8",
        "hub": [37.5630, -122.3255],  # San Mateo
        "hub_name": "San Mateo",
        "note": "Buses across San Mateo County, from Daly City/SF down the Peninsula to Palo Alto.",
        "area": [[37.708,-122.470],[37.620,-122.490],[37.510,-122.460],[37.440,-122.300],
                 [37.470,-122.180],[37.560,-122.250],[37.660,-122.400],[37.708,-122.470]]
    },
    {
        "id": "muni", "name": "Muni", "full": "San Francisco Municipal Railway (SFMTA)",
        "region": "San Francisco", "color": "#f58231",
        "hub": [37.7790, -122.4170],  # SF
        "hub_name": "San Francisco (Civic Center)",
        "note": "Metro, buses, cable cars & streetcars across the city of San Francisco (24-hr Owl network).",
        "area": [[37.808,-122.418],[37.810,-122.470],[37.735,-122.505],[37.708,-122.470],
                 [37.710,-122.390],[37.770,-122.378],[37.808,-122.418]]
    },
    {
        "id": "bart", "name": "BART", "full": "Bay Area Rapid Transit",
        "region": "Regional", "color": "#911eb4",
        "hub": [37.8044, -122.2712],  # Oakland 12th St
        "hub_name": "Oakland 12th St",
        "note": "Regional heavy rail: SF, East Bay (to Antioch & Dublin), Peninsula (SFO/Millbrae), Berryessa/San Jose.",
        "area": [[37.792,-122.397],[37.873,-122.300],[37.974,-122.029],[38.004,-121.806],
                 [37.701,-121.900],[37.591,-122.017],[37.486,-122.232],[37.600,-122.400],
                 [37.792,-122.397]]
    },
    {
        "id": "actransit", "name": "AC Transit", "full": "Alameda-Contra Costa Transit District",
        "region": "East Bay", "color": "#42d4f4",
        "hub": [37.8044, -122.2712],  # Oakland
        "hub_name": "Oakland",
        "note": "Buses across the inner East Bay from Richmond to Fremont, plus Transbay routes to SF.",
        "area": [[37.936,-122.348],[37.880,-122.270],[37.760,-122.150],[37.640,-122.060],
                 [37.530,-121.990],[37.555,-122.040],[37.700,-122.180],[37.840,-122.300],
                 [37.936,-122.348]]
    },
    {
        "id": "unioncity", "name": "Union City Transit", "full": "Union City Transit",
        "region": "East Bay", "color": "#f032e6",
        "hub": [37.5908, -122.0175],  # Union City BART
        "hub_name": "Union City BART",
        "note": "Local buses within Union City, feeding Union City BART.",
        "area": [[37.620,-122.070],[37.600,-122.000],[37.560,-121.980],[37.555,-122.040],
                 [37.590,-122.075],[37.620,-122.070]]
    },
    {
        "id": "dumbarton", "name": "Dumbarton Express", "full": "Dumbarton Express Consortium",
        "region": "East Bay / Peninsula", "color": "#bfef45",
        "hub": [37.5908, -122.0175],  # Union City BART
        "hub_name": "Union City BART \u2194 Stanford",
        "note": "Transbay bus over the Dumbarton Bridge: Union City BART \u2194 Stanford/Palo Alto.",
        "area": [[37.591,-122.017],[37.520,-122.090],[37.460,-122.140],[37.442,-122.143],
                 [37.470,-122.110],[37.540,-122.040],[37.591,-122.017]]
    },
    {
        "id": "wheels", "name": "Wheels (LAVTA)", "full": "Livermore Amador Valley Transit Authority",
        "region": "East Bay", "color": "#fabed4",
        "hub": [37.7016, -121.8996],  # Dublin/Pleasanton BART
        "hub_name": "Dublin/Pleasanton BART",
        "note": "Buses in the Tri-Valley: Dublin, Pleasanton, Livermore.",
        "area": [[37.715,-121.940],[37.705,-121.760],[37.660,-121.730],[37.650,-121.890],
                 [37.690,-121.940],[37.715,-121.940]]
    },
    {
        "id": "countyconnection", "name": "County Connection", "full": "Central Contra Costa Transit Authority",
        "region": "East Bay", "color": "#469990",
        "hub": [37.9057, -122.0676],  # Walnut Creek BART
        "hub_name": "Walnut Creek BART",
        "note": "Buses in central Contra Costa: Walnut Creek, Concord, Pleasant Hill, Danville, San Ramon.",
        "area": [[37.998,-122.060],[37.980,-121.920],[37.800,-121.930],[37.760,-122.030],
                 [37.880,-122.110],[37.998,-122.060]]
    },
    {
        "id": "tridelta", "name": "Tri Delta Transit", "full": "Eastern Contra Costa Transit Authority",
        "region": "East Bay", "color": "#9A6324",
        "hub": [38.0049, -121.8058],  # Antioch BART
        "hub_name": "Antioch BART",
        "note": "Buses in eastern Contra Costa: Antioch, Pittsburg, Brentwood, Oakley.",
        "area": [[38.030,-121.890],[38.020,-121.690],[37.930,-121.690],[37.930,-121.880],
                 [38.005,-121.900],[38.030,-121.890]]
    },
    {
        "id": "westcat", "name": "WestCAT", "full": "Western Contra Costa Transit Authority",
        "region": "East Bay / North Bay", "color": "#800000",
        "hub": [38.0171, -122.2886],  # Hercules Transit Center
        "hub_name": "Hercules Transit Center",
        "note": "Buses in western Contra Costa: Hercules, Pinole, Rodeo, Crockett; Lynx express to SF.",
        "area": [[38.040,-122.300],[38.020,-122.220],[37.990,-122.270],[37.960,-122.330],
                 [38.010,-122.330],[38.040,-122.300]]
    },
    {
        "id": "soltrans", "name": "SolTrans", "full": "Solano County Transit",
        "region": "North Bay / Solano", "color": "#808000",
        "hub": [38.1041, -122.2566],  # Vallejo
        "hub_name": "Vallejo Transit Center",
        "note": "Buses in southern Solano: Vallejo & Benicia, with links to Fairfield and El Cerrito BART.",
        "area": [[38.130,-122.270],[38.110,-122.150],[38.040,-122.140],[38.040,-122.270],
                 [38.090,-122.290],[38.130,-122.270]]
    },
    {
        "id": "fast", "name": "FAST", "full": "Fairfield and Suisun Transit",
        "region": "North Bay / Solano", "color": "#ffd8b1",
        "hub": [38.2494, -122.0400],  # Fairfield Transportation Center
        "hub_name": "Fairfield Transportation Center",
        "note": "Buses in Fairfield & Suisun City, plus intercity links to Vacaville, Vallejo and Sacramento.",
        "area": [[38.280,-122.080],[38.270,-121.980],[38.220,-121.990],[38.225,-122.070],
                 [38.260,-122.090],[38.280,-122.080]]
    },
    {
        "id": "vacaville", "name": "Vacaville City Coach", "full": "Vacaville City Coach",
        "region": "North Bay / Solano", "color": "#000075",
        "hub": [38.3566, -121.9877],  # Vacaville
        "hub_name": "Vacaville",
        "note": "Local buses within Vacaville.",
        "area": [[38.380,-122.010],[38.375,-121.950],[38.335,-121.955],[38.335,-122.010],
                 [38.360,-122.020],[38.380,-122.010]]
    },
    {
        "id": "vine", "name": "Napa Valley VINE", "full": "Napa Valley Transportation Authority",
        "region": "North Bay", "color": "#a9a9a9",
        "hub": [38.2975, -122.2869],  # Napa
        "hub_name": "Napa (Soscol Gateway)",
        "note": "Buses through Napa Valley (Vallejo \u2013 Napa \u2013 Calistoga) and to BART/ferry.",
        "area": [[38.510,-122.560],[38.420,-122.350],[38.300,-122.280],[38.230,-122.270],
                 [38.290,-122.360],[38.400,-122.500],[38.510,-122.560]]
    },
    {
        "id": "sonomacounty", "name": "Sonoma County Transit", "full": "Sonoma County Transit",
        "region": "North Bay", "color": "#fffac8",
        "hub": [38.2919, -122.4580],  # Sonoma
        "hub_name": "Sonoma Plaza",
        "note": "Buses across Sonoma County connecting Sonoma, Petaluma, Santa Rosa, Healdsburg, Sebastopol.",
        "area": [[38.700,-122.870],[38.560,-122.560],[38.300,-122.400],[38.230,-122.560],
                 [38.350,-122.720],[38.500,-122.870],[38.700,-122.870]]
    },
    {
        "id": "santarosa", "name": "Santa Rosa CityBus", "full": "Santa Rosa CityBus",
        "region": "North Bay", "color": "#aaffc3",
        "hub": [38.4405, -122.7144],  # Santa Rosa
        "hub_name": "Santa Rosa Downtown",
        "note": "Local buses within the city of Santa Rosa.",
        "area": [[38.480,-122.760],[38.470,-122.660],[38.410,-122.660],[38.405,-122.760],
                 [38.445,-122.780],[38.480,-122.760]]
    },
    {
        "id": "smart", "name": "SMART", "full": "Sonoma-Marin Area Rail Transit",
        "region": "North Bay", "color": "#e6beff",
        "hub": [38.2324, -122.6367],  # Petaluma (mid-line)
        "hub_name": "Petaluma SMART",
        "note": "Passenger rail: Sonoma County Airport \u2013 Santa Rosa \u2013 Petaluma \u2013 San Rafael \u2013 Larkspur.",
        "area": [[38.509,-122.812],[38.440,-122.714],[38.232,-122.637],[37.974,-122.531],
                 [37.945,-122.530],[38.230,-122.660],[38.460,-122.760],[38.509,-122.812]]
    },
    {
        "id": "petaluma", "name": "Petaluma Transit", "full": "Petaluma Transit",
        "region": "North Bay", "color": "#dcbeff",
        "hub": [38.2324, -122.6367],  # Petaluma
        "hub_name": "Petaluma",
        "note": "Local buses within the city of Petaluma.",
        "area": [[38.270,-122.660],[38.260,-122.600],[38.210,-122.600],[38.210,-122.670],
                 [38.245,-122.685],[38.270,-122.660]]
    },
    {
        "id": "marin", "name": "Marin Transit", "full": "Marin County Transit District",
        "region": "North Bay", "color": "#ffe119",
        "hub": [37.9735, -122.5311],  # San Rafael Transit Center
        "hub_name": "San Rafael Transit Center",
        "note": "Local buses across Marin County (San Rafael, Novato, Mill Valley, Sausalito).",
        "area": [[38.120,-122.570],[38.020,-122.500],[37.900,-122.500],[37.860,-122.560],
                 [37.950,-122.620],[38.080,-122.620],[38.120,-122.570]]
    },
    {
        "id": "ggtransit", "name": "Golden Gate Transit", "full": "Golden Gate Bridge, Highway & Transportation District",
        "region": "North Bay", "color": "#f58231",
        "hub": [37.9735, -122.5311],  # San Rafael
        "hub_name": "San Rafael \u2194 San Francisco",
        "note": "Regional buses: Marin & Sonoma \u2194 San Francisco across the Golden Gate Bridge.",
        "area": [[38.340,-122.710],[38.110,-122.570],[37.974,-122.531],[37.806,-122.470],
                 [37.830,-122.420],[37.974,-122.490],[38.230,-122.640],[38.340,-122.710]]
    },
    {
        "id": "ggferry", "name": "Golden Gate Ferry", "full": "Golden Gate Ferry",
        "region": "North Bay / SF", "color": "#00bcd4",
        "hub": [37.9455, -122.5093],  # Larkspur Ferry
        "hub_name": "Larkspur Ferry Terminal",
        "note": "Ferries: Larkspur & Sausalito \u2194 San Francisco Ferry Building (plus Tiburon, Angel Island).",
        "area": [[37.946,-122.509],[37.859,-122.485],[37.796,-122.394],[37.820,-122.380],
                 [37.880,-122.470],[37.946,-122.509]]
    },
    {
        "id": "sfbayferry", "name": "SF Bay Ferry", "full": "San Francisco Bay Ferry (WETA)",
        "region": "Regional", "color": "#1f78b4",
        "hub": [37.7955, -122.3937],  # SF Ferry Building
        "hub_name": "SF Ferry Building",
        "note": "Ferries: SF \u2194 Oakland, Alameda, Richmond, Vallejo, South SF.",
        "area": [[38.104,-122.265],[37.935,-122.348],[37.796,-122.394],[37.770,-122.270],
                 [37.860,-122.250],[37.960,-122.280],[38.104,-122.265]]
    },
]
