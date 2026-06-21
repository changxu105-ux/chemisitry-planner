from dataclasses import dataclass, field
from typing import List, Optional
import uuid

@dataclass
class DateTimePreference:
    preferred_date: str
    time_window: str
    duration_hours: int
    flexibility: str  # e.g., "strict", "flexible"

@dataclass
class PartnerPreference:
    name: str
    preferred_date: str
    time_window: str
    interests: List[str]
    vibe: str
    activity_level: str
    travel_preference: str
    dietary_preferences: List[str]
    avoided_activities: List[str]
    budget: int

@dataclass
class DateExperience:
    title: str
    description: str

@dataclass
class SharedPreferenceProfile:
    initiator_name: str
    partner_name: str
    location: str
    shared_interests: List[str]
    combined_dietary_reqs: List[str]
    combined_avoided_activities: List[str]
    primary_vibe: str
    travel_preference: str
    budget_limit: int
    match_score: int
    chemistry_score: int
    match_summary: str
    date_persona: str = ""
    compromise_explanation: str = ""
    experience: Optional[DateExperience] = None

@dataclass
class Activity:
    name: str
    activity_type: str
    vibe: str
    estimated_cost: int
    travel_time_to_next: str
    why_it_fits: str = ""
    transition_note: str = ""

@dataclass
class DatePlan:
    theme: str
    activities: List[Activity]
    total_budget_estimate: int
    why_this_plan: str
    charm_line: str
    narrative: str = ""

@dataclass
class DateRequest:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    initiator_name: str = ""
    location: str = ""
    date_time: Optional[DateTimePreference] = None
    interests: List[str] = field(default_factory=list)
    intention: str = ""  # The 'Why'
    vibe: str = ""  # The 'How' (Mood)
    relationship_stage: str = "" 
    activity_level: str = ""
    travel_preference: str = ""  # The 'How' (Movement)
    budget: int = 0
    dietary_preferences: List[str] = field(default_factory=list)
    avoided_activities: List[str] = field(default_factory=list)  # The 'What' (to avoid)
    partner_id: Optional[str] = None
    invitation_message: str = ""
    partner_pref: Optional[PartnerPreference] = None
    shared_interests: List[str] = field(default_factory=list)
    conflicts: List[str] = field(default_factory=list)
    match_score: int = 0
    chemistry_score: int = 0
    match_summary: str = ""
    shared_profile: Optional[SharedPreferenceProfile] = None
    primary_plan: Optional[DatePlan] = None
    backup_plan: Optional[DatePlan] = None