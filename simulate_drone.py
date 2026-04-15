import requests
import time
import random

API_URL = "http://localhost:8000/api/telemetry"

print("Starting Quadcopter Simulation...")
print(f"Sending telemetry data to {API_URL}")

battery = 100.0

try:
    while True:
        # Simulate realistic drone fluctuations
        # Assume it's a monsoon day in India based on ML setup
        temp = random.uniform(25.0, 32.0)
        humidity = random.uniform(80.0, 95.0) 
        pressure = random.uniform(995.0, 1005.0)
        altitude = random.uniform(48.0, 55.0)
        
        # Battery drains slowly over time
        battery -= random.uniform(0.1, 0.5)
        if battery < 0:
            battery = 0
            
        data = {
            "altitude": round(altitude, 2),
            "temperature": round(temp, 2),
            "humidity": round(humidity, 2),
            "pressure": round(pressure, 2),
            "battery": round(battery, 2)
        }
        
        try:
            response = requests.post(API_URL, json=data)
            if response.status_code == 200:
                result = response.json()
                print(f"Sent: Alt={data['altitude']}m | Temp={data['temperature']}C | "
                      f"Hum={data['humidity']}% | Pres={data['pressure']}hPa | Bat={data['battery']}%"
                      f" -> Prediction: {result.get('prediction')} ({result.get('rain_probability', 0)*100:.1f}%)")
            else:
                print(f"Failed to send data: HTTP {response.status_code} - {response.text}")
        except requests.exceptions.ConnectionError:
            print("Failed to connect to backend API. Is the server running?")
        
        # Wait before sending next telemetry ping
        time.sleep(2)
        
except KeyboardInterrupt:
    print("\nSimulation stopped.")
