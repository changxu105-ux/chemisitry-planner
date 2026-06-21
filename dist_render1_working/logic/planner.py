from typing import Dict, Any, List
from .preferences import SharedPreferenceProfile
from .describer import PlanDescriber
from .itinerary_builder import ItineraryBuilder
from data.mock_data import MOCK_PLACES, MOCK_EVENTS, get_mock_weather

class DatePlanner:
    """
    Handles :DatePlan: generation based on identified preferences.
    """
    def __init__(self):
        self.describer = PlanDescriber()
        self.builder = ItineraryBuilder()

    def generate_plan(self, shared_profile: SharedPreferenceProfile, location: str = "Unknown", date_time: str = "") -> Dict[str, Any]:
        """
        Generates :DatePlan: and :BackupPlan: with specific :DateTheme: for each.
        Uses :WeatherCondition: to filter outdoor activities.
        """
        shared = shared_profile.shared_interests
        # Clean and normalize avoided activities for robust matching
        avoided = [a.lower().strip() for a in shared_profile.combined_avoided_activities if a.strip()]
        weather = get_mock_weather(location, date_time)
        # :App: should prioritize indoor :Activity: items when :WeatherCondition: is rainy.
        is_rainy = weather == "Rainy"
        is_weather_bad = weather not in ["Clear Sky", "Sunny"]
        
        def is_safe(item, force_indoor=False):
            # Defensive check for missing keys in mock data
            name = str(item.get('name', '') or item.get('title', '')).lower()
            vibe = str(item.get('vibe', 'unknown')).lower()
            atype = str(item.get('type', 'unknown')).lower()
            
            # Check avoided activities against name, vibe, and type
            for avoid_term in avoided:
                if avoid_term in name or avoid_term in vibe or avoid_term in atype:
                    return False
            
            # Use :WeatherCondition: to decide suitability
            if (is_weather_bad or force_indoor) and item.get('is_outdoor', False):
                return False
                
            return True

        # Filter mock data by Location to simulate "nearby" results
        location_query = location.lower()
        nearby_places = [p for p in MOCK_PLACES if location_query in p.get('location', '').lower()]
        nearby_events = [e for e in MOCK_EVENTS if location_query in e.get('location', '').lower()]

        # Fallback to all mock data if no location matches found (defensive)
        if not nearby_places and not nearby_events:
            nearby_places = MOCK_PLACES
            nearby_events = MOCK_EVENTS

        # Primary pools (Filtered by weather and preferences)
        # If rainy, we force indoor activities for the primary plan.
        pool = [p for p in nearby_places if is_safe(p, force_indoor=is_rainy)]
        events = [e for e in nearby_events if is_safe(e, force_indoor=is_rainy)]
        
        # Determine if we should prioritize outdoor activities
        is_sunny = weather in ["Clear Sky", "Sunny"]
        
        # Backup pools (Always indoor/weather-safe)
        backup_pool = [p for p in nearby_places if not p.get('is_outdoor', False) and is_safe(p)]
        
        primary_itinerary = self.builder.build(pool, events, shared, prioritize_outdoor=is_sunny, avoided=avoided, profile=shared_profile)
        backup_itinerary = self.builder.build(backup_pool, [], shared, prioritize_outdoor=False, avoided=avoided, profile=shared_profile)

        # Generate themes based on the selected activities and shared interests
        primary_theme = self.describer.generate_theme(primary_itinerary, shared, is_backup=False)
        backup_theme = self.describer.generate_theme(backup_itinerary, shared, is_backup=True)

        return {
            "primary": {
                "theme": primary_theme,
                "activities": primary_itinerary,
                "travel_estimates": self.builder.calculate_travel_times(primary_itinerary),
                "why_this_plan": self.describer.generate_why_this_plan(shared_profile, primary_itinerary, is_backup=False),
                "match_score": shared_profile.match_score,
                "chemistry_score": shared_profile.chemistry_score,
                "budget_estimate": sum(item.get('price', 0) for item in primary_itinerary),
                "charm_line": self.describer.generate_charm_line(primary_theme, shared_profile)
            },
            "backup": {
                "theme": backup_theme,
                "activities": backup_itinerary,
                "travel_estimates": self.builder.calculate_travel_times(backup_itinerary),
                "why_this_plan": self.describer.generate_why_this_plan(shared_profile, backup_itinerary, is_backup=True),
                "budget_estimate": sum(item.get('price', 0) for item in backup_itinerary)
            }
        }