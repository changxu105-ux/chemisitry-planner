import random
import mock_data
from typing import List
from models import DateRequest, SharedPreferenceProfile, Activity, DatePlan, TravelEstimate, PlaceResult, EventResult
from activity_utils import filter_activities, select_best_activities

def create_shared_preference_profile(req: DateRequest) -> SharedPreferenceProfile:
    """
    Combines DateRequest and PartnerPreference into a SharedPreferenceProfile.
    """
    if not req.partner_pref:
        raise ValueError(
            f"Cannot create SharedPreferenceProfile for {req.request_id}: "
            "Partner preferences missing."
        )

    # Combine interests (union)
    combined_interests = list(set(req.interests) | set(req.partner_pref.interests))
    
    # Combine dietary restrictions (union)
    combined_dietary = list(set(req.dietary_pref) | set(req.partner_pref.dietary_pref))

    # Compromise logic: Identify differences
    compromises = []
    if req.vibe.lower() != req.partner_pref.vibe.lower() and req.partner_pref.vibe:
        compromises.append(f"balanced {req.initiator_name}'s desire for a {req.vibe} vibe with {req.partner_pref.partner_name}'s preference for something {req.partner_pref.vibe}")
    
    unique_initiator = set(req.interests) - set(req.partner_pref.interests)
    unique_partner = set(req.partner_pref.interests) - set(req.interests)
    
    if unique_initiator and unique_partner:
        compromises.append(f"blended interests in {list(unique_initiator)[0]} and {list(unique_partner)[0]}")

    explanation = ""
    if compromises:
        explanation = "To make you both happy, we " + " and ".join(compromises) + "."

    # Profile logic: Vibe defaults to Initiator's preference for MVP
    profile = SharedPreferenceProfile(
        combined_interests=combined_interests,
        combined_dietary_restrictions=combined_dietary,
        primary_vibe=req.vibe,
        target_budget=req.budget,
        shared_location=req.location,
        compromise_explanation=explanation
    )
    return profile

def generate_primary_date_plan(
    profile: SharedPreferenceProfile, 
    weather_condition: str = "Clear", 
    force_weather_safe: bool = False
) -> DatePlan:
    """
    Generates one primary DatePlan based on the SharedPreferenceProfile and WeatherCondition.
    If force_weather_safe is True or weather is bad, it prioritizes indoor activities.
    """
    suitable = filter_activities(
        mock_data.MOCK_ACTIVITIES, 
        profile, 
        weather_condition, 
        force_weather_safe
    )
    
    selected = select_best_activities(
        suitable, 
        mock_data.MOCK_ACTIVITIES, 
        profile.target_budget
    )

    if len(selected) < 3:
        raise ValueError(
            f"Insufficient activities found to create a 3-stop DatePlan for profile in {profile.shared_location}. "
            f"Check mock_data.py."
        )

    activities = []
    for s in selected:
        # Determine why it fits
        reasons = []
        if s['category'] in profile.combined_interests:
            reasons.append(f"matches your interest in {s['category']}")
        if s['vibe'].lower() == profile.primary_vibe.lower():
            reasons.append(f"fits the {s['vibe']} vibe you're looking for")
        
        explanation = "This " + " and ".join(reasons) if reasons else "A great option for your date"
        
        activities.append(Activity(
            name=s['name'], 
            category=s['category'], 
            vibe=s['vibe'], 
            estimated_cost=s['cost'], 
            description=s['desc'],
            match_explanation=explanation
        ))

    # Fetch additional options for the location
    raw_places = mock_data.get_nearby_places(profile.shared_location)
    nearby_places = [
        PlaceResult(name=p['name'], rating=p['rating'], address=p['address'], tags=p['tags'])
        for p in raw_places
    ]

    raw_events = mock_data.get_local_events(profile.shared_location)
    local_events = [
        EventResult(title=e['title'], time=e['time'], venue=e['venue'], description=e['description'])
        for e in raw_events
    ]

    # Calculate Travel and Total Cost
    total_cost = sum(a.estimated_cost for a in activities)
    
    # Generate Travel Estimates
    travels = []
    for i in range(len(activities) - 1):
        duration = random.randint(10, 25)
        mode = "Walking" if activities[i].category == "Walking" else "Short Uber"
        
        travels.append(TravelEstimate(
            from_activity=activities[i].name,
            to_activity=activities[i+1].name,
            mode=mode,
            duration_minutes=duration
        ))

    # Generate UX text
    is_bad_weather = weather_condition in ["Rainy", "Stormy"]
    is_sunny_weather = weather_condition == "Sunny"
    plan_prefix = ""
    if force_weather_safe:
        plan_prefix = "Weather-safe backup: "
    elif is_bad_weather:
        plan_prefix = f"Rainy day special ({weather_condition}): "
    elif is_sunny_weather:
        plan_prefix = f"Sun-soaked adventure ({weather_condition}): "

    return DatePlan(
        plan_id=str(random.randint(1000, 9999)),
        activities=activities,
        travel_estimates=travels,
        total_budget_estimate=total_cost,
        charm_line=f"{plan_prefix}A perfectly curated {profile.primary_vibe.lower()} day in {profile.shared_location}!",
        chemistry_score=random.randint(80, 95) if (force_weather_safe or is_bad_weather) else random.randint(85, 100),
        nearby_places=nearby_places,
        local_events=local_events,
        compromise_explanation=profile.compromise_explanation
    )