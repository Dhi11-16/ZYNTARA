import requests
from config import OVERPASS_URL, SEARCH_RADIUS_METRES

TAGS = {
    "mechanic": ('shop', 'car_repair'),
    "hospital": ('amenity', 'hospital'),
    "police": ('amenity', 'police'),
    "restaurant": ('amenity', 'restaurant'),
    "hotel": ('tourism', 'hotel')
}

def search_nearby(latitude, longitude, categories, radius=SEARCH_RADIUS_METRES):
    clauses = []
    for category in categories:
        if category not in TAGS:
            continue
        key, value = TAGS[category]
        clauses.append(
            f'node["{key}"="{value}"](around:{radius},{latitude},{longitude});'
            f'way["{key}"="{value}"](around:{radius},{latitude},{longitude});'
            f'relation["{key}"="{value}"](around:{radius},{latitude},{longitude});'
        )
    if not clauses:
        return []
    query = "[out:json][timeout:25];(" + "".join(clauses) + ");out center tags;"
    try:
        response = requests.post(
            OVERPASS_URL, data={"data": query}, timeout=35,
            headers={"User-Agent": "SmartCityAI/1.0 (educational project)"}
        )
        response.raise_for_status()
        elements = response.json().get("elements", [])
    except (requests.RequestException, ValueError):
        return []

    results, seen = [], set()
    for element in elements:
        tags = element.get("tags", {})
        point = element.get("center", element)
        if "lat" not in point or "lon" not in point:
            continue
        matched = None
        for category in categories:
            key, value = TAGS.get(category, (None, None))
            if key and tags.get(key) == value:
                matched = category
                break
        if not matched:
            continue
        name = tags.get("name", "Unnamed place")
        lat, lon = float(point["lat"]), float(point["lon"])
        unique_key = (name, round(lat, 5), round(lon, 5))
        if unique_key in seen:
            continue
        seen.add(unique_key)
        address = ", ".join(filter(None, [
            tags.get("addr:housenumber"), tags.get("addr:street"),
            tags.get("addr:city") or tags.get("addr:town")
        ]))
        results.append({
            "name": name, "category": matched, "lat": lat, "lon": lon,
            "phone": tags.get("phone") or tags.get("contact:phone"),
            "address": address
        })
    return results
