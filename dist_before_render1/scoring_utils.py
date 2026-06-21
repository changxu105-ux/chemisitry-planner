import random
import logging

# Configure logging for debugging
logger = logging.getLogger(__name__)

BUDGET_MAP = {
    "Free": 0,
    "$": 1,
    "$$": 2,
    "$$$": 3,
    "Varies": 1
}

def calculate_preference_match_score(profile):
    """
    Calculates the :PreferenceMatchScore: (0-100).
    This represents the raw alignment of interests and vibes before 
    itinerary-specific factors are applied.
    """
    if not isinstance(profile, dict):
        logger.error("Invalid profile provided to calculate_preference_match_score")
        return 50

    score = 60  # Base match score
    
    # Interest Alignment
    i_interests = set(profile.get('initiator_interests') or [])
    p_interests = set(profile.get('partner_interests') or [])
    shared = set(profile.get('shared_interests') or [])
    
    # Boost for shared interests
    if shared:
        score += (len(shared) * 8)
    
    # Penalty for interest gap
    total_unique = len(i_interests.union(p_interests))
    if total_unique > 0:
        coverage = len(shared) / total_unique
        if coverage < 0.2:
            score -= 10

    # Vibe alignment
    vibe_i = profile.get('initiator_vibe')
    vibe_p = profile.get('partner_vibe')
    if vibe_i and vibe_p:
        if vibe_i == vibe_p:
            score += 15
        else:
            score -= 5

    final_score = min(max(score, 0), 100)
    logger.debug(f"Calculated PreferenceMatchScore: {final_score}")
    return final_score

def calculate_chemistry_score(profile):
    """
    Calculates the :ChemistryScore: (0-100).
    Logic dictates this should be derived or calculated after the 
    :PreferenceMatchScore: is available.
    """
    # Retrieve pre-calculated match score or calculate on the fly
    match_score = profile.get('preference_match_score')
    if match_score is None:
        match_score = calculate_preference_match_score(profile)

    # Chemistry score starts with the match score but is influenced by conflicts
    score = match_score
    
    # Conflict penalties specific to 'Chemistry' (the dynamic between people)
    conflicts = profile.get('conflicts')
    if conflicts and isinstance(conflicts, list):
        # Conflicts weigh heavier on the chemistry/vibe of the date
        score -= (len(conflicts) * 12)
        
    final_score = min(max(score, 0), 100)
    logger.debug(f"Calculated ChemistryScore: {final_score} based on MatchScore: {match_score}")
    return final_score

def add_travel_estimates(activities, travel_preference):
    """
    Helper to inject travel estimates between activities.
    """
    if not activities:
        return []

    updated_activities = []
    pref_multiplier = 1.0
    if travel_preference == "Short walks only":
        pref_multiplier = 0.5
    elif travel_preference == "Willing to travel":
        pref_multiplier = 2.0

    for i, activity in enumerate(activities):
        act_copy = activity.copy()
        updated_activities.append(act_copy)
        if i < len(activities) - 1:
            minutes = int(random.randint(5, 15) * pref_multiplier)
            act_copy['next_travel_minutes'] = minutes
    
    return updated_activities