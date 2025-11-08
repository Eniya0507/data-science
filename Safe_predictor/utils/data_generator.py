import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

def generate_sample_data(n_samples=5000):
    """Generate synthetic accident data for training and analysis"""
    
    np.random.seed(42)
    random.seed(42)
    
    # Define categories
    times_of_day = ['Morning', 'Noon', 'Evening', 'Night']
    days_of_week = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    weather_conditions = ['Clear', 'Rain', 'Fog', 'Snow']
    traffic_volumes = ['Low', 'Medium', 'High']
    road_types = ['Highway', 'City Road', 'Rural Road']
    
    # Generate data
    data = []
    
    for i in range(n_samples):
        # Random location around Tamil Nadu
        lat = np.random.uniform(8.0, 13.5)
        lon = np.random.uniform(76.0, 80.5)
        
        # Random categorical features
        time_of_day = np.random.choice(times_of_day)
        day_of_week = np.random.choice(days_of_week)
        weather = np.random.choice(weather_conditions)
        traffic_volume = np.random.choice(traffic_volumes)
        road_type = np.random.choice(road_types)
        
        # Generate hour based on time_of_day
        if time_of_day == 'Morning':
            hour = np.random.randint(6, 12)
        elif time_of_day == 'Noon':
            hour = np.random.randint(12, 17)
        elif time_of_day == 'Evening':
            hour = np.random.randint(17, 21)
        else:  # Night
            hour = np.random.choice([21, 22, 23, 0, 1, 2, 3, 4, 5])
        
        # Calculate risk score based on features
        risk_score = calculate_risk_score(time_of_day, day_of_week, weather, traffic_volume, road_type)
        
        # Determine risk level
        if risk_score < 0.3:
            risk_level = 'Low'
        elif risk_score < 0.7:
            risk_level = 'Medium'
        else:
            risk_level = 'High'
        
        # Generate random date within last year
        date = datetime.now() - timedelta(days=np.random.randint(0, 365))
        
        data.append({
            'latitude': lat,
            'longitude': lon,
            'time_of_day': time_of_day,
            'day_of_week': day_of_week,
            'weather': weather,
            'traffic_volume': traffic_volume,
            'road_type': road_type,
            'hour': hour,
            'date': date,
            'risk_score': risk_score,
            'risk_level': risk_level,
            'accident_occurred': 1 if risk_score > 0.5 else 0
        })
    
    return pd.DataFrame(data)

def calculate_risk_score(time_of_day, day_of_week, weather, traffic_volume, road_type):
    """Calculate risk score based on input features"""
    
    score = 0.0
    
    # Time of day weights
    time_weights = {'Morning': 0.2, 'Noon': 0.1, 'Evening': 0.3, 'Night': 0.4}
    score += time_weights[time_of_day]
    
    # Day of week weights (weekends slightly higher)
    day_weights = {
        'Monday': 0.15, 'Tuesday': 0.1, 'Wednesday': 0.1, 'Thursday': 0.1,
        'Friday': 0.2, 'Saturday': 0.25, 'Sunday': 0.2
    }
    score += day_weights[day_of_week]
    
    # Weather weights
    weather_weights = {'Clear': 0.0, 'Rain': 0.3, 'Fog': 0.4, 'Snow': 0.5}
    score += weather_weights[weather]
    
    # Traffic volume weights
    traffic_weights = {'Low': 0.0, 'Medium': 0.1, 'High': 0.2}
    score += traffic_weights[traffic_volume]
    
    # Road type weights
    road_weights = {'Rural Road': 0.1, 'City Road': 0.2, 'Highway': 0.3}
    score += road_weights[road_type]
    
    # Add some randomness
    score += np.random.normal(0, 0.1)
    
    # Ensure score is between 0 and 1
    return max(0, min(1, score))

def get_accident_hotspots():
    """Return predefined accident hotspot locations"""
    
    hotspots = [
        {'name': 'NH44 - Coimbatore', 'lat': 11.0168, 'lon': 76.9558, 'accidents': 45},
        {'name': 'Salem-Bangalore Highway', 'lat': 11.6643, 'lon': 78.1460, 'accidents': 38},
        {'name': 'Chennai-Trichy Highway', 'lat': 13.0827, 'lon': 80.2707, 'accidents': 52},
        {'name': 'Madurai Ring Road', 'lat': 9.9252, 'lon': 78.1198, 'accidents': 29},
        {'name': 'Tirunelveli-Kanyakumari Road', 'lat': 8.7139, 'lon': 77.7567, 'accidents': 23}
    ]
    
    return hotspots