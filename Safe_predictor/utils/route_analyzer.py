import requests
import numpy as np
from geopy.geocoders import Nominatim
from geopy.distance import geodesic
import time
import random

class RouteAnalyzer:
    def __init__(self):
        self.geolocator = Nominatim(user_agent="safedrive_app")
        # Note: In production, use actual API keys
        self.openroute_api_key = "YOUR_OPENROUTE_API_KEY"
        self.google_maps_api_key = "YOUR_GOOGLE_MAPS_API_KEY"
    
    def geocode_location(self, location_name):
        """Convert location name to coordinates"""
        try:
            location = self.geolocator.geocode(location_name)
            if location:
                return location.latitude, location.longitude
            else:
                # Fallback to predefined locations for demo
                fallback_locations = {
                    'coimbatore': (11.0168, 76.9558),
                    'erode': (11.3410, 77.7172),
                    'salem': (11.6643, 78.1460),
                    'chennai': (13.0827, 80.2707),
                    'madurai': (9.9252, 78.1198),
                    'trichy': (10.7905, 78.7047)
                }
                
                location_lower = location_name.lower()
                for key, coords in fallback_locations.items():
                    if key in location_lower:
                        return coords
                
                return None, None
        except Exception as e:
            print(f"Geocoding error: {e}")
            return None, None
    
    def get_routes(self, start_location, end_location, num_routes=3):
        """Get multiple routes between two locations"""
        
        # Geocode locations
        start_coords = self.geocode_location(start_location)
        end_coords = self.geocode_location(end_location)
        
        if not start_coords[0] or not end_coords[0]:
            return []
        
        routes = []
        
        # Generate sample routes (in production, use actual routing APIs)
        for i in range(num_routes):
            route = self._generate_sample_route(start_coords, end_coords, i)
            routes.append(route)
        
        return routes
    
    def _generate_sample_route(self, start_coords, end_coords, route_index):
        """Generate a sample route with realistic data"""
        
        # Calculate direct distance
        direct_distance = geodesic(start_coords, end_coords).kilometers
        
        # Add variation for different routes
        distance_multiplier = 1.0 + (route_index * 0.15)  # Each route is ~15% longer
        route_distance = direct_distance * distance_multiplier
        
        # Generate intermediate points for route visualization
        coordinates = self._generate_route_coordinates(start_coords, end_coords, route_index)
        
        # Calculate duration (assuming average speed of 50 km/h with variations)
        base_speed = 50 - (route_index * 5)  # Different routes have different speeds
        duration_minutes = (route_distance / base_speed) * 60
        
        # Calculate safety score based on route characteristics
        safety_score = self._calculate_route_safety_score(route_distance, route_index)
        
        return {
            'route_id': route_index + 1,
            'distance': route_distance,
            'duration': duration_minutes,
            'coordinates': coordinates,
            'safety_score': safety_score,
            'traffic_level': random.choice(['Low', 'Medium', 'High']),
            'road_types': self._get_route_road_types(route_index),
            'weather_impact': random.uniform(0.1, 0.8)
        }
    
    def _generate_route_coordinates(self, start_coords, end_coords, route_index):
        """Generate intermediate coordinates for route visualization"""
        
        coordinates = [start_coords]
        
        # Add intermediate points based on route variation
        lat_diff = end_coords[0] - start_coords[0]
        lon_diff = end_coords[1] - start_coords[1]
        
        # Create different path variations
        num_points = 5 + route_index * 2
        
        for i in range(1, num_points):
            progress = i / num_points
            
            # Add some deviation based on route index
            deviation = (route_index + 1) * 0.01 * np.sin(progress * np.pi)
            
            lat = start_coords[0] + (lat_diff * progress) + deviation
            lon = start_coords[1] + (lon_diff * progress) + deviation * 0.5
            
            coordinates.append((lat, lon))
        
        coordinates.append(end_coords)
        return coordinates
    
    def _calculate_route_safety_score(self, distance, route_index):
        """Calculate safety score for a route"""
        
        base_score = 0.8  # Start with high safety
        
        # Longer routes might be safer (highways vs city roads)
        if distance > 50:
            base_score += 0.1
        
        # Route variations (simulate different road conditions)
        route_safety_factors = [0.9, 0.7, 0.5]  # First route safest
        if route_index < len(route_safety_factors):
            base_score *= route_safety_factors[route_index]
        
        # Add some randomness
        base_score += random.uniform(-0.1, 0.1)
        
        return max(0.1, min(1.0, base_score))
    
    def _get_route_road_types(self, route_index):
        """Get road types for different routes"""
        
        road_type_combinations = [
            ['Highway', 'City Road'],
            ['City Road', 'Highway', 'Rural Road'],
            ['Rural Road', 'City Road']
        ]
        
        if route_index < len(road_type_combinations):
            return road_type_combinations[route_index]
        else:
            return ['City Road']
    
    def analyze_route_risks(self, route, weather_data=None, traffic_data=None):
        """Analyze risks for a specific route"""
        
        risks = {
            'weather_risk': 0.3,
            'traffic_risk': 0.4,
            'road_condition_risk': 0.2,
            'time_risk': 0.3,
            'overall_risk': 0.0
        }
        
        # Weather risk
        if weather_data:
            if weather_data.get('condition') == 'Rain':
                risks['weather_risk'] = 0.7
            elif weather_data.get('condition') == 'Fog':
                risks['weather_risk'] = 0.8
            elif weather_data.get('condition') == 'Snow':
                risks['weather_risk'] = 0.9
        
        # Traffic risk
        if traffic_data:
            traffic_level = traffic_data.get('level', 'Medium')
            traffic_risk_map = {'Low': 0.2, 'Medium': 0.5, 'High': 0.8}
            risks['traffic_risk'] = traffic_risk_map.get(traffic_level, 0.5)
        
        # Road condition risk (based on route characteristics)
        if 'Highway' in route.get('road_types', []):
            risks['road_condition_risk'] = 0.4
        elif 'Rural Road' in route.get('road_types', []):
            risks['road_condition_risk'] = 0.3
        else:
            risks['road_condition_risk'] = 0.5
        
        # Calculate overall risk
        risks['overall_risk'] = (
            risks['weather_risk'] * 0.3 +
            risks['traffic_risk'] * 0.3 +
            risks['road_condition_risk'] * 0.2 +
            risks['time_risk'] * 0.2
        )
        
        return risks
    
    def get_alternative_routes(self, start_location, end_location, avoid_high_risk=True):
        """Get alternative routes avoiding high-risk areas"""
        
        all_routes = self.get_routes(start_location, end_location, num_routes=5)
        
        if avoid_high_risk:
            # Filter out high-risk routes
            safe_routes = [route for route in all_routes if route['safety_score'] > 0.6]
            return safe_routes if safe_routes else all_routes[:2]  # Return at least 2 routes
        
        return all_routes
    
    def calculate_route_efficiency(self, route):
        """Calculate route efficiency score"""
        
        # Efficiency based on distance, duration, and safety
        distance_score = max(0, 1 - (route['distance'] / 100))  # Normalize by 100km
        duration_score = max(0, 1 - (route['duration'] / 120))  # Normalize by 2 hours
        safety_score = route['safety_score']
        
        efficiency = (distance_score * 0.3 + duration_score * 0.3 + safety_score * 0.4)
        
        return efficiency
    
    def get_route_recommendations(self, routes):
        """Get route recommendations based on various factors"""
        
        recommendations = []
        
        for route in routes:
            efficiency = self.calculate_route_efficiency(route)
            
            recommendation = {
                'route_id': route['route_id'],
                'efficiency_score': efficiency,
                'recommendation': self._generate_route_recommendation(route, efficiency),
                'pros': self._get_route_pros(route),
                'cons': self._get_route_cons(route)
            }
            
            recommendations.append(recommendation)
        
        # Sort by efficiency score
        recommendations.sort(key=lambda x: x['efficiency_score'], reverse=True)
        
        return recommendations
    
    def _generate_route_recommendation(self, route, efficiency):
        """Generate text recommendation for a route"""
        
        if efficiency > 0.8:
            return "Highly recommended - Best balance of safety, time, and distance"
        elif efficiency > 0.6:
            return "Good option - Reasonable trade-offs"
        elif efficiency > 0.4:
            return "Consider alternatives - Some concerns with this route"
        else:
            return "Not recommended - High risk or inefficient"
    
    def _get_route_pros(self, route):
        """Get pros for a route"""
        
        pros = []
        
        if route['safety_score'] > 0.7:
            pros.append("High safety score")
        
        if route['distance'] < 30:
            pros.append("Short distance")
        
        if route['duration'] < 45:
            pros.append("Quick travel time")
        
        if 'Highway' in route.get('road_types', []):
            pros.append("Highway route - faster speeds")
        
        return pros
    
    def _get_route_cons(self, route):
        """Get cons for a route"""
        
        cons = []
        
        if route['safety_score'] < 0.5:
            cons.append("Lower safety score")
        
        if route['distance'] > 50:
            cons.append("Long distance")
        
        if route['duration'] > 90:
            cons.append("Long travel time")
        
        if route.get('traffic_level') == 'High':
            cons.append("High traffic expected")
        
        return cons