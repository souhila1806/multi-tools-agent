import requests
from langchain_core.tools import tool
from currency_not_found_exception import CurrencyNotFoundError

@tool
def get_weather(city: str) -> str:
    """Fetches current weather for a given city using free, no-key APIs."""

    print(f"CALLING GET WEATHER TOOL FOR CITY {city}")
    try:
        # Step 1: geocode city name -> lat/lon
        geo_resp = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": city, "count": 1},
            timeout=5,
        )
        geo_resp.raise_for_status()
        geo_data = geo_resp.json()

        if not geo_data.get("results"):
            raise ValueError(f"City '{city}' not found")

        location = geo_data["results"][0]
        lat, lon = location["latitude"], location["longitude"]

        # Step 2: fetch current weather for that lat/lon
        weather_resp = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={"latitude": lat, "longitude": lon, "current_weather": True},
            timeout=5,
        )
        weather_resp.raise_for_status()
        weather_data = weather_resp.json()["current_weather"]

        return (
            f"Weather in {city}: {weather_data['temperature']}°C, "
            f"windspeed {weather_data['windspeed']} km/h"
        )

    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"Weather API request failed: {e}")
    except (KeyError, ValueError) as e:
        raise RuntimeError(f"Weather lookup failed: {e}")


@tool
def currency_conversion(amount:float,currency_from:str,currency_to:str):
    """converting an amount from a currency to another"""

    print(f"CALLING CURRECNY CONVERSION TOOL FOR AMOUNT {amount} from currency {currency_from} to currency {currency_to}")

    conversions = {
        ("EUR", "DZD"): 280.0,
        ("USD", "DZD"): 260.0,
        ("EUR", "USD"): 1.08,
        ("GBP", "DZD"): 328.0,
        ("GBP", "USD"): 1.27,
        ("JPY", "USD"): 0.0067,
        ("CNY", "USD"): 0.14,
    }

    if currency_from.upper() == currency_to.upper():
        ratio=1
    elif (currency_from.upper(),currency_to.upper()) in conversions:
        ratio=conversions[(currency_from.upper(),currency_to.upper())]
    elif (currency_to.upper(),currency_from.upper()) in conversions:
        ratio=1/conversions[(currency_to.upper(),currency_from.upper())]
    else:
        raise CurrencyNotFoundError(
        f"No conversion rate found for {currency_from} -> {currency_to}"
    ) 

    result=amount*ratio
    return "{} {} is equal to {} {}".format(amount, currency_from, result, currency_to)