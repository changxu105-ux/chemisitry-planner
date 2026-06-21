from typing import List, Tuple, Optional, Dict
from models import DateRequest, DateTimePreference, PartnerPreference, SharedPreferenceProfile, DatePlan
from logic_preference import PreferenceAnalyzer
from logic_narrative import NarrativeGenerator
from logic_itinerary import ItineraryGenerator

NO_DIETARY_RESTRICTIONS_VALUE = 'no_restrictions'


def _clean_dietary_preferences(raw_values: List[str]) -> List[str]:
    """Strips the 'No restrictions' sentinel so it never acts as an actual restriction."""
    return [v for v in raw_values if v != NO_DIETARY_RESTRICTIONS_VALUE]


class ValidationService:
    @staticmethod
    def validate_date_request(data: Dict) -> List[str]:
        errors = []
        if not data.get('initiator_name', '').strip():
            errors.append("Please tell us your name so your partner knows who's planning.")
        if not data.get('location', '').strip():
            errors.append("Please enter a city or area for the date.")
        if not data.get('date'):
            errors.append("Please pick a date for your plan.")
        if not data.getlist('interests'):
            errors.append("Pick at least one interest so we can find activities you'll both enjoy.")

        try:
            budget = int(data.get('budget', 0))
            if budget <= 0:
                errors.append("Please enter a budget greater than $0.")
        except (ValueError, TypeError):
            errors.append("Budget needs to be a whole number, like 100.")

        try:
            duration = int(data.get('duration', 2))
            if duration <= 0:
                errors.append("Duration needs to be at least 1 hour.")
        except (ValueError, TypeError):
            errors.append("Duration needs to be a whole number of hours, like 2.")

        return errors

    @staticmethod
    def validate_partner_input(data: Dict) -> List[str]:
        errors = []
        if not data.get('partner_name', '').strip():
            errors.append("Please enter your name so your partner knows who responded.")
        if not data.get('date'):
            errors.append("Please pick a date that works for you.")
        if not data.getlist('interests'):
            errors.append("Pick at least one interest so we can find activities you'll both enjoy.")

        try:
            budget = int(data.get('budget', 0))
            if budget <= 0:
                errors.append("Please enter a budget greater than $0.")
        except (ValueError, TypeError):
            errors.append("Budget needs to be a whole number, like 100.")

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
            travel_preference=form_data.get('travel_preference', 'taxi'),
            budget=int(form_data.get('budget', 50)),
            dietary_preferences=_clean_dietary_preferences(form_data.getlist('dietary_preferences')),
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
            travel_preference=form_data.get('travel_preference', 'taxi'),
            dietary_preferences=_clean_dietary_preferences(form_data.getlist('dietary_preferences')),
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
