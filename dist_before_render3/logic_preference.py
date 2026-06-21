from models import DateRequest, SharedPreferenceProfile, PartnerPreference
from typing import List, Dict, Any
from logic_narrative import NarrativeGenerator

class PreferenceAnalyzer:
    """
    Analyzes preferences between Initiator and Partner.
    Note: For the 'Create DateRequest' phase, this prepares the profile.
    """
    
    @staticmethod
    def calculate_shared_interests(initiator_interests: List[str], partner_interests: List[str]) -> List[str]:
        """
        Identifies interests selected by both Initiator and Partner.
        Used as a prerequisite for generating a DatePlan.
        """
        if not initiator_interests or not partner_interests:
            return []
        
        # Ensure we compare lowercase to avoid mismatch due to casing
        set_i = {i.lower().strip() for i in initiator_interests}
        set_p = {p.lower().strip() for p in partner_interests}
        
        shared = list(set_i & set_p)
        shared.sort() # Consistent ordering for UI
        return shared

    @staticmethod
    def identify_conflicts(req: DateRequest, partner_pref: Any) -> List[str]:
        """
        Identifies meaningful differences between Initiator and Partner preferences.
        Must be called before generating a DatePlan to ensure compromises are handled.
        """
        conflicts = []
        
        # 1. Budget Conflict (Threshold based)
        if partner_pref.budget < (req.budget * 0.7):
            conflicts.append(f"Budget gap: {req.initiator_name} suggested ${req.budget}, but {partner_pref.name} prefers ${partner_pref.budget}")
        elif req.budget < (partner_pref.budget * 0.7):
            conflicts.append(f"Budget gap: {partner_pref.name} suggested ${partner_pref.budget}, but {req.initiator_name} prefers ${req.budget}")
        
        # 2. Vibe Conflict
        if req.vibe.lower().strip() != partner_pref.vibe.lower().strip():
            conflicts.append(f"Vibe mismatch: {req.vibe} vs {partner_pref.vibe}")
            
        # 3. Activity Level Conflict
        if req.activity_level.lower().strip() != partner_pref.activity_level.lower().strip():
            conflicts.append(f"Energy levels: One prefers {req.activity_level} while the other prefers {partner_pref.activity_level}")

        # 4. Travel Preference Conflict
        if req.travel_preference.lower().strip() != partner_pref.travel_preference.lower().strip():
            conflicts.append(f"Travel distance: {req.initiator_name} prefers {req.travel_preference}, {partner_pref.name} prefers {partner_pref.travel_preference}")

        # 5. Dietary Restrictions (Checking for potential overlaps/exclusions)
        # If one has restrictions the other doesn't mention, it's a planning priority/conflict
        i_diet = {d.lower().strip() for d in req.dietary_preferences}
        p_diet = {d.lower().strip() for d in partner_pref.dietary_preferences}
        if i_diet != p_diet and (i_diet or p_diet):
            unique_diets = list(i_diet ^ p_diet)
            conflicts.append(f"Dietary alignment needed: Special requirements for {', '.join(unique_diets)}")
            
        return conflicts

    @staticmethod
    def calculate_match_score(shared: List[str], conflicts: List[str]) -> int:
        base_score = 70
        score = base_score + (len(shared) * 10) - (len(conflicts) * 15)
        return max(0, min(100, score))

    @staticmethod
    def calculate_chemistry_score(match_score: int, intention: str, vibe: str) -> int:
        """
        Calculates ChemistryScore based on compatibility and emotional suitability.
        Must be called AFTER calculate_match_score.
        """
        # Chemistry is influenced by how well the vibe matches the intention
        score = match_score
        
        high_chemistry_pairings = {
            "anniversary": ["romantic", "cozy"],
            "first date": ["relaxed", "playful", "low-pressure"],
            "surprise date": ["adventurous", "playful"]
        }
        
        intention_key = intention.lower().strip()
        vibe_key = vibe.lower().strip()
        
        if intention_key in high_chemistry_pairings:
            if vibe_key in high_chemistry_pairings[intention_key]:
                score += 15
            else:
                score -= 5
                
        return max(0, min(100, score))

    @staticmethod
    def create_shared_profile(req: DateRequest, p_pref: PartnerPreference) -> SharedPreferenceProfile:
        """
        Combines DateRequest and PartnerPreference into a SharedPreferenceProfile.
        """
        if not req or not p_pref:
            raise ValueError("Both DateRequest and PartnerPreference are required to create a profile.")

        combined_diet = list(set(req.dietary_preferences + p_pref.dietary_preferences))
        combined_avoid = list(set(req.avoided_activities + p_pref.avoided_activities))
        
        # Profile uses the lower budget to ensure suitability for both
        budget_limit = min(req.budget, p_pref.budget)
        
        primary_vibe = req.vibe if req.vibe == p_pref.vibe else f"{req.vibe} / {p_pref.vibe}"
        agreed_travel = req.travel_preference if req.travel_preference == p_pref.travel_preference else f"{req.travel_preference} / {p_pref.travel_preference}"

        return SharedPreferenceProfile(
            initiator_name=req.initiator_name,
            partner_name=p_pref.name,
            location=req.location,
            shared_interests=req.shared_interests,
            combined_dietary_reqs=combined_diet,
            combined_avoided_activities=combined_avoid,
            primary_vibe=primary_vibe,
            travel_preference=agreed_travel,
            budget_limit=budget_limit,
            match_score=req.match_score,
            chemistry_score=req.chemistry_score,
            match_summary=req.match_summary,
            date_persona=NarrativeGenerator.generate_date_persona(req.shared_interests, primary_vibe, req.activity_level),
            compromise_explanation=NarrativeGenerator.generate_compromise_explanation(req.conflicts),
            experience=NarrativeGenerator.generate_date_experience(req.shared_interests, primary_vibe, req.location)
        )