from dataclasses import dataclass
from typing import List, Optional

@dataclass
class PartnerPreference:
    partner_name: str
    date_time: str
    interests: List[str]
    vibe: str
    activity_level: str
    travel_pref: str
    budget: int
    avoided_activities: List[str]
    dietary_pref: str

    def validate(self):
        errors = []
        if not self.partner_name or not self.partner_name.strip():
            errors.append("Partner name is required.")
        if not self.interests:
            errors.append("At least one interest is required.")
        if self.budget is None or self.budget < 0:
            errors.append("A valid budget is required.")
        
        if errors:
            return False, "Partner Validation failed: " + " | ".join(errors)
        return True, ""

@dataclass
class SharedPreferenceProfile:
    shared_interests: List[str]
    conflicts: List[str]
    match_score: int
    chemistry_score: int
    match_summary: str
    compromise_explanation: str
    combined_avoided_activities: List[str]
    agreed_budget: int
    combined_dietary_prefs: List[str]
    agreed_vibe: str
    initiator_interests: List[str]
    initiator_name: str
    date_intention: str

@dataclass
class DateRequest:
    initiator_name: str
    location: str
    date_time: str
    duration: str
    interests: List[str]
    intention: str
    vibe: str
    budget: int
    travel_pref: str
    avoided_activities: List[str]
    relationship_stage: str
    activity_level: str
    dietary_pref: str
    partner_prefs: Optional[PartnerPreference] = None
    shared_profile: Optional[SharedPreferenceProfile] = None

    def validate(self):
        """
        Validates that the request contains all mandatory fields.
        Returns (is_valid, error_message).
        """
        errors = []
        if not self.location or self.location.strip() == "Unknown":
            errors.append("Location is required.")
        if not self.date_time or not self.date_time.strip():
            errors.append("Date & Time Preference is required.")
        if self.budget is None or self.budget <= 0:
            errors.append(f"Valid Budget is required (provided: {self.budget}).")
        if not self.interests or len(self.interests) == 0:
            errors.append("At least one Interest must be selected.")

        if errors:
            return False, "Validation failed: " + " | ".join(errors)
        return True, ""