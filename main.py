import requests

API_KEY = "47db8366d859ef794200cebe48159112"

BASE_URL = "https://api.openweathermap.org/data/2.5/weather"

city = input("Enter city name: ").strip()

if city == "":
    print("City name cannot be empty.")
    exit()

try:
    url = f"{BASE_URL}?q={city}&appid={API_KEY}&units=metric"

    response = requests.get(url, timeout=10)

    response.raise_for_status()

    data = response.json()

    temperature_c = data["main"]["temp"]
    temperature_f = (temperature_c * 9/5) + 32
    humidity = data["main"]["humidity"]
    description = data["weather"][0]["description"]
    wind_speed = data["wind"]["speed"]
    city_name = data["name"]

    print("\nWeather Report")
    print("---------------------------")
    print(f"City : {city_name}")
    print(f"Temperature : {temperature_c} °C")
    print(f"Temperature : {temperature_f:.2f} °F")
    print(f"Humidity : {humidity}%")
    print(f"Condition : {description.title()}")
    print(f"Wind Speed : {wind_speed} m/s")

except requests.exceptions.HTTPError:
    print("Error: City not found or API key is invalid.")

except requests.exceptions.ConnectionError:
    print("Error: No internet connection.")

except requests.exceptions.Timeout:
    print("Error: Request timed out. Please try again.")

except Exception as e:
    print("Unexpected Error:", e)