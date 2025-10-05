# import requests
# from datetime import datetime, timezone
# from .weather_api import CODE_TR, CODE_ICON, API_KEY

# DOW_ENG = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"]

# def _to_int(v):
#     try:
#         return int(v)
#     except (TypeError, ValueError):
#         return None

# def _to_float(v):
#     try:
#         return float(v)
#     except (TypeError, ValueError):
#         return None

# def _ymd_and_dow(iso_str: str):
#     """ISO zamanı 'YYYY-MM-DD' ve kısa gün adı (SUN/MON/...) olarak döndür."""
#     if not iso_str:
#         return "", ""
#     # ISO 'Z' sonunu destekle
#     if iso_str.endswith("Z"):
#         dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
#     else:
#         dt = datetime.fromisoformat(iso_str)
#         if dt.tzinfo is None:
#             dt = dt.replace(tzinfo=timezone.utc)
#     ymd = dt.date().isoformat()
#     dow = DOW_ENG[dt.weekday()] if hasattr(dt, "weekday") else ""
#     # Python'da weekday(): Mon=0 ... Sun=6 → bizim diziyi Sun=0 istiyoruz
#     # hızlı düzeltme:
#     # Mon(0)→1 ... Sun(6)→0
#     idx = (dt.weekday() + 1) % 7
#     dow = DOW_ENG[idx]
#     return ymd, dow

# def get_forecast(lat: float, lon: float, days: int = 7):
#     """
#     Tomorrow.io'dan günlük (1d) tahminleri çeker.
#     Her gün için: {date, dow, max, min, code, desc, icon, humidity, wind, visibility}
#     """
#     if lat is None or lon is None or not API_KEY:
#         return None

#     url = "https://api.tomorrow.io/v4/weather/forecast"
#     params = {
#         "location": f"{lat},{lon}",
#         "timesteps": "1d",
#         "units": "metric",
#         "fields": ",".join([
#             "temperatureMax", "temperatureMin",
#             "weatherCode", "weatherCodeMax", "weatherCodeMin",
#             "humidityAvg", "windSpeedAvg", "visibilityAvg",
#         ]),
#         "apikey": API_KEY,
#     }

#     try:
#         resp = requests.get(url, params=params, timeout=12)
#         resp.raise_for_status()
#         data = resp.json()

#         daily = (data.get("timelines") or {}).get("daily") or []
#         out = []
#         for it in daily[:days]:
#             values = it.get("values") or {}
#             date_str, dow = _ymd_and_dow(it.get("time"))

#             tmax = _to_float(values.get("temperatureMax"))
#             tmin = _to_float(values.get("temperatureMin"))

#             code = values.get("weatherCodeMax")
#             if code is None: code = values.get("weatherCode")
#             if code is None: code = values.get("weatherCodeMin")
#             code = _to_int(code)

#             desc = CODE_TR.get(code, "Bilinmiyor") if code is not None else "Bilinmiyor"
#             icon = CODE_ICON.get(code, "🌡️")

#             out.append({
#                 "date": date_str,
#                 "dow": dow,
#                 "max": tmax,
#                 "min": tmin,
#                 "code": code,
#                 "desc": desc,
#                 "icon": icon,
#                 "humidity": _to_float(values.get("humidityAvg")),
#                 "wind": _to_float(values.get("windSpeedAvg")),
#                 "visibility": _to_float(values.get("visibilityAvg")),
#             })
#         print(out)
#         return out or None

#     except requests.RequestException as e:
#         print(e)
#         return None
#     except (TypeError, ValueError, KeyError) as e:
#         print(e)
#         return None

# weather/services/forecast_api.py

import requests
from datetime import datetime, timezone
from .weather_api import CODE_TR, CODE_ICON, API_KEY

# Python: Monday=0 ... Sunday=6
# Biz: SUN önde olsun diye +1 kaydırıyoruz.
_DOW_SUN_FIRST = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"]

def _to_int(v):
    try:
        return int(v)
    except (TypeError, ValueError):
        return None

def _to_float(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None

def _ymd_and_dow(iso_str: str):
    """ISO zamanı 'YYYY-MM-DD' ve kısa gün adı (SUN/MON/...) döndür."""
    if not iso_str:
        return "", ""
    # 'Z' (UTC) sonunu destekle
    if iso_str.endswith("Z"):
        dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
    else:
        dt = datetime.fromisoformat(iso_str)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)

    ymd = dt.date().isoformat()
    # Monday(0) → 1, ..., Sunday(6) → 0 (SUN-first)
    dow = _DOW_SUN_FIRST[(dt.weekday() + 1) % 7]
    return ymd, dow

def get_forecast(lat: float, lon: float, days: int = 7):
    """
    Tomorrow.io'dan günlük (1d) tahminleri çeker.
    Her gün için şu alanları döndürür:
    {date, dow, max, min, code, desc, icon, humidity, wind, visibility}
    """
    if not API_KEY or lat is None or lon is None:
        return None

    url = "https://api.tomorrow.io/v4/weather/forecast"
    params = {
        "location": f"{lat},{lon}",
        "timesteps": "1d",
        "units": "metric",
        "fields": ",".join([
            "temperatureMax", "temperatureMin",
            "weatherCode", "weatherCodeMax", "weatherCodeMin",
            "humidityAvg", "windSpeedAvg", "visibilityAvg",
        ]),
        "apikey": API_KEY,
    }

    try:
        resp = requests.get(url, params=params, timeout=12)
        resp.raise_for_status()
        data = resp.json()

        daily = (data.get("timelines") or {}).get("daily") or []
        out = []

        for it in daily[:days]:
            values = it.get("values") or {}
            date_str, dow = _ymd_and_dow(it.get("time"))

            tmax = _to_float(values.get("temperatureMax"))
            tmin = _to_float(values.get("temperatureMin"))

            # code öncelik: Max → weatherCode → Min
            code = next(
                (c for c in (
                    _to_int(values.get("weatherCodeMax")),
                    _to_int(values.get("weatherCode")),
                    _to_int(values.get("weatherCodeMin")),
                ) if c is not None),
                None
            )

            desc = CODE_TR.get(code, "Bilinmiyor") if code is not None else "Bilinmiyor"
            icon = CODE_ICON.get(code, "🌡️")

            out.append({
                "date": date_str,
                "dow": dow,
                "max": tmax,
                "min": tmin,
                "code": code,
                "desc": desc,
                "icon": icon,
                "humidity": _to_float(values.get("humidityAvg")),
                "wind": _to_float(values.get("windSpeedAvg")),
                "visibility": _to_float(values.get("visibilityAvg")),
            })

        return out or None

    except (requests.RequestException, ValueError, TypeError, KeyError) as e:
        # Prod'da logging tercih edilir; şimdilik sessizce None
        # print(e)
        return None

