import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import folium
from streamlit_folium import st_folium
import requests
from datetime import datetime, timedelta
import pickle
import os
from utils.data_generator import generate_sample_data
from utils.ml_model import AccidentPredictor
from utils.route_analyzer import RouteAnalyzer
from utils.weather_api import WeatherAPI
from utils.report_generator import ReportGenerator
from utils.chatbot import SafeDriveChatbot

# Page configuration
st.set_page_config(
    page_title="SafeDrive 🚗 - Road Accident Risk Predictor",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        margin-bottom: 2rem;
        background: linear-gradient(90deg, #FF6B6B, #4ECDC4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .risk-card {
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
        text-align: center;
        font-weight: bold;
    }
    .low-risk { background-color: #d4edda; color: #155724; }
    .medium-risk { background-color: #fff3cd; color: #856404; }
    .high-risk { background-color: #f8d7da; color: #721c24; }
    .metric-card {
        background: white;
        padding: 1rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'model' not in st.session_state:
    st.session_state.model = None
if 'data' not in st.session_state:
    st.session_state.data = None
if 'weather_api' not in st.session_state:
    st.session_state.weather_api = WeatherAPI()
if 'route_analyzer' not in st.session_state:
    st.session_state.route_analyzer = RouteAnalyzer()
if 'chatbot' not in st.session_state:
    st.session_state.chatbot = SafeDriveChatbot()

def main():
    # Header
    st.markdown('<h1 class="main-header">SafeDrive 🚗 - Road Accident Risk Predictor & Route Analyzer</h1>', unsafe_allow_html=True)
    st.markdown("### Predict accident risks and find safer routes with real-time data analysis")
    
    # Sidebar
    with st.sidebar:
        st.header("🚗 SafeDrive Controls")
        
        # Theme toggle
        theme = st.selectbox("🎨 Theme", ["Light", "Dark"])
        
        # Navigation
        page = st.selectbox("📍 Navigate", [
            "🧠 Accident Risk Predictor",
            "🗺️ Route Safety Analyzer", 
            "📊 Dashboard Insights",
            "💬 Chatbot Assistant",
            "📄 Generate Report"
        ])
        
        # Weather info
        st.subheader("🌦️ Current Weather")
        city = st.text_input("City", "Coimbatore")
        if city:
            weather_data = st.session_state.weather_api.get_weather(city)
            if weather_data:
                st.metric("Temperature", f"{weather_data['temp']}°C")
                st.metric("Condition", weather_data['condition'])
                st.metric("Humidity", f"{weather_data['humidity']}%")
    
    # Load or generate data
    if st.session_state.data is None:
        with st.spinner("Loading accident data..."):
            st.session_state.data = generate_sample_data()
    
    # Initialize model
    if st.session_state.model is None:
        with st.spinner("Training ML model..."):
            st.session_state.model = AccidentPredictor()
            st.session_state.model.train(st.session_state.data)
    
    # Page routing
    if page == "🧠 Accident Risk Predictor":
        accident_predictor_page()
    elif page == "🗺️ Route Safety Analyzer":
        route_analyzer_page()
    elif page == "📊 Dashboard Insights":
        dashboard_insights_page()
    elif page == "💬 Chatbot Assistant":
        chatbot_page()
    elif page == "📄 Generate Report":
        report_generator_page()

def accident_predictor_page():
    st.header("🧠 Accident Risk Prediction")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("Input Parameters")
        
        time_of_day = st.selectbox("⏰ Time of Day", ["Morning", "Noon", "Evening", "Night"])
        day_of_week = st.selectbox("📅 Day of Week", ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"])
        weather = st.selectbox("🌤️ Weather", ["Clear", "Rain", "Fog", "Snow"])
        traffic_volume = st.selectbox("🚦 Traffic Volume", ["Low", "Medium", "High"])
        road_type = st.selectbox("🛣️ Road Type", ["Highway", "City Road", "Rural Road"])
        
        if st.button("🔮 Predict Risk", type="primary"):
            # Prepare input data
            input_data = {
                'time_of_day': time_of_day,
                'day_of_week': day_of_week,
                'weather': weather,
                'traffic_volume': traffic_volume,
                'road_type': road_type
            }
            
            # Make prediction
            risk_score, risk_level = st.session_state.model.predict(input_data)
            
            # Store in session state
            st.session_state.prediction_result = {
                'risk_score': risk_score,
                'risk_level': risk_level
            }
    
    with col2:
        st.subheader("Prediction Result")
        
        if hasattr(st.session_state, 'prediction_result'):
            result = st.session_state.prediction_result
            risk_score = result['risk_score']
            risk_level = result['risk_level']
            
            # Risk card
            if risk_level == "Low":
                card_class = "low-risk"
                emoji = "🟢"
            elif risk_level == "Medium":
                card_class = "medium-risk"
                emoji = "🟡"
            else:
                card_class = "high-risk"
                emoji = "🔴"
            
            st.markdown(f"""
            <div class="risk-card {card_class}">
                <h2>{emoji} {risk_level} Risk</h2>
                <h3>Risk Score: {risk_score:.2f}</h3>
            </div>
            """, unsafe_allow_html=True)
            
            # Risk gauge
            fig = go.Figure(go.Indicator(
                mode = "gauge+number",
                value = risk_score * 100,
                domain = {'x': [0, 1], 'y': [0, 1]},
                title = {'text': "Risk Percentage"},
                gauge = {
                    'axis': {'range': [None, 100]},
                    'bar': {'color': "darkblue"},
                    'steps': [
                        {'range': [0, 30], 'color': "lightgreen"},
                        {'range': [30, 70], 'color': "yellow"},
                        {'range': [70, 100], 'color': "red"}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': 90
                    }
                }
            ))
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True)

def route_analyzer_page():
    st.header("🗺️ Route Safety Analyzer")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.subheader("Route Input")
        start_location = st.text_input("📍 Start Location", "Coimbatore")
        end_location = st.text_input("🎯 Destination", "Erode")
        
        if st.button("🔍 Analyze Routes", type="primary"):
            with st.spinner("Analyzing routes..."):
                routes = st.session_state.route_analyzer.get_routes(start_location, end_location)
                st.session_state.routes = routes
        
        # Route comparison table
        if hasattr(st.session_state, 'routes') and st.session_state.routes:
            st.subheader("📊 Route Comparison")
            
            route_data = []
            for i, route in enumerate(st.session_state.routes):
                safety_level = "🟢 Low Risk" if route['safety_score'] > 0.7 else "🟡 Medium Risk" if route['safety_score'] > 0.4 else "🔴 High Risk"
                route_data.append({
                    "Route": f"Route {i+1}",
                    "Distance": f"{route['distance']:.1f} km",
                    "Duration": f"{route['duration']:.0f} mins",
                    "Safety Level": safety_level,
                    "Safety Score": f"{route['safety_score']:.2f}"
                })
            
            df_routes = pd.DataFrame(route_data)
            st.dataframe(df_routes, use_container_width=True)
    
    with col2:
        st.subheader("🗺️ Route Visualization")
        
        if hasattr(st.session_state, 'routes') and st.session_state.routes:
            # Create map
            m = folium.Map(location=[11.0168, 76.9558], zoom_start=10)
            
            colors = ['green', 'orange', 'red']
            for i, route in enumerate(st.session_state.routes):
                color = colors[min(i, len(colors)-1)]
                
                # Add route polyline
                folium.PolyLine(
                    route['coordinates'],
                    color=color,
                    weight=5,
                    opacity=0.8,
                    popup=f"Route {i+1}: Safety Score {route['safety_score']:.2f}"
                ).add_to(m)
                
                # Add markers
                folium.Marker(
                    route['coordinates'][0],
                    popup="Start",
                    icon=folium.Icon(color='blue', icon='play')
                ).add_to(m)
                
                folium.Marker(
                    route['coordinates'][-1],
                    popup="End",
                    icon=folium.Icon(color='red', icon='stop')
                ).add_to(m)
            
            # Add accident hotspots
            hotspots = st.session_state.data.groupby(['latitude', 'longitude']).size().reset_index(name='accident_count')
            for _, hotspot in hotspots.head(10).iterrows():
                folium.CircleMarker(
                    [hotspot['latitude'], hotspot['longitude']],
                    radius=hotspot['accident_count'] * 2,
                    popup=f"Accidents: {hotspot['accident_count']}",
                    color='red',
                    fill=True,
                    fillOpacity=0.6
                ).add_to(m)
            
            st_folium(m, width=700, height=500)
        else:
            st.info("Enter start and destination locations to analyze routes")

def dashboard_insights_page():
    st.header("📊 Dashboard Insights")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_accidents = len(st.session_state.data)
        st.metric("Total Accidents", total_accidents)
    
    with col2:
        high_risk_count = len(st.session_state.data[st.session_state.data['risk_level'] == 'High'])
        st.metric("High Risk Areas", high_risk_count)
    
    with col3:
        avg_risk = st.session_state.data['risk_score'].mean()
        st.metric("Average Risk Score", f"{avg_risk:.2f}")
    
    with col4:
        weather_accidents = len(st.session_state.data[st.session_state.data['weather'] != 'Clear'])
        st.metric("Weather-Related", weather_accidents)
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        # Accidents by hour
        hourly_data = st.session_state.data.groupby('hour').size().reset_index(name='accidents')
        fig1 = px.bar(hourly_data, x='hour', y='accidents', 
                     title="Accidents by Hour of Day",
                     color='accidents',
                     color_continuous_scale='Reds')
        st.plotly_chart(fig1, use_container_width=True)
        
        # Accidents by weather
        weather_data = st.session_state.data.groupby('weather').size().reset_index(name='accidents')
        fig3 = px.pie(weather_data, values='accidents', names='weather',
                     title="Accidents by Weather Type")
        st.plotly_chart(fig3, use_container_width=True)
    
    with col2:
        # Accidents by day of week
        daily_data = st.session_state.data.groupby('day_of_week').size().reset_index(name='accidents')
        fig2 = px.line(daily_data, x='day_of_week', y='accidents',
                      title="Accidents by Day of Week",
                      markers=True)
        st.plotly_chart(fig2, use_container_width=True)
        
        # Risk level distribution
        risk_data = st.session_state.data.groupby('risk_level').size().reset_index(name='count')
        fig4 = px.bar(risk_data, x='risk_level', y='count',
                     title="Risk Level Distribution",
                     color='risk_level',
                     color_discrete_map={'Low': 'green', 'Medium': 'orange', 'High': 'red'})
        st.plotly_chart(fig4, use_container_width=True)
    
    # Heatmap
    st.subheader("🔥 Accident Hotspots Heatmap")
    
    # Create heatmap data
    heatmap_data = st.session_state.data.groupby(['latitude', 'longitude']).size().reset_index(name='intensity')
    
    m = folium.Map(location=[11.0168, 76.9558], zoom_start=8)
    
    # Add heatmap
    from folium.plugins import HeatMap
    heat_data = [[row['latitude'], row['longitude'], row['intensity']] for _, row in heatmap_data.iterrows()]
    HeatMap(heat_data).add_to(m)
    
    st_folium(m, width=700, height=400)

def chatbot_page():
    st.header("💬 SafeDrive Assistant")
    
    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": "Hi! I'm your SafeDrive assistant. Ask me about route safety, accident risks, or traffic conditions!"}
        ]
    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Chat input
    if prompt := st.chat_input("Ask about route safety..."):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Generate response
        with st.chat_message("assistant"):
            response = st.session_state.chatbot.get_response(prompt, st.session_state.data)
            st.markdown(response)
            st.session_state.messages.append({"role": "assistant", "content": response})

def report_generator_page():
    st.header("📄 Weekly Accident Risk Report")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("Report Configuration")
        
        report_type = st.selectbox("Report Type", ["Weekly Summary", "Route Analysis", "Risk Assessment"])
        date_range = st.date_input("Report Period", value=[datetime.now() - timedelta(days=7), datetime.now()])
        include_charts = st.checkbox("Include Charts", True)
        include_recommendations = st.checkbox("Include Safety Recommendations", True)
        
        if st.button("📊 Generate Report", type="primary"):
            with st.spinner("Generating report..."):
                report_gen = ReportGenerator()
                pdf_path = report_gen.generate_report(
                    st.session_state.data,
                    report_type,
                    date_range,
                    include_charts,
                    include_recommendations
                )
                
                st.success("Report generated successfully!")
                
                # Download button
                with open(pdf_path, "rb") as pdf_file:
                    st.download_button(
                        label="📥 Download PDF Report",
                        data=pdf_file.read(),
                        file_name=f"SafeDrive_Report_{datetime.now().strftime('%Y%m%d')}.pdf",
                        mime="application/pdf"
                    )
    
    with col2:
        st.subheader("Report Preview")
        
        # Show sample report content
        st.markdown("""
        ### 📋 Report Contents:
        
        **1. Executive Summary**
        - Total accidents analyzed
        - Risk level distribution
        - Key findings
        
        **2. Route Analysis**
        - Top 5 risky routes
        - Safest alternative routes
        - Distance vs safety comparison
        
        **3. Weather Impact**
        - Weather-related accidents
        - Seasonal patterns
        - Risk by weather condition
        
        **4. Time-based Analysis**
        - Peak accident hours
        - Day of week patterns
        - Monthly trends
        
        **5. Safety Recommendations**
        - Route suggestions
        - Best travel times
        - Weather precautions
        """)

if __name__ == "__main__":
    main()