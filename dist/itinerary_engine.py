from typing import List, Dict, Any
from models import Activity, SharedPreferenceProfile
import itinerary_utils

def allocate_activity_costs(budget_limit: int, num_activities: int) -> List[int]:
    """Distributes the budget across activities with specific weighting."""
    if num_activities <= 0:
        return []
    
    avg_budget = max(10, budget_limit // num_activities)
    costs = []
    total_allocated = 0
    
    for i in range(num_activities):
        if i == 0:
            # First activity is usually lighter (e.g., coffee/drinks)
            cost = max(10, int(avg_budget * 0.7))
        elif i == num_activities - 1:
            # Last activity takes the remainder
            cost = max(10, budget_limit - total_allocated)
        else:
            # Middle activity is standard
            cost = avg_budget
            
        # Safety check for over-budget scenarios
        if total_allocated + cost > budget_limit and total_allocated >= 30:
            cost = max(5, budget_limit - total_allocated)
            
        costs.append(cost)
        total_allocated += cost
        
    return costs

def get_transition_note(current_act: Dict[str, Any], next_act: Dict[str, Any], travel_style: str) -> str:
    """Creates a coherent bridge explaining how the current activity connects to the next."""
    curr_vibe = current_act["vibe"].lower()
    next_vibe = next_act["vibe"].lower()
    curr_type = current_act["type"].lower()
    next_type = next_act["type"].lower()

    # Logic for food/drink transitions
    if "food" in curr_type or "dining" in curr_type:
        if "walking" in next_type or "active" in next_vibe:
            return f"After fueling up, use that energy for a {travel_style} stroll towards your next adventure."
        return f"Complementing your meal, a {travel_style} leads you to a more {next_vibe} setting at {next_act['name']}."

    # Logic for activity/culture to relaxation
    if "relaxed" in next_vibe or "cozy" in next_vibe:
        return f"Following the excitement of {current_act['name']}, wind down with a {travel_style} trip to a more intimate spot."

    # Default logic
    if curr_vibe == next_vibe:
        return f"The {curr_vibe} energy continues seamlessly as you move via {travel_style} to {next_act['name']}."
    
    return f"Transitioning from the {curr_vibe} atmosphere of {curr_type} to the {next_vibe} charm of {next_type} via {travel_style}."

def build_activity_list(
    selection: List[Dict[str, Any]], 
    profile: SharedPreferenceProfile,
    explanation_callback
) -> List[Activity]:
    """Constructs Activity models from raw data and profile constraints."""
    costs = allocate_activity_costs(profile.budget_limit, len(selection))
    activities = []
    
    for i, data in enumerate(selection):
        travel_est = itinerary_utils.calculate_travel_estimate(profile.travel_preference, i)
        transition = ""
        if i < len(selection) - 1:
            next_data = selection[i+1]
            transition = get_transition_note(data, next_data, profile.travel_preference)

        activities.append(Activity(
            name=data["name"],
            activity_type=data["type"],
            vibe=data["vibe"],
            estimated_cost=costs[i],
            travel_time_to_next=travel_est if i < len(selection)-1 else "N/A",
            why_it_fits=explanation_callback(data, profile),
            transition_note=transition
        ))
    return activities