def build_llm_prompt(profile, weather, places, events):
    """Constructs a structured prompt for the LLM including preferences from both users."""
    
    initiator_interests = profile.get('initiator_interests', [])
    partner_interests = profile.get('partner_interests', [])
    shared_interests = profile.get('shared_interests', [])
    conflicts = profile.get('conflicts', [])
    compromise = profile.get('compromise_explanation', 'No major conflicts identified.')
    match_summary = profile.get('preference_match_summary', '')
    avoided = profile.get('avoidances', 'None specified')

    prompt = f"""
    Generate a highly personalized romantic date plan based on the combined preferences of two people. 
    Ensure the plan specifically addresses shared interests and navigates any preference conflicts.

    User Profile Data:
    - Location: {profile.get('location')}
    - Date and Time: {profile.get('date_time')}
    - Budget: {profile.get('budget')}
    - Vibe: {profile.get('vibe')}
    - Date Intention: {profile.get('intention')}
    - Preference Match Summary: {match_summary}
    - Shared Interests: {shared_interests}
    - Initiator Specific Interests: {initiator_interests}
    - Partner Specific Interests: {partner_interests}
    - Preference Conflicts: {conflicts}
    - Avoided Activities: {avoided}
    - Compromise Strategy: {compromise}
    - Relationship Stage: {profile.get('relationship_stage')}
    - Dietary Preference: {profile.get('dietary_preference')}
    - Activity Level: {profile.get('activity_level')}
    - Travel Preference: {profile.get('travel_preference')}
    
    Environmental Context:
    - Current Weather: {weather.get('condition')} ({weather.get('forecast')})
    - Nearby Places: {places}
    - Local Events: {events}

    Requirements:
    1. Provide exactly three activities matching the shared interests and activity level.
    2. Each activity must be an object with these exact keys:
       - "time": The suggested time for this activity.
       - "place": The name of the location or event.
       - "reason": Why this fits both users' preferences and the date intention.
       - "estimated_cost": A specific cost estimate (e.g., "$20-$40").
       - "weather_fit": How this activity suits the current weather ({weather.get('condition')}).
       - "notes": How it balances Initiator and Partner interests.
       - "next_travel_minutes": Estimated travel time to the next stop.
    3. Respect the Budget constraint: {profile.get('budget')}.
    4. Use the Current Weather to decide whether outdoor activities are suitable.
    5. Provide a 'budget_estimate' field.
    6. Provide a 'Charm Line'.
    7. Provide a "compromise_explanation" field summarizing how the plan handles the Match Summary and Conflicts.
    8. Provide an "overall_fit_explanation" field (2-3 sentences).
    9. Return the response in valid JSON format with "primary_plan" and "backup_plan" keys.
    """
    return prompt.strip()