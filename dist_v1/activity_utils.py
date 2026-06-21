import random
from typing import List, Dict, Any
from models import SharedPreferenceProfile

WEATHER_SAFE_CATEGORIES = ["Food", "Art", "Music", "Books", "Cinema", "Dancing"]
OUTDOOR_CATEGORIES = ["Walking", "Sports", "Markets"]

def filter_activities(
    all_activities: List[Dict[str, Any]], 
    profile: SharedPreferenceProfile, 
    weather_condition: str, 
    force_weather_safe: bool
) -> List[Dict[str, Any]]:
    """
    Filters and prioritizes activities based on interests, vibe, and weather constraints.
    """
    is_bad_weather = weather_condition in ["Rainy", "Stormy"]
    is_sunny_weather = weather_condition == "Sunny"
    
    # Filter based on interests and vibe first
    suitable = [
        a for a in all_activities 
        if (a['vibe'] == profile.primary_vibe or a['category'] in profile.combined_interests)
    ]

    if force_weather_safe or is_bad_weather:
        indoor = [a for a in suitable if a['category'] in WEATHER_SAFE_CATEGORIES]
        if len(indoor) >= 3:
            return indoor
        return [a for a in all_activities if a['category'] in WEATHER_SAFE_CATEGORIES]
    
    if is_sunny_weather:
        outdoor = [
            a for a in suitable 
            if a['category'] in OUTDOOR_CATEGORIES or "outdoor" in a['desc'].lower()
        ]
        if len(outdoor) >= 3:
            return outdoor
        return [
            a for a in all_activities 
            if a['category'] in OUTDOOR_CATEGORIES or "outdoor" in a['desc'].lower()
        ]
        
    return suitable

def select_best_activities(
    suitable_activities: List[Dict[str, Any]], 
    all_activities: List[Dict[str, Any]], 
    target_budget: float
) -> List[Dict[str, Any]]:
    """
    Ensures at least 3 activities are chosen, respecting the budget if possible.
    """
    # Ensure at least 3 activities exist via padding
    if len(suitable_activities) < 3:
        existing_names = {a['name'] for a in suitable_activities}
        additional_needed = 3 - len(suitable_activities)
        pool = [a for a in all_activities if a['name'] not in existing_names]
        
        if len(pool) >= additional_needed:
            suitable_activities.extend(random.sample(pool, additional_needed))
        else:
            suitable_activities = list(all_activities)

    # Budget-aware selection
    random.shuffle(suitable_activities)
    selected = []
    current_total = 0.0
    
    for act in suitable_activities:
        if len(selected) < 3:
            if current_total + act['cost'] <= target_budget:
                selected.append(act)
                current_total += act['cost']
    
    # Fallback: cheapest 3
    if len(selected) < 3:
        suitable_activities.sort(key=lambda x: x['cost'])
        selected = suitable_activities[:3]
        
    return selected