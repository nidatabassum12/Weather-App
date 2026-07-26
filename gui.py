import tkinter as tk
import requests
from PIL import Image, ImageTk
from io import BytesIO
from datetime import datetime

API_KEY = "47db8366d859ef794200cebe48159112"

BASE_URL = "https://api.openweathermap.org/data/2.5/weather"
FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"

current_unit = "C"
current_weather = {}

def toggle_unit():

    global current_unit

    if current_weather == {}:
        return

    if current_unit == "C":
        current_unit = "F"
        toggle_button.config(text="Switch to °C")
    else:
        current_unit = "C"
        toggle_button.config(text="Switch to °F")

    update_weather()
def update_weather():

    if current_weather == {}:
        return

    if current_unit == "C":

        temperature = current_weather["temp_c"]
        unit = "°C"

    else:

        temperature = current_weather["temp_f"]
        unit = "°F"

    result = (
        f"City: {current_weather['city']}\n\n"
        f"Temperature: {temperature:.2f} {unit}\n"
        f"Humidity: {current_weather['humidity']}%\n"
        f"Condition: {current_weather['description']}\n"
        f"Wind Speed: {current_weather['wind']} m/s"
    )

    result_label.config(text=result)

def get_weather():

    global current_weather

    city = city_entry.get().strip()

    # Input Validation
    if city == "":
        result_label.config(text="Please enter a city name.")
        forecast_label.config(text="")
        hourly_label.config(text="")
        icon_label.config(image="")
        return

    try:

        # ==========================
        # Current Weather
        # ==========================

        url = f"{BASE_URL}?q={city}&appid={API_KEY}&units=metric"

        response = requests.get(url, timeout=10)
        response.raise_for_status()

        data = response.json()

        temperature_c = data["main"]["temp"]
        temperature_f = (temperature_c * 9 / 5) + 32
        humidity = data["main"]["humidity"]
        description = data["weather"][0]["description"]
        icon_code = data["weather"][0]["icon"]
        wind_speed = data["wind"]["speed"]
        city_name = data["name"]

        current_weather = {
            "city": city_name,
            "temp_c": temperature_c,
            "temp_f": temperature_f,
            "humidity": humidity,
            "description": description.title(),
            "wind": wind_speed
        }

        # ==========================
        # Weather Icon
        # ==========================

        icon_url = f"https://openweathermap.org/img/wn/{icon_code}@2x.png"

        icon_response = requests.get(icon_url, timeout=10)

        image = Image.open(BytesIO(icon_response.content))
        image = image.resize((80, 80))

        photo = ImageTk.PhotoImage(image)

        icon_label.config(image=photo)
        icon_label.image = photo

        # Show Current Weather
        update_weather()

        # ==========================
        # Forecast API
        # ==========================

        forecast_url = f"{FORECAST_URL}?q={city}&appid={API_KEY}&units=metric"

        forecast_response = requests.get(forecast_url, timeout=10)
        forecast_response.raise_for_status()

        forecast_data = forecast_response.json()

        # ==========================
        # Next 6 Hours
        # ==========================

        hourly_text = "🕒 Next 6 Hours\n"
        hourly_text += "-------------------------\n"

        for item in forecast_data["list"][1:3]:

            time = item["dt_txt"].split(" ")[1][:5]

            temp = item["main"]["temp"]

            if current_unit == "F":
                temp = (temp * 9 / 5) + 32
                unit = "°F"
            else:
                unit = "°C"

            desc = item["weather"][0]["description"].title()

            hourly_text += f"{time}   {temp:.1f}{unit}   {desc}\n"

        hourly_label.config(text=hourly_text)

        # ==========================
        # 5-Day Forecast
        # ==========================

        forecast_text = "🌤 5-Day Forecast\n"
        forecast_text += "-------------------------\n"

        days_added = []

        for item in forecast_data["list"]:
         
         today = datetime.now().strftime("%Y-%m-%d")

         date = item["dt_txt"].split(" ")[0]
         if date == today:
          continue

         if date not in days_added:

            temp = item["main"]["temp"]

            if current_unit == "F":
             temp = (temp * 9 / 5) + 32
             unit = "°F"
            else:
             unit = "°C"

            desc = item["weather"][0]["description"].title()

            forecast_text += f"{date}\n"
            forecast_text += f"{temp:.1f}{unit} - {desc}\n\n"

            days_added.append(date)

         if len(days_added) == 5:
          break

        forecast_label.config(text=forecast_text)

    except requests.exceptions.HTTPError:
        result_label.config(text="Error: City not found or API key is invalid.")
        forecast_label.config(text="")
        hourly_label.config(text="")
        icon_label.config(image="")
        icon_label.image = None

    except requests.exceptions.ConnectionError:
        result_label.config(text="Error: No internet connection.")
        forecast_label.config(text="")
        hourly_label.config(text="")
        icon_label.config(image="")
        icon_label.image = None
    except requests.exceptions.Timeout:
        result_label.config(text="Error: Request timed out.")
        forecast_label.config(text="")
        hourly_label.config(text="")
        icon_label.config(image="")
        icon_label.image = None

    except Exception as e:
        result_label.config(text=f"Unexpected Error:\n{e}")
        forecast_label.config(text="")
        hourly_label.config(text="")
        icon_label.config(image="")
        icon_label.image = None

window = tk.Tk()


window.title("Weather App")
window.geometry("1200x750")
window.configure(bg="white")

# ==========================
# Title
# ==========================

title = tk.Label(
    window,
    text="🌦 Weather App",
    font=("Segoe UI", 30, "bold"),
    bg="white",
    fg="#1E3A8A"
)
title.pack(pady=20)
# ==========================
# Frames
# ==========================

top_frame = tk.Frame(window, bg="white")
top_frame.pack(pady=10)

middle_frame = tk.Frame(window, bg="white")
middle_frame.pack(pady=20)
middle_frame.columnconfigure(0, weight=1)
middle_frame.columnconfigure(1, weight=1)

bottom_frame = tk.Frame(window, bg="white")
bottom_frame.pack(pady=20)
forecast_container = tk.Frame(bottom_frame, bg="white")
forecast_container.pack()

# ==========================
# City Input (Top Frame)
# ==========================

city_label = tk.Label(
    top_frame,
    text="Enter City",
    font=("Segoe UI", 15),
    bg="white"
)
city_label.grid(row=0, column=0, columnspan=2, pady=(0,10))

city_entry = tk.Entry(
    top_frame,
    width=35,
    font=("Segoe UI", 15)   
)
city_entry.grid(row=1, column=0, padx=10)

get_button = tk.Button(
    top_frame,
    text="Get Weather",
    font=("Segoe UI", 12, "bold"),
    bg="#4CAF50",
    fg="white",
    activebackground="#45A049",
    width=15,
    command=get_weather
)
get_button.grid(row=1, column=1, padx=10)

toggle_button = tk.Button(
    top_frame,
    text="Switch to °F",
    font=("Segoe UI", 12, "bold"),
    bg="#2196F3",
    fg="white",
    activebackground="#1976D2",
    width=15,
    command=toggle_unit
)
toggle_button.grid(row=2, column=0, columnspan=2, pady=15)


# Weather Icon (Left Side)

icon_label = tk.Label(
    middle_frame,
    bg="white"
)
icon_label.grid(row=0, column=0, padx=(80,20), sticky="e")

# Current Weather (Right Side)

result_label = tk.Label(
    middle_frame,
    text="",
    font=("Segoe UI",11),
    justify="left",
    anchor="w",
    bg="white"
)

result_label.grid(row=0, column=1, sticky="w", padx=(20,80))


# Left Side - Hourly Forecast

hourly_frame = tk.Frame(
    forecast_container,
    bg="#EAF4FF",
    bd=2,
    relief="groove",
    padx=20,
    pady=15
)

hourly_frame.grid(row=0, column=0, padx=20, pady=10)

hourly_label = tk.Label(
    hourly_frame,
    text="",
    font=("Segoe UI", 11),
    justify="left",
    bg="#EAF4FF"
)

hourly_label.pack()


# Right Side - 5-Day Forecast

forecast_frame = tk.Frame(
    forecast_container,
    bg="#F8F8F8",
    bd=2,
    relief="groove",
    padx=20,
    pady=15
)

forecast_frame.grid(row=0, column=1, padx=20, pady=10)

forecast_label = tk.Label(
    forecast_frame,
    text="",
    font=("Segoe UI", 11),
    justify="left",
    bg="#F8F8F8"
)

forecast_label.pack()

window.mainloop()