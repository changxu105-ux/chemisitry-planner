from typing import Dict, List
from .preferences import SharedPreferenceProfile

class PlanDescriber:
    """
    Handles the generation of descriptive text and themes for a DatePlan.
    """

    @staticmethod
    def generate_why_this_plan(profile: SharedPreferenceProfile, activities: List[Dict], is_backup: bool = False) -> str:
        """
        Generates :WhyThisPlan: explaining the reasoning behind the itinerary stops.
        """
        if not activities:
            return "We couldn't find activities matching your specific criteria."

        interests = profile.shared_interests
        interest_focus = f"your shared interest in {', '.join(interests[:2])}" if interests else "your desired vibe"
        
        if is_backup:
            return f"This backup plan swaps outdoor spots for weather-safe alternatives while still focusing on {interest_focus} and keeping things under your ${profile.agreed_budget} budget."
        
        # Defensive split to ensure summary parsing doesn't crash
        summary_part = profile.match_summary.split('activity level')[0].split('.')[-1].strip() if profile.match_summary else "balanced"
        
        return f"This itinerary balances {interest_focus} with a {summary_part} activity level. We selected these spots to match your {activities[1].get('vibe', 'shared') if len(activities) > 1 else activities[0].get('vibe', 'shared')} vibe preference."

    @staticmethod
    def generate_charm_line(theme: str, profile: SharedPreferenceProfile) -> str:
        """
        Generates a :CharmLine: playful sentence describing the mood.
        """
        vibe = profile.agreed_vibe.lower()
        if "romantic" in vibe:
            return f"Set the stage for connection with this {vibe} escape."
        if "playful" in vibe or "adventure" in vibe:
            return f"Get ready for some {vibe} fun and shared laughs!"
        if "relaxed" in vibe or "cozy" in vibe:
            return f"Take it slow and enjoy the {vibe} atmosphere together."
        
        return f"A perfect blend of {vibe} moments curated just for you."

    @staticmethod
    def generate_theme(activities: List[Dict], shared_interests: List[str], is_backup: bool = False) -> str:
        """
        Generates a :DateTheme: based on the activities and shared interests.
        """
        if not activities:
            return "A Spontaneous Adventure"
            
        base_interest = shared_interests[0].capitalize() if shared_interests else "Discovery"
        
        # Look at the 'vibe' of the main activity (usually the second item)
        main_vibe = activities[1]['vibe'].capitalize() if len(activities) > 1 else activities[0]['vibe'].capitalize()
        
        theme = f"The {main_vibe} {base_interest} Escape"
        
        if is_backup:
            return f"Cosy {base_interest}: A {main_vibe} Backup"
        
        return theme

    @staticmethod
    def generate_activity_justification(activity: Dict, profile: SharedPreferenceProfile) -> str:
        """
        Explains why a specific activity fits the :SharedPreferenceProfile:.
        """
        reasons = []
        act_type = activity.get('type', '').lower()
        act_vibe = activity.get('vibe', '').lower()
        
        if act_type in [i.lower() for i in profile.shared_interests]:
            reasons.append(f"matches your shared interest in {act_type}")
        elif act_type in [i.lower() for i in profile.initiator_interests]:
            reasons.append(f"aligns with {profile.initiator_name}'s interest in {act_type}")
        
        if act_vibe == profile.agreed_vibe.lower():
            reasons.append(f"fits the {act_vibe} vibe you both want")
            
        if activity.get('price', 0) == 0:
            reasons.append("is a budget-friendly choice")
        elif activity.get('price', 0) <= (profile.agreed_budget / 3):
            reasons.append("fits well within your total budget")

        if not reasons:
            return f"A great {act_vibe} spot for a {profile.date_intention}."
            
        return "This " + " and ".join(reasons[:2]) + "."