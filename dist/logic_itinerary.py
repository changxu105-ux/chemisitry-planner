import random
from typing import List, Dict, Any
from models import DatePlan, Activity, SharedPreferenceProfile
import mock_data
import itinerary_utils
import itinerary_engine
import llm_service
from logic_narrative import NarrativeGenerator

class ItineraryGenerator:
    """
    Generates a DatePlan based on a SharedPreferenceProfile using mock data.
    Ensures at least three activities are present in every plan.
    """

    @staticmethod
    def _generate_activity_explanation(data: Dict[str, Any], profile: SharedPreferenceProfile) -> str:
        """
        Explains why a specific activity data point fits the SharedPreferenceProfile.
        """
        reasons = []
        
        # Interest Match
        matching_interests = [i for i in profile.shared_interests if i.lower() in data["type"].lower() or i.lower() in data["vibe"].lower()]
        if matching_interests:
            reasons.append(f"matches your shared interest in {matching_interests[0]}")
        
        # Vibe Match
        if data["vibe"].lower() in profile.primary_vibe.lower():
            reasons.append(f"fits your desired {data['vibe']} vibe")
            
        # Weather logic
        is_sunny = itinerary_utils.is_sunny(profile.location)
        if is_sunny and not data.get("indoor", True):
            reasons.append("takes advantage of the sunny weather")
        elif not is_sunny and data.get("indoor", True):
            reasons.append("keeps you cozy and dry indoors")

        if not reasons:
            return f"A highly-rated {data['type']} that complements your {profile.location} plan."
            
        return "This " + " and ".join(reasons[:2]) + "."

    @staticmethod
    def generate_primary_plan(profile: SharedPreferenceProfile) -> DatePlan:
        # 1. Get ranked candidates from utility
        selected_data = itinerary_utils.get_scored_candidates(
            profile.location, 
            profile.combined_avoided_activities, 
            profile.shared_interests, 
            profile.primary_vibe
        )
        
        # 2. Selection fallback (Guaranteeing at least 3)
        if len(selected_data) < 3:
            all_candidates_data = mock_data.MOCK_PLACES + mock_data.MOCK_EVENTS
            current_names = {item["name"] for item in selected_data}
            for p in all_candidates_data:
                if len(selected_data) >= 3: break
                if p["name"] not in current_names:
                    selected_data.append(p)
                    current_names.add(p["name"])

        final_selection = selected_data[:3]

        # 3. Build Activities using engine
        activities = itinerary_engine.build_activity_list(
            final_selection, 
            profile, 
            ItineraryGenerator._generate_activity_explanation
        )
        total_cost = sum(a.estimated_cost for a in activities)

        # 4. Build metadata
        weather_info = itinerary_utils.get_weather_info(profile.location)
        weather_safe = itinerary_utils.is_weather_safe(profile.location)
        is_sunny = itinerary_utils.is_sunny(profile.location)
        
        theme = profile.experience.title if profile.experience else f"The {profile.primary_vibe.capitalize()} {profile.location} Adventure"
        weather_note = ""
        if not weather_safe:
            weather_note = f" Since the forecast shows {weather_info['condition']}, we've picked great indoor spots."
        elif is_sunny:
            weather_note = f" Since it's a {weather_info['condition']} day, we've prioritized some great outdoor spots!"
            
        exp_desc = profile.experience.description if profile.experience else ""
        why = f"{exp_desc} This plan prioritizes your shared love for {', '.join(profile.shared_interests) if profile.shared_interests else 'exploring'} while staying within your ${profile.budget_limit} budget.{weather_note}"
        
        plan = DatePlan(
            theme=theme,
            activities=activities,
            total_budget_estimate=total_cost,
            why_this_plan=why,
            charm_line="A perfect blend of your worlds."
        )
        plan.narrative = NarrativeGenerator.generate_date_narrative(profile, plan)
        ItineraryGenerator._apply_llm_enhancement(profile, plan, is_backup=False)
        return plan

    @staticmethod
    def generate_backup_plan(profile: SharedPreferenceProfile, primary_activities: List[Activity]) -> DatePlan:
        all_places = mock_data.MOCK_PLACES
        primary_names = [a.name for a in primary_activities]
        location_lower = profile.location.lower()
        avoided_lower = [a.lower() for a in profile.combined_avoided_activities]
        
        candidates = []
        for p in all_places:
            is_avoided = any(avoided.lower() in p["type"].lower() or avoided.lower() in p["vibe"].lower() for avoided in avoided_lower)
            if p.get("indoor", True) and p["name"] not in primary_names and p["location"].lower() == location_lower and not is_avoided:
                candidates.append(p)

        if len(candidates) < 3:
            current_names = {p["name"] for p in candidates}
            for p in all_places:
                if len(candidates) >= 3: break
                if p.get("indoor", True) and p["name"] not in current_names and p["name"] not in primary_names:
                    candidates.append(p)
                    current_names.add(p["name"])

        final_selection = candidates[:3]
        
        # Build Activities using engine
        activities = itinerary_engine.build_activity_list(
            final_selection, 
            profile, 
            ItineraryGenerator._generate_activity_explanation
        )
        total_cost = sum(a.estimated_cost for a in activities)

        plan = DatePlan(
            theme=f"The {profile.primary_vibe.capitalize()} Indoor Retreat",
            activities=activities,
            total_budget_estimate=total_cost,
            why_this_plan=f"This backup plan switches to indoor activities to maintain the {profile.primary_vibe} vibe regardless of weather.",
            charm_line="Rain or shine, we've got you covered."
        )
        plan.narrative = NarrativeGenerator.generate_date_narrative(profile, plan)
        ItineraryGenerator._apply_llm_enhancement(profile, plan, is_backup=True)
        return plan

    @staticmethod
    def _apply_llm_enhancement(profile: SharedPreferenceProfile, plan: DatePlan, is_backup: bool) -> None:
        """
        Overwrites the plan's narrative fields with LLM-generated copy when an API key is
        configured and the call succeeds. Leaves the rule-based defaults untouched otherwise.
        """
        enhanced = llm_service.enhance_date_plan(profile, plan, is_backup=is_backup)
        if not enhanced:
            return

        plan.theme = enhanced['date_theme']
        plan.narrative = enhanced['date_narrative']
        plan.why_this_plan = enhanced['why_this_plan']
        plan.charm_line = enhanced['charm_line']

        explanations = enhanced['activity_explanations']
        for activity in plan.activities:
            if activity.name in explanations:
                activity.why_it_fits = explanations[activity.name]