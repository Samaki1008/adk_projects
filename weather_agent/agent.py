from google.adk.agents.llm_agent import Agent
import requests
from dotenv import load_dotenv
import logging
from typing import Any

load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

GET_COORDINATES_URL="https://geocoding-api.open-meteo.com/v1/search"
GET_WEATHER_URL="https://api.open-meteo.com/v1/forecast"
WMO_LABELS = {0: "Sunny", 1: "Mostly Sunny", 2: "Partly Cloudy", 3: "Cloudy"}

def get_city_coordinates(city: str):
    """ Get the city provided by user, and use the open-meteo API to get coordinates of the city"""
    try:
        coord_response = requests.get(
            GET_COORDINATES_URL, params={"name": city, "count": 1, "format": "json"}, timeout=10
        )
        coord_response.raise_for_status()
        get_coordinates = coord_response.json()
        if not get_coordinates.get("results", []):
            return {
                "status": "error",
                "message": "City not found"
            }
        city_latitude = get_coordinates["results"][0]["latitude"]
        city_longitude = get_coordinates["results"][0]["longitude"]
        return city_latitude, city_longitude
    except requests.exceptions.Timeout:
        logger.error(f"request timed out while fetcing the weather for {city}")
    except requests.exceptions.HTTPError as e:
        logger.error(f"HTTP error {e.response.status_code} while fetching the details for {city} = {e}")
    except requests.exceptions.RequestException as e:
        logger.error("Network failure for '%s': %s", city, e)
    except (ValueError, KeyError, IndexError) as e:
        logger.error(f"unexpected error = {e}")
    return {
        "status": "error",
        "error_code": "API_TIMEOUT",
        "message": "Weather service timed out."
    }

def get_weather_data(latitude, longitude):
    """ This function will be used to get the weather data of the city
        params = latitude, longitude
    """
    try:
        weather_response = requests.get(GET_WEATHER_URL, params={"latitude": latitude, "longitude": longitude,
                                                                 "current": "temperature_2m,relative_humidity_2m,weather_code"},
                                        timeout=10)
        weather_response.raise_for_status()
        weather_response_details = weather_response.json()
        current_temp = weather_response_details["current"]["temperature_2m"]
        current_humidity = weather_response_details["current"]["relative_humidity_2m"]
        current_weather = WMO_LABELS.get(weather_response_details["current"]["weather_code"])
        return current_temp, current_humidity, current_weather
    except requests.exceptions.Timeout:
        logger.error(f"request timed out while fetcing the weather for {longitude} and {longitude}")
    except requests.exceptions.HTTPError as e:
        logger.error(f"HTTP error {e.response.status_code} while fetching the details for {longitude} and {longitude} = {e}")
    except requests.exceptions.RequestException as e:
        logger.error("Network failure for '%s' '%s: %s", longitude, longitude,e)
    except (ValueError, KeyError, IndexError) as e:
        logger.error(f"unexpected error = {e}")
    return {
        "status": "error",
        "error_code": "API_TIMEOUT",
        "message": "Weather service timed out."
    }


def get_weather(city: str) -> dict[str, Any] | None:
    """Get the current weather (temperature, humidity, weather code) of a city using the Open-Meteo API."""
    try:

        city_latitude, city_longitude = get_city_coordinates(city)
        current_temp, current_humidity, current_weather = get_weather_data(city_latitude,city_longitude)
        return {"status": "Ok", "temp":current_temp, "humidity":current_humidity, "weather":current_weather}
    except requests.exceptions.Timeout:
        logger.error(f"request timed out while fetcing the weather for {city}")
    except requests.exceptions.HTTPError as e:
        logger.error(f"HTTP error {e.response.status_code} while fetching the details for {city} = {e}")
    except requests.exceptions.RequestException as e:
        logger.error("Network failure for '%s': %s", city, e)
    except (ValueError, KeyError, IndexError) as e:
        logger.error(f"unexpected error = {e}")
    return {
    "status": "error",
    "error_code": "API_TIMEOUT",
    "message": "Weather service timed out."
}



root_agent = Agent(
    model='gemini-3.5-flash',
    name='weather_agent',
    description='A helpful assistant for user questions.',
    instruction=""" you are the root agent that is used to get the weather info for the user provided city
    you need to return the temperature, humidity and weather condition
    Rules:
        - Alawys call the get_weather for weather related questions
        - Do not fabcricate the weather data
        - Always ask for the city if user did not provide the city name
        - always return the temp, humidity and weather condition
        - reject unrelated queries with grace
        - Handle tool failures gracefully.
    """,
    output_key="weather",
    tools=[get_weather],
)
