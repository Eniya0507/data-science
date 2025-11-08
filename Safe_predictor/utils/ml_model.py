import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report
import xgboost as xgb
import pickle
import os

class AccidentPredictor:
    def __init__(self, model_type='random_forest'):
        self.model_type = model_type
        self.model = None
        self.encoders = {}
        self.feature_columns = ['time_of_day', 'day_of_week', 'weather', 'traffic_volume', 'road_type']
        self.is_trained = False
        
    def _encode_features(self, data, fit=False):
        """Encode categorical features"""
        encoded_data = data.copy()
        
        for column in self.feature_columns:
            if fit:
                self.encoders[column] = LabelEncoder()
                encoded_data[column] = self.encoders[column].fit_transform(data[column])
            else:
                if column in self.encoders:
                    # Handle unseen categories
                    unique_values = set(data[column].unique())
                    known_values = set(self.encoders[column].classes_)
                    
                    if unique_values.issubset(known_values):
                        encoded_data[column] = self.encoders[column].transform(data[column])
                    else:
                        # Handle unseen categories by mapping to most frequent class
                        encoded_data[column] = data[column].map(
                            dict(zip(self.encoders[column].classes_, 
                                   self.encoders[column].transform(self.encoders[column].classes_)))
                        ).fillna(0)
        
        return encoded_data
    
    def train(self, data):
        """Train the accident prediction model"""
        
        # Prepare features and target
        X = data[self.feature_columns].copy()
        y = data['risk_level'].copy()
        
        # Encode features
        X_encoded = self._encode_features(X, fit=True)
        
        # Encode target
        self.target_encoder = LabelEncoder()
        y_encoded = self.target_encoder.fit_transform(y)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X_encoded, y_encoded, test_size=0.2, random_state=42
        )
        
        # Initialize model based on type
        if self.model_type == 'random_forest':
            self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        elif self.model_type == 'logistic_regression':
            self.model = LogisticRegression(random_state=42)
        elif self.model_type == 'xgboost':
            self.model = xgb.XGBClassifier(random_state=42)
        
        # Train model
        self.model.fit(X_train, y_train)
        
        # Evaluate model
        y_pred = self.model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"Model trained with accuracy: {accuracy:.3f}")
        self.is_trained = True
        
        return accuracy
    
    def predict(self, input_data):
        """Predict accident risk for given input"""
        
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        # Convert single input to DataFrame
        if isinstance(input_data, dict):
            input_df = pd.DataFrame([input_data])
        else:
            input_df = input_data.copy()
        
        # Encode features
        X_encoded = self._encode_features(input_df[self.feature_columns], fit=False)
        
        # Get prediction probabilities
        probabilities = self.model.predict_proba(X_encoded)
        
        # Get risk score (probability of high risk)
        risk_scores = probabilities[:, -1]  # Assuming 'High' is the last class
        
        # Get predicted class
        predictions = self.model.predict(X_encoded)
        risk_levels = self.target_encoder.inverse_transform(predictions)
        
        if len(risk_scores) == 1:
            return float(risk_scores[0]), risk_levels[0]
        else:
            return risk_scores, risk_levels
    
    def get_feature_importance(self):
        """Get feature importance from the trained model"""
        
        if not self.is_trained:
            raise ValueError("Model must be trained before getting feature importance")
        
        if hasattr(self.model, 'feature_importances_'):
            importance_df = pd.DataFrame({
                'feature': self.feature_columns,
                'importance': self.model.feature_importances_
            }).sort_values('importance', ascending=False)
            
            return importance_df
        else:
            return None
    
    def save_model(self, filepath):
        """Save the trained model"""
        
        if not self.is_trained:
            raise ValueError("Model must be trained before saving")
        
        model_data = {
            'model': self.model,
            'encoders': self.encoders,
            'target_encoder': self.target_encoder,
            'feature_columns': self.feature_columns,
            'model_type': self.model_type
        }
        
        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)
    
    def load_model(self, filepath):
        """Load a trained model"""
        
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Model file not found: {filepath}")
        
        with open(filepath, 'rb') as f:
            model_data = pickle.load(f)
        
        self.model = model_data['model']
        self.encoders = model_data['encoders']
        self.target_encoder = model_data['target_encoder']
        self.feature_columns = model_data['feature_columns']
        self.model_type = model_data['model_type']
        self.is_trained = True

class RiskScoreCalculator:
    """Calculate risk scores based on various factors"""
    
    @staticmethod
    def calculate_weather_risk(weather_condition):
        """Calculate risk based on weather"""
        weather_risks = {
            'Clear': 0.1,
            'Rain': 0.6,
            'Fog': 0.8,
            'Snow': 0.9
        }
        return weather_risks.get(weather_condition, 0.5)
    
    @staticmethod
    def calculate_time_risk(hour):
        """Calculate risk based on hour of day"""
        # Higher risk during night hours and rush hours
        if 22 <= hour or hour <= 5:  # Night
            return 0.8
        elif 7 <= hour <= 9 or 17 <= hour <= 19:  # Rush hours
            return 0.6
        else:
            return 0.3
    
    @staticmethod
    def calculate_traffic_risk(traffic_volume):
        """Calculate risk based on traffic volume"""
        traffic_risks = {
            'Low': 0.2,
            'Medium': 0.5,
            'High': 0.8
        }
        return traffic_risks.get(traffic_volume, 0.5)
    
    @staticmethod
    def calculate_road_risk(road_type):
        """Calculate risk based on road type"""
        road_risks = {
            'Rural Road': 0.3,
            'City Road': 0.5,
            'Highway': 0.7
        }
        return road_risks.get(road_type, 0.5)
    
    @classmethod
    def calculate_combined_risk(cls, weather, hour, traffic_volume, road_type):
        """Calculate combined risk score"""
        
        weather_risk = cls.calculate_weather_risk(weather)
        time_risk = cls.calculate_time_risk(hour)
        traffic_risk = cls.calculate_traffic_risk(traffic_volume)
        road_risk = cls.calculate_road_risk(road_type)
        
        # Weighted combination
        combined_risk = (
            weather_risk * 0.3 +
            time_risk * 0.25 +
            traffic_risk * 0.25 +
            road_risk * 0.2
        )
        
        return min(1.0, max(0.0, combined_risk))