from typing import List, Tuple, Optional, Dict
from models import DateRequest, DateTimePreference, PartnerPreference, SharedPreferenceProfile, DatePlan
from logic_preference import PreferenceAnalyzer
from logic_narrative import NarrativeGenerator
from logic_itinerary import ItineraryGenerator

class ValidationService:
    @staticmethod
    def validate_date_request(data: Dict) -> List[str]:
        errors = []
        if not data.get('location', '').strip():
            errors.append("Location is required.")
        if not data.get('date'):
            errors.append("A specific date is required.")
        if not data.getlist('interests'):
            errors.append("Please select at least one interest.")
        
        try:
            budget = int(data.get('budget', 0))
            if budget <= 0:
                errors.append("Please provide a valid budget greater than 0.")
        except (ValueError, TypeError):
            errors.append("Please provide a valid numeric budget.")
            
        return errors

    @staticmethod
    def validate_partner_input(data: Dict) -> List[str]:
        errors = []
        if not data.get('partner_name', '').strip():
            errors.append("Name is required.")
        if not data.getlist('interests'):
            errors.append("Please select at least one interest.")
        
        try:
            budget = int(data.get('budget', 0))
            if budget <= 0:
                errors.append("Please provide a valid budget.")
        except (ValueError, TypeError):
            errors.append("Budget must be a number.")
            
        return errors

class DatePlanningService:
    @staticmethod
    def create_date_request(form_data: Dict) -> DateRequest:
        dt_pref = DateTimePreference(
            preferred_date=form_data.get('date', ''),
            time_window=form_data.get('time_window', 'evening'),
            duration_hours=int(form_data.get('duration', 2)),
            flexibility=form_data.get('flexibility', 'flexible')
        )

        return DateRequest(
            initiator_name=form_data.get('initiator_name', 'Someone'),
            location=form_data.get('location', '').strip(),
            date_time=dt_pref,
            interests=form_data.getlist('interests'),
            intention=form_data.get('intention', 'casual catch-up'),
            vibe=form_data.get('vibe', 'relaxed'),
            relationship_stage=form_data.get('relationship_stage', 'getting to know each other'),
            activity_level=form_data.get('activity_level', 'moderate'),
            travel_preference=form_data.get('travel_preference', 'short walk'),
            budget=int(form_data.get('budget', 50)),
            dietary_preferences=form_data.getlist('dietary_preferences'),
            avoided_activities=form_data.getlist('avoided_activities')
        )

    @staticmethod
    def process_partner_submission(req: DateRequest, form_data: Dict) -> None:
        p_pref = PartnerPreference(
            name=form_data.get('partner_name', 'Partner').strip(),
            preferred_date=form_data.get('date', ''),
            time_window=form_data.get('time_window', 'evening'),
            interests=form_data.getlist('interests'),
            vibe=form_data.get('vibe', 'relaxed'),
            activity_level=form_data.get('activity_level', 'moderate'),
            travel_preference=form_data.get('travel_preference', 'short_walk'),
            dietary_preferences=form_data.getlist('dietary_preferences'),
            avoided_activities=form_data.getlist('avoided_activities'),
            budget=int(form_data.get('budget', 0))
        )

        req.partner_pref = p_pref
        req.shared_interests = PreferenceAnalyzer.calculate_shared_interests(req.interests, p_pref.interests)
        req.conflicts = PreferenceAnalyzer.identify_conflicts(req, p_pref)
        req.match_score = PreferenceAnalyzer.calculate_match_score(req.shared_interests, req.conflicts)
        req.chemistry_score = PreferenceAnalyzer.calculate_chemistry_score(
            req.match_score, req.intention, req.vibe
        )
        
        combined_avoided = list(set(req.avoided_activities + p_pref.avoided_activities))
        req.match_summary = NarrativeGenerator.generate_summary(
            shared=req.shared_interests,
            conflicts=req.conflicts,
            partner_name=p_pref.name,
            intention=req.intention,
            activity_level=req.activity_level,
            budget=min(req.budget, p_pref.budget),
            travel=req.travel_preference,
            avoided=combined_avoided
        )
        
        req.shared_profile = PreferenceAnalyzer.create_shared_profile(req, p_pref)
        req.primary_plan = ItineraryGenerator.generate_primary_plan(req.shared_profile)
        req.backup_plan = ItineraryGenerator.generate_backup_plan(req.shared_profile, req.primary_plan.activities)