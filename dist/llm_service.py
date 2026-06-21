"""
Optional LLM-backed enhancement for date plan narratives.

Reads an API key from OPENAI_API_KEY or CHEMISTRY_LLM_API_KEY. If neither is set,
or the call/parse fails for any reason, enhance_date_plan() returns None and callers
keep their existing rule-based narrative content. No API key is ever hardcoded here.
"""
import json
import os
from typing import Any, Dict, List, Optional

API_KEY = os.environ.get('OPENAI_API_KEY') or os.environ.get('CHEMISTRY_LLM_API_KEY')
MODEL = os.environ.get('CHEMISTRY_LLM_MODEL', 'gpt-4o-mini')
REQUEST_TIMEOUT_SECONDS = 8

REQUIRED_TEXT_FIELDS = ['date_theme', 'date_narrative', 'why_this_plan', 'charm_line']


def is_available() -> bool:
    """Whether an LLM API key is configured."""
    return bool(API_KEY)


def _system_prompt() -> str:
    return (
        "You are the creative copywriter for Chemistry Planner, a date-planning app. "
        "Given structured preference and itinerary data as JSON, write warm, specific, "
        "non-generic copy for a couple's date plan. Respond with ONLY a JSON object (no "
        "markdown fences, no commentary) matching exactly this schema: "
        '{"date_theme": string, "date_narrative": string, "why_this_plan": string, '
        '"charm_line": string, "activity_explanations": {"<activity name>": string}}. '
        "activity_explanations must contain exactly one entry per activity name given in "
        "the input, each 1-2 sentences on why that stop fits this specific couple."
    )


def _build_user_prompt(profile, plan, is_backup: bool) -> str:
    context = {
        "initiator_name": profile.initiator_name,
        "partner_name": profile.partner_name,
        "location": profile.location,
        "shared_interests": profile.shared_interests,
        "vibe": profile.primary_vibe,
        "travel_preference": profile.travel_preference,
        "budget_limit": profile.budget_limit,
        "couple_persona": profile.date_persona,
        "is_weather_backup_plan": is_backup,
        "activities": [
            {
                "name": a.name,
                "type": a.activity_type,
                "vibe": a.vibe,
                "estimated_cost": a.estimated_cost,
            }
            for a in plan.activities
        ],
    }
    return json.dumps(context)


def _parse_response(content: str, activity_names: List[str]) -> Optional[Dict[str, Any]]:
    data = json.loads(content)
    if not isinstance(data, dict):
        return None
    if not all(isinstance(data.get(field), str) and data.get(field).strip() for field in REQUIRED_TEXT_FIELDS):
        return None

    raw_explanations = data.get('activity_explanations')
    explanations = {}
    if isinstance(raw_explanations, dict):
        explanations = {
            name: value for name, value in raw_explanations.items()
            if name in activity_names and isinstance(value, str) and value.strip()
        }
    data['activity_explanations'] = explanations
    return data


def enhance_date_plan(profile, plan, is_backup: bool = False) -> Optional[Dict[str, Any]]:
    """
    Attempts to generate richer narrative copy for a DatePlan via an OpenAI-compatible LLM.

    Returns a dict with date_theme/date_narrative/why_this_plan/charm_line/activity_explanations
    on success, or None if no API key is configured, the openai package is unavailable, or the
    call/response fails validation. Intentionally swallows all exceptions (network errors, API
    errors, malformed JSON) so a flaky LLM call never breaks plan generation - callers should
    keep their already-computed rule-based content as the default and only overwrite it when
    this returns a non-None result.
    """
    if not is_available():
        return None

    try:
        from openai import OpenAI
    except ImportError:
        return None

    try:
        client = OpenAI(api_key=API_KEY)
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": _system_prompt()},
                {"role": "user", "content": _build_user_prompt(profile, plan, is_backup)},
            ],
            response_format={"type": "json_object"},
            temperature=0.8,
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
        content = response.choices[0].message.content
        activity_names = [a.name for a in plan.activities]
        return _parse_response(content, activity_names)
    except Exception:
        return None
