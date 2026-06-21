from typing import List
from .preferences import DateRequest, PartnerPreference, SharedPreferenceProfile

class PreferenceAnalyzer:
    """
    Analyzes preferences between two parties to generate scores and summaries.
    """
    @staticmethod
    def calculate_shared_interests(initiator_prefs: List[str], partner_prefs: List[str]) -> List[str]:
        """
        Identifies :SharedInterest: items by finding the intersection of both users' interests.
        """
        if not initiator_prefs or not partner_prefs:
            return []
        
        # Normalize and find common elements
        set_a = {i.lower().strip() for i in initiator_prefs}
        set_b = {i.lower().strip() for i in partner_prefs}
        return sorted(list(set_a.intersection(set_b)))

    @staticmethod
    def calculate_conflicts(req_a: 'DateRequest', req_b: 'PartnerPreference') -> List[str]:
        """
        Identifies :PreferenceConflict: items between initiator and partner.
        """
        conflicts = []
        if req_a.vibe.lower() != req_b.vibe.lower():
            conflicts.append(f"Vibe mismatch: {req_a.vibe} vs {req_b.vibe}")
        
        if abs(req_a.budget - req_b.budget) > (min(req_a.budget, req_b.budget) * 0.5):
            conflicts.append(f"Budget gap: ${req_a.budget} vs ${req_b.budget}")
            
        if req_a.activity_level.lower() != req_b.activity_level.lower():
            conflicts.append(f"Activity level: {req_a.activity_level} vs {req_b.activity_level}")

        if req_a.travel_pref.lower() != req_b.travel_pref.lower():
            conflicts.append(f"Travel preference: {req_a.travel_pref} vs {req_b.travel_pref}")

        if req_a.dietary_pref.lower() != req_b.dietary_pref.lower() and \
           req_a.dietary_pref.lower() != 'none' and req_b.dietary_pref.lower() != 'none':
            conflicts.append(f"Dietary difference: {req_a.dietary_pref} & {req_b.dietary_pref}")
            
        return conflicts

    @staticmethod
    def get_match_score(shared_interests: List[str], conflicts: List[str]) -> int:
        score = 50 + (len(shared_interests) * 10) - (len(conflicts) * 15)
        return max(0, min(100, score))

    @staticmethod
    def calculate_chemistry_score(req: 'DateRequest', shared_interests: List[str], match_score: int) -> int:
        """
        Calculates :ChemistryScore: based on emotional suitability and potential for memory making.
        Calculated after Match Score.
        """
        base = match_score * 0.7
        interest_bonus = len(shared_interests) * 5
        
        stage_modifiers = {
            "first date": 1.2,
            "anniversary": 1.3,
            "reconnecting": 1.1,
            "dating": 1.0
        }
        multiplier = stage_modifiers.get(req.relationship_stage.lower(), 1.0)
        
        final_score = (base + interest_bonus) * multiplier
        return max(0, min(100, int(final_score)))

    @staticmethod
    def generate_match_summary(req: 'DateRequest', part: 'PartnerPreference', shared: List[str], conflicts: List[str]) -> str:
        """
        Creates a :PreferenceMatchSummary: describing compatibility and planning priorities.
        """
        summary_parts = []
        
        interest_text = f"shared interests in {', '.join(shared)}" if shared else "exploring new things"
        summary_parts.append(f"This {req.intention} is built around {interest_text}.")
        
        if conflicts:
            summary_parts.append(f"We've noted some differences: {'; '.join(conflicts)}.")
        else:
            summary_parts.append("You are perfectly aligned on style and vibe.")

        activity = "moderate" if req.activity_level == part.activity_level else "balanced"
        summary_parts.append(f"The plan targets a {activity} activity level with a budget around ${min(req.budget, part.budget)}.")
        summary_parts.append(f"Travel will respect your {req.travel_pref} preference.")

        avoided = list(set(req.avoided_activities) | set(part.avoided_activities))
        if avoided:
            summary_parts.append(f"To ensure a great time, we're strictly avoiding: {', '.join(avoided)}.")

        return " ".join(summary_parts)

    @staticmethod
    def create_shared_profile(initiator_req: 'DateRequest', partner_prefs: 'PartnerPreference') -> SharedPreferenceProfile:
        if not initiator_req or not partner_prefs:
            raise ValueError("Incomplete data for profile generation: Initiator and Partner data required.")

        shared = PreferenceAnalyzer.calculate_shared_interests(initiator_req.interests, partner_prefs.interests)
        conflicts = PreferenceAnalyzer.calculate_conflicts(initiator_req, partner_prefs)
        
        score = PreferenceAnalyzer.get_match_score(shared, conflicts)
        chem_score = PreferenceAnalyzer.calculate_chemistry_score(initiator_req, shared, score)
        summary = PreferenceAnalyzer.generate_match_summary(initiator_req, partner_prefs, shared, conflicts)
        
        if not conflicts:
            explanation = "You're perfectly in sync! Planning will focus on your shared love for " + ", ".join(shared[:2])
        else:
            # Create a detailed :CompromiseExplanation: using :PreferenceConflict: items
            reasons = []
            for conflict in conflicts:
                if "Budget" in conflict:
                    reasons.append(f"finding a middle ground on spending (${min(initiator_req.budget, partner_prefs.budget)})")
                elif "Vibe" in conflict:
                    reasons.append(f"blending a {initiator_req.vibe} atmosphere with a {partner_prefs.vibe} touch")
                elif "Activity" in conflict:
                    reasons.append("balancing your different energy levels for activities")
                elif "Travel" in conflict:
                    reasons.append("optimizing travel distance to suit both of you")
            
            explanation = "To make this work for both of you, we're " + ", ".join(reasons) + "."

        agreed_vibe = initiator_req.vibe
        if initiator_req.vibe.lower() != partner_prefs.vibe.lower():
            agreed_vibe = f"{initiator_req.vibe} & {partner_prefs.vibe}"

        return SharedPreferenceProfile(
            shared_interests=shared,
            conflicts=conflicts,
            match_score=score,
            chemistry_score=chem_score,
            match_summary=summary,
            compromise_explanation=explanation,
            combined_avoided_activities=list(set(initiator_req.avoided_activities) | set(partner_prefs.avoided_activities)),
            agreed_budget=min(initiator_req.budget, partner_prefs.budget),
            combined_dietary_prefs=list(set([initiator_req.dietary_pref, partner_prefs.dietary_pref])),
            agreed_vibe=agreed_vibe,
            initiator_interests=initiator_req.interests,
            initiator_name=initiator_req.initiator_name,
            date_intention=initiator_req.intention
        )