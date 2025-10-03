import os
import requests

API_KEY = os.getenv("TOMORROW_API_KEY")

# Kod → TR açıklama
CODE_TR = {
    1000: "Güneşli",
    1100: "Parçalı bulutlu",
    1101: "Bulutlu",
    1102: "Çok bulutlu",
    2000: "Sisli",
    2100: "Hafif sis",
    3000: "Hafif rüzgar",
    3001: "Rüzgarlı",
    3002: "Şiddetli rüzgar",
    4000: "Yağmur çisenti",
    4001: "Yağmur",
    4200: "Hafif yağmur",
    4201: "Şiddetli yağmur",
    5000: "Kar",
    5001: "Kar çisenti",
    5100: "Hafif kar",
    5101: "Şiddetli kar",
    6000: "Sulu kar",
    6001: "Sulu kar yağışı",
    6200: "Hafif sulu kar",
    6201: "Şiddetli sulu kar",
    7000: "Dolu",
    7101: "Şiddetli dolu",
    7102: "Hafif dolu",
    8000: "Fırtına",
}

# Kod → Emoji
CODE_ICON = {
    1000: "☀️", 1100: "🌤️", 1101: "⛅", 1102: "☁️",
    2000: "🌫️", 2100: "🌫️",
    3000: "🌬️", 3001: "🌬️", 3002: "💨",
    4000: "🌦️", 4001: "🌧️", 4200: "🌦️", 4201: "🌧️",
    5000: "❄️", 5001: "🌨️", 5100: "🌨️", 5101: "❄️",
    6000: "🌨️", 6001: "🌨️", 6200: "🌨️", 6201: "❄️",
    7000: "🌩️", 7101: "🌩️", 7102: "🌩️",
    8000: "⛈️",
}

def _get(v, default=None):
    return default if v is None else v

def get_weather(lat: float, lon: float):
    """
    Tomorrow.io realtime endpoint'inden anlık hava verisi.
    Dönüş (örn):
    {
      "temperature": 27.1, "apparent": 26.1, "weather_code": 1000,
      "desc": "Güneşli", "icon": "☀️",
      "humidity": 15, "wind_speed": 1.4, "wind_dir": 177,
      "pressure": 909.4, "visibility": 16.0, "cloud_cover": 0
    }
    Hata/eksik durumda None döner.
    """
    if lat is None or lon is None: return None
    if not API_KEY: return None

    url = "https://api.tomorrow.io/v4/weather/realtime"
    params = {
        "location": f"{lat},{lon}",
        "units": "metric",
        # Bu alanları özellikle iste (bazı hesaplarda alanlar belirtilmezse dönmeyebilir)
        "fields": ",".join([
            "temperature",
            "temperatureApparent",
            "weatherCode",
            "humidity",
            "windSpeed",
            "windDirection",
            "pressureSeaLevel",
            "visibility",
            "cloudCover",
        ]),
        "apikey": API_KEY,
    }

    try:
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        values = data["data"]["values"]

        temp = _get(values.get("temperature"))
        app  = _get(values.get("temperatureApparent"))
        code = values.get("weatherCode")
        print(code)
        try:
            code = int(code) if code is not None else None
        except (TypeError, ValueError):
            code = None
        

        return {
            "temperature": temp,
            "apparent": app,
            "weather_code": code,
            "desc": CODE_TR.get(code, str(code) if code is not None else "Bilinmiyor"),
            "icon": CODE_ICON.get(code, "🌡️"),
            "humidity": _get(values.get("humidity")),                         # %
            "wind_speed": _get(values.get("windSpeed")),                      # m/s
            "wind_dir": _get(values.get("windDirection")),                    # derece
            "pressure": _get(values.get("pressureSeaLevel")),                 # hPa
            "visibility": _get(values.get("visibility")),                     # km
            "cloud_cover": _get(values.get("cloudCover")),                    # %
        }
    except requests.RequestException as e:
        print(e)
        return None
    except (KeyError, TypeError, ValueError) as e:
        print(e)
        return None
