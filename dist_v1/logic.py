from typing import Dict
from models import DateRequest, PartnerPreference
import plan_generator
import mock_data

# In-memory storage for the solo hackathon demo
storage: Dict[str, DateRequest] = {}

def create_date_request(data: dict) -> DateRequest:
    """
    Logic to process input and store a new DateRequest.
    Validates required fields: location, date_time, budget, and interests.
    """
    errors = []
    
    location = data.get('location', '').strip()
    if not location or location == "Unknown":
        errors.append("Location is required.")

    date_time = data.get('date_time', '').strip()
    if not date_time:
        errors.append("Date/Time preference (When) is required.")

    interests = data.get('interests', [])
    if not isinstance(interests, list) or len(interests) < 1:
        errors.append("At least one Interest must be selected.")

    try:
        budget_raw = data.get('budget', 0)
        budget = float(budget_raw)
        if budget < 0:
            errors.append("Budget cannot be negative.")
    except (ValueError, TypeError):
        errors.append(f"Invalid budget value provided: {data.get('budget')}")

    if errors:
        raise ValueError(f"Validation failed: {', '.join(errors)}")

    try:
        new_request = DateRequest(
            initiator_name=data.get('initiator_name', 'Someone'),
            location=location,
            date_time_pref=date_time,
            interests=interests,
            intention=data.get('intention', 'Casual'),
            vibe=data.get('vibe', 'Relaxed'),
            relationship_stage=data.get('relationship_stage', 'Unknown'),
            activity_level=data.get('activity_level', 'Medium'),
            dietary_pref=data.get('dietary_pref', []),
            travel_preference=data.get('travel_preference', 'Walkable only'),
            budget=budget
        )
        storage[new_request.request_id] = new_request
        return new_request
    except Exception as e:
        raise ValueError(f"Failed to create DateRequest due to internal error: {str(e)}")

def get_request(request_id: str) -> DateRequest:
    if request_id not in storage:
        raise KeyError(f"DateRequest with ID {request_id} not found in temporary storage.")
    return storage[request_id]

def submit_partner_preference(request_id: str, data: dict) -> PartnerPreference:
    """
    Logic to process and attach PartnerPreference to a DateRequest.
    Triggers the generation of shared profiles and plans.
    """
    if request_id not in storage:
        raise KeyError(f"DateRequest with ID {request_id} not found.")

    try:
        # Extract lists safely if data is a Flask ImmutableMultiDict
        interests = data.getlist('interests') if hasattr(data, 'getlist') else data.get('interests', [])
        dietary_pref = data.getlist('dietary_pref') if hasattr(data, 'getlist') else data.get('dietary_pref', [])

        pref = PartnerPreference(
            partner_name=data.get('partner_name', 'Partner'),
            date_time_pref=data.get('date_time', ''),
            interests=interests,
            vibe=data.get('vibe', 'Relaxed'),
            activity_level=data.get('activity_level', 'Medium'),
            travel_preference=data.get('travel_preference', 'Walkable only'),
            dietary_pref=dietary_pref,
            to_avoid=data.get('to_avoid', '')
        )
        
        req = storage[request_id]
        req.partner_pref = pref
        req.status = "completed"
        
        # Delegate plan generation to the plan_generator module
        req.shared_profile = plan_generator.create_shared_preference_profile(req)
        
        # Get mock weather condition for the location
        current_weather = mock_data.get_mock_weather(req.location)
        
        req.shared_profile.generated_plan = plan_generator.generate_primary_date_plan(
            req.shared_profile, 
            weather_condition=current_weather
        )
        req.shared_profile.backup_plan = plan_generator.generate_primary_date_plan(
            req.shared_profile, 
            weather_condition=current_weather,
            force_weather_safe=True
        )
        
        return pref
    except Exception as e:
        # Re-raise with context for debugging
        raise ValueError(f"Failed to save partner preferences for request {request_id}: {str(e)}")