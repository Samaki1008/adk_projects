from unittest.mock import Mock, patch
from weather_agent.agent import get_weather


@patch("weather_agent.agent.requests.get")
def test_get_weather_success(mock_get):
    coordinate_response = Mock()
    coordinate_response.json.return_value = {
        "results": [
            {
                "name": "Bengaluru",
                "latitude": 12.97,
                "longitude": 77.59,
            }
        ]
    }

    weather_response = Mock()
    weather_response.json.return_value = {
        "current": {
            "temperature_2m": 26,
            "relative_humidity_2m": 65,
            "weather_code": 2,
        }
    }

    # Wire the sequential return values to mock_get
    mock_get.side_effect = [coordinate_response, weather_response]

    result = get_weather("Bengaluru")

    assert result["status"] == "Ok"
    assert result["temp"] == 26
    assert result["humidity"] == 65
    assert result["weather"] == "Partly Cloudy"
    assert mock_get.call_count == 2
