import os
import json
import requests
import logging
from mock_data import get_mock_weather, get_mock_places, get_mock_events
from prompt_factory import build_llm_prompt
from scoring_utils import BUDGET_MAP, calculate_chemistry_score, add_travel_estimates

# Configure logging for debugging and production monitoring
logger = logging.getLogger(__name__)

class PlanGenerator:
    """Specialized logic for generating Date Plans using rules or LLMs."""

    def generate_rule_based_plan(self, profile):
        """Fallback logic if no LLM key is provided or if LLM fails."""
        chem_score = calculate_chemistry_score(profile)
        location = profile.get('location', 'Unknown')
        places = get_mock_places(location)
        events = get_mock_events(location)
        weather = get_mock_weather(location)
        
        vibe = profile.get('vibe', 'pleasant')
        activity_level = profile.get('activity_level', 'moderate')
        travel_pref = profile.get('travel_preference', 'Moderate')

        weather_condition = weather.get("condition", "Clear")
        is_rainy = "Rain" in weather_condition
        is_sunny = weather_condition in ["Clear", "Sunny"]
        
        budget_limit_str = profile.get('budget', '$$$')
        limit_val = BUDGET_MAP.get(budget_limit_str, 3)
        
        # Implement :AdditionalFunctionality: Avoid activities explicitly mentioned
        avoid_list = [a.strip().lower() for a in profile.get('avoidances', '').split(',') if a.strip()]
        
        def is_avoided(item):
            text = f"{item.get('name', '')} {item.get('category', '')}".lower()
            return any(avoid_term in text for avoid_term in avoid_list)

        affordable_places = [
            p for p in places 
            if BUDGET_MAP.get(p.get('cost'), 0) <= limit_val and not is_avoided(p)
        ]
        target_pool = affordable_places if len(affordable_places) >= 3 else places

        shared_interests = [si.lower() for si in profile.get('shared_interests', [])]

        if is_sunny:
            outdoor_activities = [p for p in target_pool if p['category'] in ['nature']]
            event_activities = [{"name": e['name'], "category": "event", "cost": "Varies"} for e in events]
            other_activities = [p for p in target_pool if p['category'] not in ['nature']]
            candidate_pool = (outdoor_activities + event_activities + other_activities)
        elif not is_rainy:
            candidate_pool = target_pool
        else:
            candidate_pool = [p for p in target_pool if p['category'] in ['food', 'cafe', 'culture', 'entertainment']]
            if len(candidate_pool) < 3:
                candidate_pool = target_pool

        # Prioritize Shared Interests: move activities matching shared interests to the front
        shared_match = [p for p in candidate_pool if p.get('category', '').lower() in shared_interests]
        non_shared = [p for p in candidate_pool if p.get('category', '').lower() not in shared_interests]
        
        primary_pool = (shared_match + non_shared)[:3]

        for act in primary_pool:
            act['notes'] = f"Matches your {vibe} vibe and {budget_limit_str} budget."

        primary_activities = add_travel_estimates(primary_pool[:3], travel_pref)

        primary_plan = {
            "title": f"A {vibe} ({activity_level} activity) day in {location}",
            "activities": primary_activities,
            "weather_summary": weather,
            "chemistry_score": chem_score,
            "budget_estimate": budget_limit_str,
            "compromise_explanation": profile.get('compromise_explanation'),
            "charm_line": "Sometimes the simplest plans are the most romantic.",
            "is_llm": False
        }

        backup_pool = [p for p in target_pool if p['category'] in ['food', 'cafe', 'culture', 'entertainment']]
        if len(backup_pool) < 3:
            backup_pool = target_pool[:3]
        
        for act in backup_pool:
            act['notes'] = "Selected for being a great indoor option."

        backup_activities = add_travel_estimates(backup_pool[:3], travel_pref)

        backup_plan = {
            "title": f"Weather-Safe Alternative in {location}",
            "activities": backup_activities,
            "weather_summary": weather,
            "chemistry_score": max(0, chem_score - 10),
            "budget_estimate": budget_limit_str,
            "charm_line": "Rain or shine, we've got you covered.",
            "is_llm": False
        }
        return primary_plan, backup_plan

    def generate_llm_plan(self, profile):
        """
        Integrates with OpenAI-compatible API to generate personalized plans.
        Falls back to rule-based on any failure.
        """
        api_key = os.getenv('CHEMISTRY_LLM_API_KEY')
        if not api_key:
            logger.info("No LLM API key found. Falling back to rule-based generator.")
            return self.generate_rule_based_plan(profile)

        location = profile.get('location', 'Unknown')
        weather = get_mock_weather(location)
        places = get_mock_places(location)
        events = get_mock_events(location)
        
        prompt_text = build_llm_prompt(profile, weather, places, events)
        
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "gpt-3.5-turbo",
            "messages": [
                {"role": "system", "content": "You are a romantic date planner that outputs only valid JSON."},
                {"role": "user", "content": prompt_text}
            ],
            "response_format": {"type": "json_object"},
            "temperature": 0.7
        }

        try:
            response = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers=headers,
                json=payload,
                timeout=15
            )
            response.raise_for_status()
            
            res_data = response.json()
            content = res_data['choices'][0]['message']['content']
            plan_json = json.loads(content)
            
            # Extract plans from the structured JSON response
            primary = plan_json.get("primary_plan")
            backup = plan_json.get("backup_plan")
            
            # Ensure essential metadata is attached even if LLM missed it
            for p in [primary, backup]:
                if p:
                    p['is_llm'] = True
                    p['weather_summary'] = weather
                    if 'chemistry_score' not in p:
                        p['chemistry_score'] = calculate_chemistry_score(profile)
                    if not p.get('compromise_explanation'):
                        p['compromise_explanation'] = profile.get('compromise_explanation')

            return primary, backup

        except Exception as e:
            logger.error(f"LLM Generation failed: {str(e)}. Detailed info: API_KEY_SET={bool(api_key)}, PROMPT_LEN={len(prompt_text)}")
            # Robust fallback to rule-based system
            return self.generate_rule_based_plan(profile)