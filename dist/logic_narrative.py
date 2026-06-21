from typing import List
from models import DateExperience

class NarrativeGenerator:
    """
    Handles the generation of natural language summaries and explanations 
    for the dating preferences and match results.
    """

    @staticmethod
    def generate_summary(
        shared: List[str], 
        conflicts: List[str], 
        partner_name: str,
        intention: str,
        activity_level: str,
        budget: int,
        travel: str,
        avoided: List[str]
    ) -> str:
        """
        Creates a comprehensive PreferenceMatchSummary string.
        """
        parts = []
        
        # Context/Intention
        parts.append(f"For this {intention}, we've found a great path forward.")

        # Interests
        if shared:
            parts.append(f"You both share an interest in {', '.join(shared)}.")
        else:
            parts.append("While your specific interests differ, we'll find something new for both of you.")

        # Vibe & Activity
        parts.append(f"We're aiming for a {activity_level} pace with a {travel} travel style.")

        # Budget & Constraints
        parts.append(f"Planning within a ${budget} budget.")
        if avoided:
            parts.append(f"We will strictly avoid: {', '.join(avoided)}.")

        # Conflict summary
        if conflicts:
            parts.append(f"Note: We'll balance some differences regarding {conflicts[0].split(':')[0].lower()}.")
        else:
            parts.append("Your preferences are in perfect sync!")

        return " ".join(parts)

    @staticmethod
    def generate_date_persona(shared_interests: List[str], vibe: str, activity_level: str) -> str:
        """
        Generates a DatePersona from the SharedPreferenceProfile.
        """
        vibe_lower = vibe.lower()
        activity_lower = activity_level.lower()
        
        # Determine prefix based on activity level
        if "active" in activity_lower or "high" in activity_lower:
            prefix = "The High-Energy"
        elif "relaxed" in activity_lower or "low" in activity_lower:
            prefix = "The Easy-Going"
        else:
            prefix = "The Balanced"

        # Determine core identity based on interests and vibe
        identity = "Explorers"
        if any(i in ["art", "culture", "museums", "books"] for i in shared_interests):
            identity = "Culture Vultures"
        elif any(i in ["food", "dining", "markets"] for i in shared_interests):
            identity = "Foodie Duo"
        elif "romantic" in vibe_lower:
            identity = "Dreamers"
        elif "playful" in vibe_lower:
            identity = "Game-Changers"
        elif "adventurous" in vibe_lower:
            identity = "Thrill-Seekers"

        return f"{prefix} {identity}"

    @staticmethod
    def generate_date_narrative(profile: 'SharedPreferenceProfile', plan: 'DatePlan') -> str:
        """
        Generates a personalized story (DateNarrative) explaining how the activities connect together.
        """
        if not plan.activities or len(plan.activities) < 3:
            return "Your date unfolds across the city, blending your shared interests into a single, seamless story."

        a1, a2, a3 = plan.activities[0], plan.activities[1], plan.activities[2]
        
        intro = f"Your journey as {profile.date_persona} starts at {a1.name}. This sets the stage with a {a1.vibe} atmosphere. "
        mid = f"{a1.transition_note} Once at {a2.name}, the {a2.vibe} energy deepens your shared experience. "
        outro = f"{a2.transition_note} Finally, reaching {a3.name} provides a perfect conclusion, tying the whole {profile.primary_vibe} day together."

        return intro + mid + outro

    @staticmethod
    def generate_date_experience(shared_interests: List[str], vibe: str, location: str) -> DateExperience:
        """
        Generates a memorable themed DateExperience before activity generation.
        Implements LLMDatePlan requirement for memorable themes.
        """
        interests_str = ", ".join(shared_interests) if shared_interests else "shared exploration"
        
        # Memorable Theme Mapping logic (simulating LLM creativity)
        theme_templates = {
            "romantic": "A Star-Crossed {interest} Affair",
            "playful": "The Great {interest} Caparison",
            "adventurous": "The {interest} Expedition",
            "cozy": "A Hidden {interest} Sanctuary",
            "cultural": "The {interest} Odyssey",
            "relaxed": "The {interest} Drift"
        }
        
        main_interest = shared_interests[0].capitalize() if shared_interests else "Discovery"
        vibe_key = vibe.lower().split('/')[0].strip() # Handle combined vibes
        
        template = theme_templates.get(vibe_key, "The {interest} {vibe} Connection")
        title = template.format(interest=main_interest, vibe=vibe.capitalize())
        
        # Append location for context
        title = f"{title} in {location}"
        
        description = (
            f"An immersive experience in {location} designed to celebrate your connection through {interests_str}. "
            f"The focus is on maintaining a {vibe} atmosphere while exploring the best the local scene has to offer."
        )
        
        return DateExperience(title=title, description=description)

    @staticmethod
    def generate_compromise_explanation(conflicts: List[str]) -> str:
        """
        Creates a CompromiseExplanation based on identified PreferenceConflict items.
        """
        if not conflicts:
            return "No compromises needed—you're perfectly aligned!"

        explanations = []
        for conflict in conflicts:
            c_lower = conflict.lower()
            if "budget gap" in c_lower:
                explanations.append("We've set a budget limit that respects both comfort levels.")
            elif "vibe mismatch" in c_lower:
                explanations.append("We've blended your preferred moods for a balanced atmosphere.")
            elif "energy levels" in c_lower:
                explanations.append("The pace is set to ensure neither of you feels rushed or under-stimulated.")
            elif "travel distance" in c_lower:
                explanations.append("We've picked a central location to keep travel fair for both.")
            elif "dietary alignment" in c_lower:
                explanations.append("All selected venues have options catering to your combined dietary needs.")
        
        if not explanations:
            return "We've carefully balanced your different preferences to find a middle ground."
            
        return " ".join(explanations)