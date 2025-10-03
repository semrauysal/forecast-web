import os
import requests

# .env'den iletişim bilgisi (Nominatim politikası için)
CONTACT = os.getenv("APP_CONTACT", "semrauyusal@gmail.com")

def get_coords(city_name: str):
    """
    Şehir adını OpenStreetMap Nominatim ile (lat, lon)'a çevirir.
    Hata/boş sonuçta (None, None) döner.
    """
    if not city_name:
        return None, None

    url = "https://nominatim.openstreetmap.org/search"
    params = {"q": city_name, "format": "json", "limit": 1}
    headers = {
        "User-Agent": f"weather-app (mailto:{CONTACT})",
        "Accept-Language": "tr",
    }

    try:
        resp = requests.get(url, params=params, headers=headers, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        if not data:
            return None, None
        lat = float(data[0]["lat"])
        lon = float(data[0]["lon"])
        return lat, lon
    except requests.RequestException:
        # Ağ hatası, rate-limit, DNS, timeout vs.
        return None, None
    except (KeyError, ValueError):
        # Beklenmeyen JSON yapısı veya sayı dönüşüm hatası
        return None, None
