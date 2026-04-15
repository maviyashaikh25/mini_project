import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
import joblib
import os

print("Generating synthetic Indian weather dataset...")

# Create synthetic data to represent typical Indian climate
# Features: Temperature (C), Humidity (%), Pressure (hPa), Altitude (m)
num_samples = 5000
np.random.seed(42)

# Simulate seasonal data (Summer, Monsoon, Winter)
seasons = np.random.choice(['Summer', 'Monsoon', 'Winter'], size=num_samples, p=[0.3, 0.4, 0.3])

temp = []
humidity = []
pressure = []
altitude = np.random.normal(50, 10, num_samples) # Assume mostly flat land for this sensor
rain_tomorrow = []

for season in seasons:
    if season == 'Summer':
        t = np.random.normal(38, 5) # Hot
        h = np.random.normal(40, 15) # Dry-ish
        p = np.random.normal(1005, 5) # Lower pressure
        r = np.random.choice([0, 1], p=[0.9, 0.1])
    elif season == 'Monsoon':
        t = np.random.normal(28, 4) # Warmish
        h = np.random.normal(85, 10) # Very Humid
        p = np.random.normal(1000, 5) # Low pressure
        r = np.random.choice([0, 1], p=[0.2, 0.8]) # Very likely to rain
    else: # Winter
        t = np.random.normal(15, 6) # Cool
        h = np.random.normal(50, 15) # Moderate
        p = np.random.normal(1015, 5) # High pressure
        r = np.random.choice([0, 1], p=[0.95, 0.05])
        
    temp.append(t)
    humidity.append(h)
    pressure.append(p)
    rain_tomorrow.append(r)

df = pd.DataFrame({
    'Temperature': temp,
    'Humidity': humidity,
    'Pressure': pressure,
    'Altitude': altitude,
    'RainTomorrow': rain_tomorrow
})

# Add some noise/bounds
df['Temperature'] = df['Temperature'].clip(0, 50)
df['Humidity'] = df['Humidity'].clip(0, 100)

data_dir = os.path.dirname(os.path.abspath(__file__))
csv_path = os.path.join(data_dir, "indian_weather_data.csv")
df.to_csv(csv_path, index=False)
print(f"Dataset generated and saved to {csv_path}")

# --- ML Training ---
print("Training Random Forest Classifier on dataset...")

X = df[['Temperature', 'Humidity', 'Pressure', 'Altitude']]
y = df['RainTomorrow']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

clf = RandomForestClassifier(n_estimators=100, random_state=42)
clf.fit(X_train, y_train)

preds = clf.predict(X_test)
acc = accuracy_score(y_test, preds)
print(f"Model trained successfully. Accuracy: {acc*100:.2f}%")

# Save model
model_path = os.path.join(data_dir, "rain_model.pkl")
joblib.dump(clf, model_path)
print(f"Model saved to {model_path}")
