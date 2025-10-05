import os
import requests

CONTACT = os.getenv("APP_CONTACT", "semrauyusal@gmail.com")

def get_coords(city_name: str):
    """Şehir adını OpenStreetMap Nominatim API ile (lat, lon) olarak döndürür."""
    if not city_name:
        return None, None

    try:
        resp = requests.get(
            "https://nominatim.openstreetmap.org/search",
            params={"q": city_name, "format": "json", "limit": 1},
            headers={
                "User-Agent": f"weather-app (mailto:{CONTACT})",
                "Accept-Language": "tr",
            },
            timeout=10
        )
        resp.raise_for_status()

        data = resp.json()
        if not data:
            return None, None

        first = data[0]
        return float(first.get("lat")), float(first.get("lon"))

    except Exception:
        return None, None

