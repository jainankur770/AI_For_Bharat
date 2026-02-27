"""
Streamlit UI for Smart Farming Advisor
"""
import streamlit as st
import requests
import json
from datetime import date, datetime
from typing import Dict, Any

# Page configuration
st.set_page_config(
    page_title="Smart Farming Advisor",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Constants
INDIAN_STATES = [
    "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh",
    "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jharkhand", "Karnataka",
    "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", "Mizoram",
    "Nagaland", "Odisha", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu",
    "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal"
]

INDIAN_CROPS = [
    "Rice", "Wheat", "Cotton", "Sugarcane", "Maize", "Jowar", "Bajra",
    "Ragi", "Barley", "Gram", "Tur", "Moong", "Urad", "Groundnut",
    "Soybean", "Sunflower", "Mustard", "Potato", "Onion", "Tomato"
]

INDIAN_SEASONS = ["Kharif", "Rabi", "Zaid"]

# API endpoint (from environment or default)
import os
API_ENDPOINT = os.environ.get('API_ENDPOINT', 'http://localhost:3000/analyze')


def initialize_session_state():
    """Initialize session state variables"""
    if 'step' not in st.session_state:
        st.session_state.step = 1
    if 'farmer_data' not in st.session_state:
        st.session_state.farmer_data = {}
    if 'analysis_result' not in st.session_state:
        st.session_state.analysis_result = None


def step_1_location():
    """Step 1: Location selection"""
    st.title("🌾 Smart Farming Advisor")
    st.markdown("### Welcome! Let's help you plan your crop 🙏")
    
    st.markdown("#### Step 1: Your Location")
    
    col1, col2 = st.columns(2)
    
    with col1:
        state = st.selectbox(
            "Which state are you farming in?",
            options=INDIAN_STATES,
            key="state"
        )
    
    with col2:
        district = st.text_input(
            "Which district?",
            key="district",
            placeholder="e.g., Pune"
        )
    
    village = st.text_input(
        "Village (optional)",
        key="village",
        placeholder="e.g., Baramati"
    )
    
    if st.button("Next →", type="primary", disabled=not (state and district)):
        st.session_state.farmer_data['location'] = {
            'state': state,
            'district': district,
            'village': village if village else None
        }
        st.session_state.step = 2
        st.rerun()


def step_2_crop():
    """Step 2: Crop selection"""
    st.title("🌾 Smart Farming Advisor")
    st.markdown("### Step 2: Crop Information")
    
    col1, col2 = st.columns(2)
    
    with col1:
        crop_type = st.selectbox(
            "What crop are you planning to grow?",
            options=INDIAN_CROPS,
            key="crop_type"
        )
    
    with col2:
        planting_date = st.date_input(
            "When do you plan to plant?",
            value=date.today(),
            min_value=date.today(),
            max_value=date(date.today().year + 1, 12, 31),
            key="planting_date"
        )
    
    col3, col4 = st.columns(2)
    
    with col3:
        land_area = st.number_input(
            "What is your land area?",
            min_value=0.1,
            max_value=1000.0,
            value=2.0,
            step=0.5,
            key="land_area"
        )
    
    with col4:
        land_area_unit = st.selectbox(
            "Unit",
            options=["hectares", "acres"],
            key="land_area_unit"
        )
    
    col_back, col_next = st.columns([1, 1])
    
    with col_back:
        if st.button("← Back"):
            st.session_state.step = 1
            st.rerun()
    
    with col_next:
        if st.button("Next →", type="primary"):
            st.session_state.farmer_data['crop_type'] = crop_type
            st.session_state.farmer_data['planting_date'] = planting_date.isoformat()
            st.session_state.farmer_data['land_area'] = land_area
            st.session_state.farmer_data['land_area_unit'] = land_area_unit
            st.session_state.step = 3
            st.rerun()


def step_3_soil():
    """Step 3: Soil information"""
    st.title("🌾 Smart Farming Advisor")
    st.markdown("### Step 3: Soil Information")
    
    has_soil_test = st.radio(
        "Do you have a soil test report?",
        options=["Yes", "No"],
        key="has_soil_test"
    )
    
    if has_soil_test == "Yes":
        st.markdown("#### Enter your soil test values:")
        
        col1, col2 = st.columns(2)
        
        with col1:
            ph_level = st.number_input(
                "pH Level",
                min_value=4.0,
                max_value=9.0,
                value=6.5,
                step=0.1,
                help="Soil pH (4-9)",
                key="ph_level"
            )
            
            organic_matter = st.number_input(
                "Organic Matter (%)",
                min_value=0.0,
                max_value=10.0,
                value=2.5,
                step=0.1,
                help="Organic matter percentage (0-10%)",
                key="organic_matter"
            )
        
        with col2:
            nitrogen = st.number_input(
                "Nitrogen (ppm)",
                min_value=0.0,
                max_value=500.0,
                value=180.0,
                step=10.0,
                help="Nitrogen in parts per million",
                key="nitrogen"
            )
            
            phosphorus = st.number_input(
                "Phosphorus (ppm)",
                min_value=0.0,
                max_value=100.0,
                value=25.0,
                step=5.0,
                help="Phosphorus in parts per million",
                key="phosphorus"
            )
        
        potassium = st.number_input(
            "Potassium (ppm)",
            min_value=0.0,
            max_value=500.0,
            value=150.0,
            step=10.0,
            help="Potassium in parts per million",
            key="potassium"
        )
        
        soil_data = {
            'ph_level': ph_level,
            'organic_matter_percentage': organic_matter,
            'nitrogen_ppm': nitrogen,
            'phosphorus_ppm': phosphorus,
            'potassium_ppm': potassium
        }
    else:
        st.warning("⚠️ We'll use typical values for your region. Results may be less accurate.")
        # Default values for Indian soil
        soil_data = {
            'ph_level': 6.5,
            'organic_matter_percentage': 2.0,
            'nitrogen_ppm': 150.0,
            'phosphorus_ppm': 20.0,
            'potassium_ppm': 120.0
        }
    
    col_back, col_next = st.columns([1, 1])
    
    with col_back:
        if st.button("← Back"):
            st.session_state.step = 2
            st.rerun()
    
    with col_next:
        if st.button("Next →", type="primary"):
            st.session_state.farmer_data['soil_data'] = soil_data
            st.session_state.step = 4
            st.rerun()


def step_4_crop_history():
    """Step 4: Crop history (optional)"""
    st.title("🌾 Smart Farming Advisor")
    st.markdown("### Step 4: Crop History (Optional)")
    
    st.markdown("What crops have you grown in the past 3 years?")
    
    if 'crop_history' not in st.session_state.farmer_data:
        st.session_state.farmer_data['crop_history'] = []
    
    # Add crop form
    with st.form("add_crop_form"):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            crop_name = st.selectbox("Crop", options=INDIAN_CROPS)
        
        with col2:
            year = st.number_input(
                "Year",
                min_value=2020,
                max_value=datetime.now().year,
                value=datetime.now().year - 1
            )
        
        with col3:
            season = st.selectbox("Season", options=INDIAN_SEASONS)
        
        if st.form_submit_button("Add Crop"):
            st.session_state.farmer_data['crop_history'].append({
                'crop_name': crop_name,
                'year': year,
                'season': season
            })
            st.rerun()
    
    # Display added crops
    if st.session_state.farmer_data['crop_history']:
        st.markdown("#### Added crops:")
        for i, crop in enumerate(st.session_state.farmer_data['crop_history']):
            col1, col2 = st.columns([4, 1])
            with col1:
                st.write(f"• {crop['crop_name']} ({crop['season']} {crop['year']})")
            with col2:
                if st.button("Remove", key=f"remove_{i}"):
                    st.session_state.farmer_data['crop_history'].pop(i)
                    st.rerun()
    
    col_back, col_skip, col_next = st.columns([1, 1, 1])
    
    with col_back:
        if st.button("← Back"):
            st.session_state.step = 3
            st.rerun()
    
    with col_skip:
        if st.button("Skip"):
            st.session_state.farmer_data['crop_history'] = []
            st.session_state.step = 5
            st.rerun()
    
    with col_next:
        if st.button("Analyze →", type="primary"):
            st.session_state.step = 5
            st.rerun()


def step_5_analysis():
    """Step 5: Analysis progress"""
    st.title("🌾 Smart Farming Advisor")
    st.markdown("### Analyzing Your Farming Conditions...")
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    # Simulate progress
    import time
    
    status_text.text("🔍 Analyzing soil health...")
    progress_bar.progress(20)
    time.sleep(0.5)
    
    status_text.text("☁️ Predicting weather patterns...")
    progress_bar.progress(40)
    time.sleep(0.5)
    
    status_text.text("🌾 Forecasting crop yield...")
    progress_bar.progress(60)
    time.sleep(0.5)
    
    status_text.text("💰 Estimating market prices...")
    progress_bar.progress(80)
    time.sleep(0.5)
    
    status_text.text("📝 Generating your report...")
    progress_bar.progress(100)
    
    # Call API
    try:
        response = requests.post(
            API_ENDPOINT,
            json=st.session_state.farmer_data,
            timeout=60
        )
        
        if response.status_code == 200:
            st.session_state.analysis_result = response.json()
            st.session_state.step = 6
            st.rerun()
        else:
            st.error(f"❌ Error: {response.json().get('error_message', 'Unknown error')}")
            if st.button("Try Again"):
                st.session_state.step = 1
                st.rerun()
    
    except Exception as e:
        st.error(f"❌ Error connecting to API: {str(e)}")
        st.info("💡 Make sure the API endpoint is configured correctly")
        if st.button("Go Back"):
            st.session_state.step = 4
            st.rerun()


def step_6_results():
    """Step 6: Display results"""
    st.title("🌾 Smart Farming Advisor Report")
    
    result = st.session_state.analysis_result
    
    # Overall summary
    st.markdown("### Summary")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Soil Health",
            result['soil_analysis']['risk_score'],
            delta=None,
            delta_color="inverse"
        )
    
    with col2:
        st.metric(
            "Weather Risk",
            result['weather_prediction']['risk_score'],
            delta=None,
            delta_color="inverse"
        )
    
    with col3:
        st.metric(
            "Expected Yield",
            f"{result['yield_prediction']['yield_range']['expected']:.1f} q/ha"
        )
    
    with col4:
        st.metric(
            "Expected Income",
            f"₹{result['price_forecast']['income_range']['expected']:,.0f}"
        )
    
    # Tabs for detailed information
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Overview", "🌱 Soil", "☁️ Weather", "🌾 Yield", "💰 Prices"
    ])
    
    with tab1:
        st.markdown(result['report_text'])
        
        st.markdown("### 📋 Recommendations")
        for rec in result['recommendations']:
            st.markdown(f"• {rec}")
        
        st.markdown("### ⚠️ Important Disclaimers")
        for disclaimer in result['disclaimers']:
            st.info(disclaimer)
    
    with tab2:
        st.markdown("### Soil Health Analysis")
        st.markdown(result['soil_analysis']['explanation'])
        
        if result['soil_analysis']['nutrient_deficiencies']:
            st.warning("**Nutrient Deficiencies Detected:**")
            for deficiency in result['soil_analysis']['nutrient_deficiencies']:
                st.markdown(f"• {deficiency}")
    
    with tab3:
        st.markdown("### Weather Outlook")
        st.markdown(result['weather_prediction']['explanation'])
        
        rainfall = result['weather_prediction']['rainfall_range']
        st.metric(
            "Expected Rainfall",
            f"{rainfall['expected']} mm",
            f"Range: {rainfall['minimum']}-{rainfall['maximum']} mm"
        )
    
    with tab4:
        st.markdown("### Yield Expectations")
        st.markdown(result['yield_prediction']['explanation'])
        
        yield_range = result['yield_prediction']['yield_range']
        st.metric(
            "Expected Yield",
            f"{yield_range['expected']:.1f} quintals/hectare",
            f"Range: {yield_range['minimum']:.1f}-{yield_range['maximum']:.1f}"
        )
    
    with tab5:
        st.markdown("### Market Price Forecast")
        st.markdown(result['price_forecast']['explanation'])
        
        price_range = result['price_forecast']['price_range']
        st.metric(
            "Expected Price",
            f"₹{price_range['expected']:.0f} per quintal",
            f"Range: ₹{price_range['minimum']:.0f}-₹{price_range['maximum']:.0f}"
        )
        
        if result['price_forecast']['mandi_recommendations']:
            st.success("**Recommended Mandis:**")
            for mandi in result['price_forecast']['mandi_recommendations']:
                st.markdown(f"• {mandi}")
    
    # Action buttons
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🔄 Start New Analysis", type="primary"):
            st.session_state.step = 1
            st.session_state.farmer_data = {}
            st.session_state.analysis_result = None
            st.rerun()
    
    with col2:
        if st.button("📥 Download Report (PDF)"):
            st.info("PDF download feature coming soon!")


def main():
    """Main application"""
    initialize_session_state()
    
    # Display appropriate step
    if st.session_state.step == 1:
        step_1_location()
    elif st.session_state.step == 2:
        step_2_crop()
    elif st.session_state.step == 3:
        step_3_soil()
    elif st.session_state.step == 4:
        step_4_crop_history()
    elif st.session_state.step == 5:
        step_5_analysis()
    elif st.session_state.step == 6:
        step_6_results()


if __name__ == "__main__":
    main()
