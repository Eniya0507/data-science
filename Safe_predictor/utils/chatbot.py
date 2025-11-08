import random
import pandas as pd
from datetime import datetime

class SafeDriveChatbot:
    def __init__(self):
        self.responses = {
            'greeting': [
                "Hello! I'm your SafeDrive assistant. How can I help you stay safe on the roads?",
                "Hi there! Ask me about route safety, accident risks, or traffic conditions.",
                "Welcome to SafeDrive! I'm here to help you make safer driving decisions."
            ],
            'route_safety': [
                "I can help you find the safest route. Which locations are you traveling between?",
                "Route safety depends on weather, traffic, and road conditions. What's your destination?",
                "Let me analyze the safest path for your journey. Where are you headed?"
            ],
            'weather_risk': [
                "Weather significantly impacts driving safety. Current conditions show {weather} with {risk} risk level.",
                "In {weather} conditions, I recommend reducing speed and increasing following distance.",
                "Weather-related accidents increase by 70% in poor conditions. Drive carefully!"
            ],
            'traffic_advice': [
                "Heavy traffic increases accident risk. Consider alternative routes or different timing.",
                "Peak hours (7-9 AM, 5-7 PM) have higher accident rates. Plan accordingly.",
                "Real-time traffic data shows {traffic_level} congestion on your route."
            ],
            'general_safety': [
                "Always maintain a 3-second following distance in good weather, 6 seconds in poor weather.",
                "Check your route for construction zones and weather alerts before departing.",
                "Night driving increases accident risk by 3x. Use extra caution after sunset."
            ]
        }
        
        self.keywords = {
            'route': ['route', 'path', 'way', 'road', 'direction', 'travel'],
            'safety': ['safe', 'safety', 'secure', 'risk', 'danger', 'accident'],
            'weather': ['weather', 'rain', 'fog', 'snow', 'storm', 'clear'],
            'traffic': ['traffic', 'congestion', 'jam', 'busy', 'crowded'],
            'time': ['time', 'hour', 'morning', 'evening', 'night', 'day'],
            'location': ['coimbatore', 'erode', 'salem', 'chennai', 'madurai', 'highway', 'nh']
        }
    
    def get_response(self, user_input, data=None):
        """Generate response based on user input"""
        
        user_input_lower = user_input.lower()
        
        # Greeting detection
        if any(word in user_input_lower for word in ['hi', 'hello', 'hey', 'good morning', 'good evening']):
            return random.choice(self.responses['greeting'])
        
        # Route safety queries
        if self._contains_keywords(user_input_lower, 'route') and self._contains_keywords(user_input_lower, 'safety'):
            return self._handle_route_safety_query(user_input, data)
        
        # Weather-related queries
        if self._contains_keywords(user_input_lower, 'weather'):
            return self._handle_weather_query(user_input, data)
        
        # Traffic queries
        if self._contains_keywords(user_input_lower, 'traffic'):
            return self._handle_traffic_query(user_input, data)
        
        # Location-specific queries
        if self._contains_keywords(user_input_lower, 'location'):
            return self._handle_location_query(user_input, data)
        
        # General safety advice
        if self._contains_keywords(user_input_lower, 'safety'):
            return random.choice(self.responses['general_safety'])
        
        # Default response
        return self._get_default_response(user_input)
    
    def _contains_keywords(self, text, category):
        """Check if text contains keywords from a category"""
        return any(keyword in text for keyword in self.keywords[category])
    
    def _handle_route_safety_query(self, user_input, data):
        """Handle route safety specific queries"""
        
        # Extract locations if mentioned
        locations = self._extract_locations(user_input)
        
        if locations:
            if len(locations) >= 2:
                return f"For the route from {locations[0]} to {locations[1]}, I recommend checking current weather and traffic conditions. Highway routes are generally safer but may have higher speeds."
            else:
                return f"Routes around {locations[0]} vary in safety. Highway sections are typically safer than city roads. Would you like specific route recommendations?"
        
        return random.choice(self.responses['route_safety'])
    
    def _handle_weather_query(self, user_input, data):
        """Handle weather-related queries"""
        
        weather_conditions = ['rain', 'fog', 'snow', 'clear']
        mentioned_weather = None
        
        for condition in weather_conditions:
            if condition in user_input.lower():
                mentioned_weather = condition
                break
        
        if mentioned_weather:
            risk_levels = {'rain': 'medium to high', 'fog': 'high', 'snow': 'very high', 'clear': 'low'}
            risk = risk_levels.get(mentioned_weather, 'medium')
            
            return f"In {mentioned_weather} conditions, the accident risk is {risk}. Reduce speed by 20-30% and increase following distance. Use appropriate lights and avoid sudden maneuvers."
        
        return "Weather conditions significantly impact driving safety. Rain increases accident risk by 70%, fog by 200%. Always check weather before traveling."
    
    def _handle_traffic_query(self, user_input, data):
        """Handle traffic-related queries"""
        
        if 'heavy' in user_input.lower() or 'jam' in user_input.lower():
            return "Heavy traffic increases accident risk due to frequent stops and starts. Maintain extra distance, stay alert, and consider alternative routes or timing."
        
        return "Traffic congestion affects safety. Peak hours (7-9 AM, 5-7 PM) have 40% higher accident rates. Plan your journey to avoid rush hours when possible."
    
    def _handle_location_query(self, user_input, data):
        """Handle location-specific queries"""
        
        locations = self._extract_locations(user_input)
        
        if 'nh' in user_input.lower() or 'highway' in user_input.lower():
            return "Highway sections generally have better safety records but higher speeds. NH44 and NH47 are major routes with good maintenance but watch for weather conditions."
        
        if locations:
            location = locations[0]
            return f"For {location} area, I recommend avoiding peak hours and checking weather conditions. City roads have more intersections but lower speeds than highways."
        
        return "Different locations have varying risk profiles. Urban areas have more intersections, while highways have higher speeds. What specific location interests you?"
    
    def _extract_locations(self, text):
        """Extract location names from text"""
        
        locations = []
        location_keywords = ['coimbatore', 'erode', 'salem', 'chennai', 'madurai', 'trichy', 'kanyakumari']
        
        for location in location_keywords:
            if location in text.lower():
                locations.append(location.title())
        
        return locations
    
    def _get_default_response(self, user_input):
        """Generate default response for unrecognized queries"""
        
        default_responses = [
            "I can help you with route safety, weather conditions, traffic updates, and driving tips. What would you like to know?",
            "Ask me about specific routes, weather impacts on driving, or general safety advice.",
            "I'm here to help with driving safety questions. Try asking about routes, weather, or traffic conditions.",
            "For the best assistance, ask me about route planning, accident risks, or safety recommendations."
        ]
        
        return random.choice(default_responses)
    
    def get_safety_tip(self):
        """Get a random safety tip"""
        
        tips = [
            "🚗 Maintain a 3-second following distance in good weather, 6 seconds in poor conditions.",
            "🌧️ Reduce speed by 20% in wet conditions and 50% in heavy rain or fog.",
            "🌙 Night driving is 3x more dangerous - use high beams when appropriate and stay alert.",
            "📱 Avoid phone use while driving - it increases accident risk by 400%.",
            "⛽ Keep your fuel tank at least 1/4 full for emergency situations.",
            "🔧 Regular vehicle maintenance reduces breakdown risk by 70%.",
            "👀 Check mirrors every 5-8 seconds and scan ahead constantly.",
            "🛑 Come to complete stops at stop signs - rolling stops cause 30% more accidents."
        ]
        
        return random.choice(tips)
    
    def analyze_user_query(self, query, data):
        """Analyze user query and provide data-driven insights"""
        
        if data is None:
            return "I need access to accident data to provide specific insights."
        
        query_lower = query.lower()
        
        # Time-based analysis
        if 'morning' in query_lower:
            morning_accidents = len(data[data['time_of_day'] == 'Morning'])
            return f"Morning hours show {morning_accidents} accidents in our data. Generally safer than evening/night driving."
        
        if 'night' in query_lower:
            night_accidents = len(data[data['time_of_day'] == 'Night'])
            return f"Night driving shows {night_accidents} accidents - the highest risk period. Extra caution recommended."
        
        # Weather-based analysis
        if 'rain' in query_lower:
            rain_accidents = len(data[data['weather'] == 'Rain'])
            total_accidents = len(data)
            percentage = (rain_accidents / total_accidents) * 100
            return f"Rain-related accidents account for {percentage:.1f}% of total incidents. Reduce speed and increase following distance."
        
        return "I can provide insights about time of day, weather conditions, and route safety based on historical data."