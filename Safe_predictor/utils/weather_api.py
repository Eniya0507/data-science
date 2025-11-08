import requests
import json
from datetime import datetime
import random

class WeatherAPI:
    def __init__(self, api_key=None):
        # In production, use actual OpenWeatherMap API key
        self.api_key = api_key or "YOUR_OPENWEATHERMAP_API_KEY"
        self.base_url = "http://api.openweathermap.org/data/2.5/weather"
        
    def get_weather(self, city):
        """Get current weather data for a city"""
        
        # For demo purposes, return simulated weather data
        # In production, uncomment the API call below
        
        """
        try:
            params = {
                'q': city,
                'appid': self.api_key,
                'units': 'metric'
            }
            
            response = requests.get(self.base_url, params=params)
            
            if response.status_code == 200:
                data = response.json()
                return self._parse_weather_data(data)
            else:
                return self._get_fallback_weather(city)
                
        except Exception as e:
            print(f"Weather API error: {e}")
            return self._get_fallback_weather(city)
        """
        
        return self._get_fallback_weather(city)
    
    def _parse_weather_data(self, data):
        """Parse weather data from API response"""
        
        return {
            'city': data['name'],
            'temp': round(data['main']['temp']),
            'feels_like': round(data['main']['feels_like']),
            'humidity': data['main']['humidity'],
            'pressure': data['main']['pressure'],
            'condition': data['weather'][0]['main'],
            'description': data['weather'][0]['description'],
            'wind_speed': data['wind']['speed'],
            'visibility': data.get('visibility', 10000) / 1000,  # Convert to km
            'timestamp': datetime.now()
        }
    
    def _get_fallback_weather(self, city):
        """Get simulated weather data for demo purposes"""
        
        # Simulate realistic weather conditions
        conditions = ['Clear', 'Rain', 'Fog', 'Clouds']
        condition = random.choice(conditions)
        
        # Temperature based on condition
        if condition == 'Clear':
            temp = random.randint(25, 35)
        elif condition == 'Rain':
            temp = random.randint(20, 28)
        elif condition == 'Fog':
            temp = random.randint(15, 25)
        else:  # Clouds
            temp = random.randint(22, 30)
        
        return {
            'city': city,
            'temp': temp,
            'feels_like': temp + random.randint(-2, 3),
            'humidity': random.randint(40, 90),
            'pressure': random.randint(1000, 1020),
            'condition': condition,
            'description': self._get_weather_description(condition),
            'wind_speed': random.uniform(2, 15),
            'visibility': random.uniform(5, 15) if condition != 'Fog' else random.uniform(1, 5),
            'timestamp': datetime.now()
        }
    
    def _get_weather_description(self, condition):
        """Get weather description based on condition"""
        
        descriptions = {
            'Clear': 'clear sky',
            'Rain': 'moderate rain',
            'Fog': 'fog',
            'Clouds': 'scattered clouds',
            'Snow': 'light snow'
        }
        
        return descriptions.get(condition, 'unknown')
    
    def get_weather_forecast(self, city, days=5):
        """Get weather forecast for multiple days"""
        
        forecast = []
        
        for i in range(days):
            day_weather = self._get_fallback_weather(city)
            day_weather['date'] = datetime.now().strftime('%Y-%m-%d')
            day_weather['day'] = i + 1
            forecast.append(day_weather)
        
        return forecast
    
    def get_weather_risk_score(self, weather_data):
        """Calculate risk score based on weather conditions"""
        
        condition = weather_data.get('condition', 'Clear')
        visibility = weather_data.get('visibility', 10)
        wind_speed = weather_data.get('wind_speed', 5)
        
        risk_score = 0.0
        
        # Base risk by condition
        condition_risks = {
            'Clear': 0.1,
            'Clouds': 0.2,
            'Rain': 0.6,
            'Fog': 0.8,
            'Snow': 0.9,
            'Thunderstorm': 0.95
        }
        
        risk_score += condition_risks.get(condition, 0.3)
        
        # Visibility impact
        if visibility < 2:
            risk_score += 0.3
        elif visibility < 5:
            risk_score += 0.2
        elif visibility < 10:
            risk_score += 0.1
        
        # Wind speed impact
        if wind_speed > 20:
            risk_score += 0.2
        elif wind_speed > 15:
            risk_score += 0.1
        
        return min(1.0, risk_score)
    
    def get_weather_alerts(self, weather_data):
        """Get weather-based driving alerts"""
        
        alerts = []
        
        condition = weather_data.get('condition', 'Clear')
        visibility = weather_data.get('visibility', 10)
        wind_speed = weather_data.get('wind_speed', 5)
        
        if condition == 'Rain':
            alerts.append({
                'level': 'warning',
                'message': 'Rainy conditions - Reduce speed and increase following distance',
                'icon': '🌧️'
            })
        
        if condition == 'Fog':
            alerts.append({
                'level': 'danger',
                'message': 'Foggy conditions - Use fog lights and drive slowly',
                'icon': '🌫️'
            })
        
        if visibility < 5:
            alerts.append({
                'level': 'danger',
                'message': f'Low visibility ({visibility:.1f}km) - Exercise extreme caution',
                'icon': '⚠️'
            })
        
        if wind_speed > 15:
            alerts.append({
                'level': 'warning',
                'message': f'High winds ({wind_speed:.1f} km/h) - Be aware of crosswinds',
                'icon': '💨'
            })
        
        if not alerts:
            alerts.append({
                'level': 'info',
                'message': 'Good weather conditions for driving',
                'icon': '☀️'
            })
        
        return alerts
    
    def get_hourly_weather_impact(self, city, hours=24):
        """Get hourly weather impact on driving conditions"""
        
        hourly_data = []
        
        for hour in range(hours):
            weather = self._get_fallback_weather(city)
            risk_score = self.get_weather_risk_score(weather)
            
            hourly_data.append({
                'hour': hour,
                'condition': weather['condition'],
                'temp': weather['temp'],
                'risk_score': risk_score,
                'driving_advice': self._get_driving_advice(risk_score)
            })
        
        return hourly_data
    
    def _get_driving_advice(self, risk_score):
        """Get driving advice based on risk score"""
        
        if risk_score < 0.3:
            return "Good conditions for driving"
        elif risk_score < 0.6:
            return "Drive with caution"
        elif risk_score < 0.8:
            return "Consider delaying travel if possible"
        else:
            return "Avoid driving unless absolutely necessary"
    
    def get_weather_statistics(self, city, days=30):
        """Get weather statistics for route planning"""
        
        # Simulate historical weather data
        conditions_count = {
            'Clear': random.randint(15, 20),
            'Clouds': random.randint(5, 10),
            'Rain': random.randint(3, 8),
            'Fog': random.randint(1, 4)
        }
        
        total_days = sum(conditions_count.values())
        
        statistics = {
            'total_days': total_days,
            'conditions_distribution': conditions_count,
            'average_risk_score': random.uniform(0.2, 0.4),
            'high_risk_days': random.randint(2, 6),
            'best_travel_hours': ['10:00-12:00', '14:00-16:00'],
            'worst_travel_hours': ['06:00-08:00', '18:00-20:00']
        }
        
        return statistics