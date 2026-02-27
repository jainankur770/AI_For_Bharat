"""
Input validation utilities for Smart Farming Advisor
"""
from typing import Dict, Any, List, Tuple
from datetime import date, datetime
import hashlib
import json


# Indian States and Districts (subset for validation)
INDIAN_STATES = [
    "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh",
    "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jharkhand", "Karnataka",
    "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", "Mizoram",
    "Nagaland", "Odisha", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu",
    "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal"
]

# Common Indian crops
INDIAN_CROPS = [
    "Rice", "Wheat", "Cotton", "Sugarcane", "Maize", "Jowar", "Bajra",
    "Ragi", "Barley", "Gram", "Tur", "Moong", "Urad", "Groundnut",
    "Soybean", "Sunflower", "Mustard", "Sesame", "Castor", "Linseed",
    "Potato", "Onion", "Tomato", "Chilli", "Turmeric", "Ginger",
    "Tea", "Coffee", "Rubber", "Coconut", "Areca Nut"
]

# Indian seasons
INDIAN_SEASONS = ["Kharif", "Rabi", "Zaid", "Summer", "Winter"]


def validate_soil_data(soil_data: Dict[str, Any]) -> Tuple[bool, str]:
    """
    Validate soil data input
    
    Args:
        soil_data: Dictionary with pH, organic_matter, NPK values
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    required_fields = ["ph_level", "organic_matter_percentage", "nitrogen_ppm", 
                      "phosphorus_ppm", "potassium_ppm"]
    
    # Check required fields
    for field in required_fields:
        if field not in soil_data:
            return False, f"Missing required field: {field}"
    
    # Validate pH level
    ph = soil_data["ph_level"]
    if not isinstance(ph, (int, float)) or not 0 <= ph <= 14:
        return False, f"pH level must be between 0 and 14, got {ph}"
    
    # Validate organic matter
    om = soil_data["organic_matter_percentage"]
    if not isinstance(om, (int, float)) or not 0 <= om <= 100:
        return False, f"Organic matter must be between 0 and 100%, got {om}"
    
    # Validate NPK values
    for nutrient in ["nitrogen_ppm", "phosphorus_ppm", "potassium_ppm"]:
        value = soil_data[nutrient]
        if not isinstance(value, (int, float)) or value < 0:
            return False, f"{nutrient} must be non-negative, got {value}"
    
    return True, ""


def validate_location(location: Dict[str, Any]) -> Tuple[bool, str]:
    """
    Validate Indian location data
    
    Args:
        location: Dictionary with state, district, optional village
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if "state" not in location:
        return False, "Missing required field: state"
    
    if "district" not in location:
        return False, "Missing required field: district"
    
    state = location["state"]
    if state not in INDIAN_STATES:
        return False, f"Invalid state: {state}. Must be one of Indian states."
    
    # District validation would require a comprehensive district database
    # For now, just check it's a non-empty string
    district = location["district"]
    if not isinstance(district, str) or not district.strip():
        return False, "District must be a non-empty string"
    
    return True, ""


def validate_crop_type(crop_type: str) -> Tuple[bool, str]:
    """
    Validate crop type
    
    Args:
        crop_type: Crop name
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not isinstance(crop_type, str) or not crop_type.strip():
        return False, "Crop type must be a non-empty string"
    
    if crop_type not in INDIAN_CROPS:
        return False, f"Unsupported crop: {crop_type}. Must be one of {INDIAN_CROPS}"
    
    return True, ""


def validate_planting_date(planting_date: str) -> Tuple[bool, str]:
    """
    Validate planting date
    
    Args:
        planting_date: Date string in ISO format (YYYY-MM-DD)
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        parsed_date = datetime.fromisoformat(planting_date).date()
    except (ValueError, TypeError):
        return False, f"Invalid date format: {planting_date}. Use YYYY-MM-DD format."
    
    # Check date is not too far in the past or future
    today = date.today()
    days_diff = (parsed_date - today).days
    
    if days_diff < -365:
        return False, "Planting date cannot be more than 1 year in the past"
    
    if days_diff > 365:
        return False, "Planting date cannot be more than 1 year in the future"
    
    return True, ""


def validate_land_area(land_area: float, unit: str) -> Tuple[bool, str]:
    """
    Validate land area
    
    Args:
        land_area: Area value
        unit: Unit (acres or hectares)
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not isinstance(land_area, (int, float)) or land_area <= 0:
        return False, f"Land area must be positive, got {land_area}"
    
    if unit not in ["acres", "hectares"]:
        return False, f"Land area unit must be 'acres' or 'hectares', got {unit}"
    
    # Sanity check: most small farms in India are < 10 hectares (< 25 acres)
    # But allow larger values for commercial farms
    max_area = 1000  # hectares or acres
    if land_area > max_area:
        return False, f"Land area seems unusually large: {land_area} {unit}. Please verify."
    
    return True, ""


def validate_crop_history(crop_history: List[Dict[str, Any]]) -> Tuple[bool, str]:
    """
    Validate crop history
    
    Args:
        crop_history: List of crop records
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not isinstance(crop_history, list):
        return False, "Crop history must be a list"
    
    current_year = datetime.now().year
    
    for i, record in enumerate(crop_history):
        if not isinstance(record, dict):
            return False, f"Crop record {i} must be a dictionary"
        
        # Check required fields
        if "crop_name" not in record:
            return False, f"Crop record {i} missing 'crop_name'"
        if "year" not in record:
            return False, f"Crop record {i} missing 'year'"
        if "season" not in record:
            return False, f"Crop record {i} missing 'season'"
        
        # Validate year
        year = record["year"]
        if not isinstance(year, int) or not 1900 <= year <= current_year:
            return False, f"Crop record {i}: year must be between 1900 and {current_year}, got {year}"
        
        # Validate season
        season = record["season"]
        if season not in INDIAN_SEASONS:
            return False, f"Crop record {i}: season must be one of {INDIAN_SEASONS}, got {season}"
    
    return True, ""


def validate_farmer_input(farmer_input: Dict[str, Any]) -> Tuple[bool, str]:
    """
    Validate complete farmer input
    
    Args:
        farmer_input: Complete farmer input dictionary
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    required_fields = ["soil_data", "location", "crop_type", "planting_date", 
                      "land_area", "land_area_unit"]
    
    # Check required fields
    for field in required_fields:
        if field not in farmer_input:
            return False, f"Missing required field: {field}"
    
    # Validate soil data
    is_valid, error = validate_soil_data(farmer_input["soil_data"])
    if not is_valid:
        return False, f"Soil data validation failed: {error}"
    
    # Validate location
    is_valid, error = validate_location(farmer_input["location"])
    if not is_valid:
        return False, f"Location validation failed: {error}"
    
    # Validate crop type
    is_valid, error = validate_crop_type(farmer_input["crop_type"])
    if not is_valid:
        return False, f"Crop type validation failed: {error}"
    
    # Validate planting date
    is_valid, error = validate_planting_date(farmer_input["planting_date"])
    if not is_valid:
        return False, f"Planting date validation failed: {error}"
    
    # Validate land area
    is_valid, error = validate_land_area(
        farmer_input["land_area"], 
        farmer_input["land_area_unit"]
    )
    if not is_valid:
        return False, f"Land area validation failed: {error}"
    
    # Validate crop history (optional field)
    if "crop_history" in farmer_input:
        is_valid, error = validate_crop_history(farmer_input["crop_history"])
        if not is_valid:
            return False, f"Crop history validation failed: {error}"
    
    return True, ""


def generate_cache_key(farmer_input: Dict[str, Any]) -> str:
    """
    Generate a hash-based cache key from farmer input
    
    Args:
        farmer_input: Farmer input dictionary
        
    Returns:
        SHA256 hash string
    """
    # Create a deterministic string representation
    # Sort keys to ensure consistent ordering
    input_str = json.dumps(farmer_input, sort_keys=True, default=str)
    
    # Generate SHA256 hash
    hash_obj = hashlib.sha256(input_str.encode('utf-8'))
    return hash_obj.hexdigest()
