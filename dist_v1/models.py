from dataclasses import dataclass, field
from typing import List, Optional
import uuid

@dataclass
class PartnerPreference:
    partner_name: str = ""
    date_time_pref: str = ""
    interests: List[str] = field(default_factory=list)
    vibe: str = ""
    activity_level: str = ""
    travel_preference: str = ""
    dietary_pref: List[str] = field(default_factory=list)
    to_avoid: str = ""

@dataclass
class DateRequest:
    request_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    initiator_name: str = ""
    location: str = ""
    date_time_pref: str = ""  # Simplified for MVP
    interests: List[str] = field(default_factory=list)
    intention: str = ""
    vibe: str = ""
    relationship_stage: str = ""
    activity_level: str = ""
    dietary_pref: List[str] = field(default_factory=list)
    travel_preference: str = ""
    budget: float = 0.0
    status: str = "pending_partner" # pending_partner, completed
    partner_pref: Optional[PartnerPreference] = None
    shared_profile: Optional['SharedPreferenceProfile'] = None

    def generate_invitation_message(self, base_url: str) -> str:
        """
        Generates the shareable invitation message for the PartnerInputRequest.
        """
        if not base_url.endswith('/'):
            base_url += '/'
        join_url = f"{base_url}join/{self.request_id}"
        return (
            f"Hey! I'm using Chemistry Planner to organize our next date. "
            f"I've set the vibe as '{self.vibe}' in {self.location}. "
            f"Click the link to add your preferences so we can find the perfect spot: {join_url}"
        )

@dataclass
class Activity:
    name: str
    category: str
    vibe: str
    estimated_cost: float
    description: str
    match_explanation: str = ""

@dataclass
class PlaceResult:
    name: str
    rating: float
    address: str
    tags: List[str]

@dataclass
class EventResult:
    title: str
    time: str
    venue: str
    description: str

@dataclass
class TravelEstimate:
    from_activity: str
    to_activity: str
    mode: str
    duration_minutes: int

@dataclass
class DatePlan:
    plan_id: str
    activities: List[Activity]
    travel_estimates: List[TravelEstimate]
    total_budget_estimate: float
    charm_line: str
    chemistry_score: int
    compromise_explanation: str = ""
    nearby_places: List[PlaceResult] = field(default_factory=list)
    local_events: List[EventResult] = field(default_factory=list)

@dataclass
class SharedPreferenceProfile:
    combined_interests: List[str] = field(default_factory=list)
    combined_dietary_restrictions: List[str] = field(default_factory=list)
    primary_vibe: str = ""
    target_budget: float = 0.0
    shared_location: str = ""
    compromise_explanation: str = ""
    generated_plan: Optional[DatePlan] = None
    backup_plan: Optional[DatePlan] = None