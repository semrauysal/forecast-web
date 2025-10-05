
from django.shortcuts import render
from .services.geocode import get_coords
from .services.weather_api import get_weather
from .services.forecast_api import get_forecast
from .cities import CITIES

def home(request):
    city = (request.GET.get("city") or "").strip()

    weather = None
    forecast = None
    coords = None
    msg = None
    msg_type = "info"

    
    if not city:
        return render(request, "weather/home.html", {
            "city": None,
            "weather": None,
            "forecast": None,
            "msg": None,
            "msg_type": "info",
            "cities": CITIES,
            "coords": None,
        })

    
    try:
        lat, lon = get_coords(f"{city}, Türkiye")
    except Exception:
        lat, lon = None, None

    if lat is None or lon is None:
        return render(request, "weather/home.html", {
            "city": city,
            "weather": None,
            "forecast": None,
            "msg": "Şehri bulamadım. Listeden bir il seç veya daha net yaz (örn: 'İzmir').",
            "msg_type": "warning",
            "cities": CITIES,
            "coords": None,
        })

    coords = {"lat": lat, "lon": lon}

    
    try:
        weather = get_weather(lat, lon)  
    except Exception:
        weather = None

    if weather is None:
        return render(request, "weather/home.html", {
            "city": city,
            "weather": None,
            "forecast": None,
            "msg": "Anlık hava verisi alınamadı. Lütfen daha sonra tekrar dene.",
            "msg_type": "danger",
            "cities": CITIES,
            "coords": coords,
        })

    
    try:
        forecast = get_forecast(lat, lon, days=7)  
    except Exception:
        forecast = None

    return render(request, "weather/home.html", {
        "city": city,
        "weather": weather,
        "forecast": forecast,
        "msg": None,
        "msg_type": "info",
        "cities": CITIES,
        "coords": coords,
    })
