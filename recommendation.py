"""Ranks places returned by your existing nearby_places.py.
Place dictionaries can contain name/category/distance_km/phone/address.
This module does not fetch or invent business listings.
"""
def rank_places(places, preferred_category=None, limit=10):
    preferred = (preferred_category or "").strip().lower()
    ranked = []
    for place in places:
        item = dict(place)
        category = str(item.get("category", "")).lower()
        try:
            distance = float(item.get("distance_km", 999999))
        except (TypeError, ValueError):
            distance = 999999
        score = (100 if preferred and preferred in category else 0)
        if 0 <= distance < 999999:
            score += max(0, 50 - distance)
        item["zyntara_score"] = round(score, 2)
        ranked.append(item)
    ranked.sort(key=lambda item: item["zyntara_score"], reverse=True)
    return ranked[:max(1, int(limit))]
