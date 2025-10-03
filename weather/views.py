# weather/views.py

# from django.shortcuts import render
# from .services.geocode import get_coords
# from .services.weather_api import get_weather
# from .services.forecast_api import get_forecast
# from .cities import CITIES

# def home(request):
#     """
#     Şehir seçimi yoksa da her zaman template'i döndürür.
#     """
#     city = (request.GET.get("city") or "").strip()
#     context = {
#         "city": None,
#         "weather": None,
#         "forecast": None,
#         "msg": None,
#         "msg_type": "info",
#         "cities": CITIES,
#     }

#     if city:
#         context["city"] = city
#         q = f"{city}, Türkiye"
#         lat, lon = get_coords(q)
#         if lat is None or lon is None:
#             context["msg"] = "Şehri bulamadım. Listeden bir il seç."
#             context["msg_type"] = "warning"
#         else:
#             w = get_weather(lat, lon)
#             if w is None:
#                 context["msg"] = "Anlık hava verisi alınamadı."
#                 context["msg_type"] = "danger"
#             else:
#                 context["weather"] = w
#                 try:
#                     context["forecast"] = get_forecast(lat, lon, days=7)
#                 except Exception:
#                     context["forecast"] = None

#     # HER ZAMAN template render!
#     return render(request, "weather/home.html", context)

# def home(request):
#     city = (request.GET.get("city") or "").strip()
#     weather = None
#     forecast = None
#     msg = None
#     msg_type = "info"
#     coords = None  # ← EKLENDİ

#     if city:
#         query = f"{city}, Türkiye"
#         lat, lon = get_coords(query)

#         if lat is None or lon is None:
#             msg = "Şehri bulamadım. Listeden bir il seç veya daha net yaz (örn: 'İzmir')."
#             msg_type = "warning"
#         else:
#             coords = {"lat": lat, "lon": lon}  # ← EKLENDİ
#             weather, err = get_weather(lat, lon) if callable(get_weather) else (None, None)
#             if weather is None:
#                 msg = "Anlık hava verisi şu an alınamadı. Biraz sonra tekrar dene."
#                 msg_type = "danger"
#             else:
#                 forecast = get_forecast(lat, lon, days=7)

#     return render(request, "weather/home.html", {
#         "city": city or None,
#         "weather": weather,
#         "forecast": forecast,
#         "msg": msg,
#         "msg_type": msg_type,
#         "cities": CITIES,
#         "coords": coords,          # ← TEMPLATE'E GİDER
#     })
 

 # weather/views.py

# weather/views.py

from django.shortcuts import render
from .services.geocode import get_coords
from .services.weather_api import get_weather
from .services.forecast_api import get_forecast
from .cities import CITIES


def _normalize_coords(geo_result):
    """
    get_coords çıktısı (lat, lon) veya (lat, lon, display_name) olabilir.
    Ne gelirse gelsin (lat, lon) döndür, aksi halde (None, None).
    """
    if geo_result is None:
        return None, None
    try:
        # Tuple / list ise
        if isinstance(geo_result, (tuple, list)):
            if len(geo_result) >= 2:
                return float(geo_result[0]), float(geo_result[1])
            return None, None
        # Dict gelirse
        if isinstance(geo_result, dict):
            lat = geo_result.get("lat") 
            lon = geo_result.get("lon")
            return (float(lat), float(lon)) if lat is not None and lon is not None else (None, None)
    except Exception:
        return None, None
    return None, None


def _normalize_weather(res):
    """
    get_weather bazen (data, err) bazen sadece dict döndürebilir.
    Dönüş: (weather_dict_or_None, err_or_None)
    """
    # Hiçbir şey gelmediyse
    if res is None:
        return None, None
    # Tuple ise (data, err) bekle
    if isinstance(res, tuple):
        if len(res) == 2:
            return res[0], res[1]
        # beklenmedik uzunlukta tuple
        return res[0], None
    # Dict ise
    if isinstance(res, dict):
        return res, None
    # Diğer her şey
    return None, None


def home(request):
    """
    Ana sayfa:
      - city varsa: geocode -> (lat, lon)
      - anlık hava -> weather
      - 7 günlük tahmin -> forecast
      - coords -> harita için
      - her durumda template render edilir (sayfa boş dönmez)
    """
    city = (request.GET.get("city") or "").strip()

    weather = None
    forecast = None
    msg = None
    msg_type = "info"
    coords = None

    if city:
        # 1) Geocode
        try:
            geo = get_coords(f"{city}, Türkiye")
        except Exception:
            geo = None
        lat, lon = _normalize_coords(geo)

        if lat is None or lon is None:
            msg = "Şehri bulamadım. Listeden bir il seç veya daha net yaz (örn: 'İzmir')."
            msg_type = "warning"
        else:
            coords = {"lat": lat, "lon": lon}

            # 2) Anlık hava
            try:
                w, err = _normalize_weather(get_weather(lat, lon))
            except Exception:
                w, err = None, "unknown"

            if w is None:
                reasons = {
                    "rate":   "Çok sık istek attın gibi görünüyor (429). 1–2 dakika sonra tekrar dene.",
                    "auth":   "API anahtarı geçersiz/izinsiz görünüyor (401/403). .env içindeki TOMORROW_API_KEY değerini kontrol et.",
                    "network":"Ağ bağlantısında sorun oluştu. İnternet/Firewall kontrol et ve tekrar dene.",
                    "parse":  "Servis yanıtı beklenenden farklı geldi. Biraz sonra tekrar dene.",
                    "apikey": "API anahtarı bulunamadı. .env dosyasına TOMORROW_API_KEY ekleyip sunucuyu yeniden başlat.",
                    "geocode":"Konum çözümlenemedi. Listeden bir il seç veya daha net yaz.",
                    "unknown":"Beklenmeyen bir hata oluştu. Biraz sonra tekrar dene.",
                    None:     "Anlık hava verisi şu an alınamadı. Biraz sonra tekrar dene.",
                }
                msg = reasons.get(err, reasons[None])
                msg_type = "danger"
            else:
                weather = w
                # 3) 7 günlük tahmin
                try:
                    forecast = get_forecast(lat, lon, days=7)
                except Exception:
                    forecast = None

    context = {
        "city": city or None,
        "weather": weather or None,
        "forecast": forecast or None,
        "msg": msg,
        "msg_type": msg_type,
        "cities": CITIES,
        "coords": coords,  # harita için
    }
    return render(request, "weather/home.html", context)
