import requests
import math
import time


# -----------------------------------
# 1️⃣ GET LAT / LON (Nominatim - OSM)
# -----------------------------------
def get_coordinates(location_query):
    url = "https://nominatim.openstreetmap.org/search"
    params = {
        "q": location_query,
        "format": "json",
        "limit": 1,
        "countrycodes": "in",
    }
    headers = {
        "User-Agent": "SmartRx-FinalYearProject (student@college.edu)"
    }

    try:
        response = requests.get(url, params=params, headers=headers, timeout=10)
        if response.status_code != 200:
            return None, None

        data = response.json()
        if not data:
            return None, None

        return float(data[0]["lat"]), float(data[0]["lon"])

    except Exception:
        return None, None


# -----------------------------------
# 2️⃣ DISTANCE CALCULATION (KM)
# -----------------------------------
def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2) ** 2
    )
    return round(R * 2 * math.asin(math.sqrt(a)), 2)


# -----------------------------------
# 3️⃣ FIND NEARBY PHARMACIES (Overpass)
# -----------------------------------
def find_nearby_pharmacies(lat, lon, radius=5000, limit=3):
    overpass_url = "https://overpass-api.de/api/interpreter"

    headers = {
        "User-Agent": "SmartRx-FinalYearProject (student@college.edu)"
    }

    # ⏳ Required rate-limit pause
    time.sleep(1)

    query = f"""
    [out:json];
    (
      node["amenity"="pharmacy"](around:{radius},{lat},{lon});
      node["shop"="pharmacy"](around:{radius},{lat},{lon});
    );
    out;
    """

    try:
        response = requests.post(
            overpass_url,
            data=query,
            headers=headers,
            timeout=25
        )

        if response.status_code != 200:
            return []

        data = response.json()
        pharmacies = []

        for el in data.get("elements", []):
            tags = el.get("tags", {})

            name = tags.get("name", "Local Pharmacy")

            address_parts = [
                tags.get("addr:housenumber"),
                tags.get("addr:street"),
                tags.get("addr:suburb"),
                tags.get("addr:city"),
                tags.get("addr:postcode"),
            ]

            address = ", ".join([a for a in address_parts if a]) or f"Near {name}"

            distance = haversine(lat, lon, el["lat"], el["lon"])

            pharmacies.append({
                "name": name,
                "address": address,
                "distance_km": distance,
            })

        pharmacies.sort(key=lambda x: x["distance_km"])
        return pharmacies[:limit]

    except Exception:
        return []
