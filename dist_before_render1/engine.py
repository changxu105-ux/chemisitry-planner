import os
import logging
from planner import PlanGenerator
from scoring_utils import calculate_preference_match_score

logger = logging.getLogger(__name__)

class DateEngine:
    """Core logic for processing Date Requests and generating plans."""

    def __init__(self):
        self.api_key = os.getenv('CHEMISTRY_LLM_API_KEY')
        self.planner = PlanGenerator()

    def _generate_match_summary(self, shared_interests, conflicts):
        """Creates a :PreferenceMatchSummary:."""
        summary_parts = []
        if shared_interests:
            summary_parts.append(f"You both share an interest in {', '.join(shared_interests)}.")
        else:
            summary_parts.append("You have different interests, offering a chance to explore new things.")

        if conflicts:
            summary_parts.append(f"Notable differences: {'; '.join(conflicts)}.")
        else:
            summary_parts.append("Your preferences are very well aligned!")

        return " ".join(summary_parts)

    def _generate_compromise_explanation(self, conflicts, shared_interests, match_score):
        """
        Creates a :CompromiseExplanation: based on :PreferenceConflict: items.
        Addresses :AdditionalFunctionality:.
        """
        if not conflicts:
            return f"With a match score of {match_score}%, your preferences are perfectly in sync. No compromises were needed!"

        explanations = [f"We balanced your preferences (Match Score: {match_score}%)."]
        
        for conflict in conflicts:
            if "Vibe mismatch" in conflict:
                explanations.append("To bridge your different vibe preferences, we've selected activities that offer a middle ground or a transition between styles.")
            elif "Activity level" in conflict:
                explanations.append("Since your energy levels differ, we've paced the day to include both active moments and relaxation.")
            else:
                explanations.append(f"We adjusted the plan to accommodate the difference in {conflict.lower()}.")

        if shared_interests:
            explanations.append(f"We prioritized {', '.join(shared_interests[:2])} to ensure common ground.")

        return " ".join(explanations)

    def create_shared_profile(self, initiator_req, partner_prefs):
        """
        Combines inputs into a SharedPreferenceProfile.
        Calculates :PreferenceMatchScore: BEFORE planning.
        """
        if not initiator_req or not partner_prefs:
            raise ValueError("Incomplete data provided to create_shared_profile")

        i_interests = set(initiator_req.get('interests', []))
        p_interests = set(partner_prefs.get('interests', []))
        shared_interests = list(i_interests.intersection(p_interests))
        
        # Determine conflicts
        conflicts = []
        vibe_i = initiator_req.get('vibe')
        vibe_p = partner_prefs.get('vibe')
        if vibe_i and vibe_p and vibe_i != vibe_p:
            conflicts.append(f"Vibe mismatch ({vibe_i} vs {vibe_p})")

        # Initial profile assembly for scoring
        temp_profile = {
            "initiator_interests": list(i_interests),
            "partner_interests": list(p_interests),
            "shared_interests": shared_interests,
            "initiator_vibe": vibe_i,
            "partner_vibe": vibe_p,
            "conflicts": conflicts
        }

        # REQUIREMENT: Calculate PreferenceMatchScore BEFORE ChemistryScore
        match_score = calculate_preference_match_score(temp_profile)

        # Determine more conflicts for better explanation depth
        act_i = initiator_req.get('activity_level')
        act_p = partner_prefs.get('activity_level')
        if act_i and act_p and act_i != act_p:
            conflicts.append(f"Activity level gap ({act_i} vs {act_p})")

        # Build final shared profile
        shared_profile = {
            "preference_match_score": match_score,
            "preference_match_summary": self._generate_match_summary(shared_interests, conflicts),
            "location": initiator_req.get('location'),
            "budget": initiator_req.get('budget'),
            "intention": initiator_req.get('intention'),
            "interests": list(i_interests.union(p_interests)),
            "shared_interests": shared_interests,
            "initiator_interests": list(i_interests - p_interests),
            "partner_interests": list(p_interests - i_interests),
            "date_time": partner_prefs.get('preferred_datetime') or initiator_req.get('date_time'),
            "vibe": partner_prefs.get('vibe') or initiator_req.get('vibe'),
            "activity_level": partner_prefs.get('activity_level') or initiator_req.get('activity_level'),
            "travel_preference": partner_prefs.get('travel_preference') or initiator_req.get('travel_preference'),
            "dietary_preference": partner_prefs.get('dietary_preference') or initiator_req.get('dietary_preference'),
            "avoidances": f"{initiator_req.get('avoidances', '')}, {partner_prefs.get('avoidances', '')}".strip(", "),
            "conflicts": conflicts,
            "compromise_explanation": self._generate_compromise_explanation(conflicts, shared_interests, match_score)
        }
        return shared_profile

    def generate_plan(self, shared_profile):
        """Generates a date plan using the pre-calculated match score."""
        if not shared_profile:
            raise ValueError("shared_profile is required")
        
        primary, backup = self.planner.generate_llm_plan(shared_profile) if self.api_key else self.planner.generate_rule_based_plan(shared_profile)
        
        if primary:
            primary['preference_match_score'] = shared_profile.get('preference_match_score')
            primary['preference_match_summary'] = shared_profile.get('preference_match_summary')
            
        return primary, backup