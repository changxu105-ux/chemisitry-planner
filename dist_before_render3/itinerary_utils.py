from typing import List, Dict, Any
import mock_data

def get_weather_info(location: str) -> Dict[str, Any]:
    """Retrieves weather information from mock data."""
    return mock_data.MOCK_WEATHER.get(location, mock_data.MOCK_WEATHER["Default"])

def is_weather_safe(location: str) -> bool:
    """Determines if outdoor activities are suitable based on weather."""
    weather = get_weather_info(location)
    return weather["condition"].lower() != "rainy"

def is_sunny(location: str) -> bool:
    """Determines if the weather is specifically sunny."""
    weather = get_weather_info(location)
    return weather["condition"].lower() == "sunny"

def calculate_travel_estimate(preference: str, index: int) -> str:
    """Generates a travel estimate string based on user preference."""
    estimates = {
        "short walk": "5-10 min walk",
        "moderate walk": "15-20 min walk",
        "long walk": "30+ min stroll",
        "driving": "10 min drive",
        "public transport": "15 min transit",
        "taxi": "8 min cab ride"
    }
    # Default fallback
    base = estimates.get(preference.lower(), "15 min travel")
    
    # Slight variation based on activity sequence for realism
    if index == 0:
        return base
    return f"Approx. {base}"

def get_scored_candidates(location: str, avoided_activities: List[str], shared_interests: List[str], primary_vibe: str) -> List[Dict[str, Any]]:
    """Filters and scores candidates based on location, preferences, and weather."""
    all_candidates_data = mock_data.MOCK_PLACES + mock_data.MOCK_EVENTS
    weather_safe = is_weather_safe(location)
    sunny = is_sunny(location)
    
    location_lower = location.lower()
    avoided_lower = [a.lower() for a in avoided_activities]
    shared_interests_lower = [i.lower() for i in shared_interests]
    
    scored_activities = []
    for p in all_candidates_data:
        # Strict avoidance check: if the type or name matches any avoided activity keyword
        is_avoided = any(avoided.lower() in p["type"].lower() or avoided.lower() in p["vibe"].lower() for avoided in avoided_lower)
        
        if p["location"].lower() == location_lower and not is_avoided:
            # Filter based on weather
            if weather_safe or p.get("indoor", True):
                score = 0
                # Prioritize Shared Interests with a high weight
                if p["type"].lower() in shared_interests_lower:
                    score += 200
                if p["vibe"].lower() in primary_vibe.lower():
                    score += 30
                
                is_indoor = p.get("indoor", True)
                if not weather_safe and is_indoor:
                    score += 100  
                elif sunny and not is_indoor:
                    score += 100
                
                scored_activities.append((score, p))
    
    scored_activities.sort(key=lambda x: x[0], reverse=True)
    return [item for score, item in scored_activities]