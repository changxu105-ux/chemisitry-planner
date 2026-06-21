"""
This module contains shared CSS styles for the Chemistry Planner templates.
"""

COMMON_STYLE = """
    body { font-family: sans-serif; line-height: 1.6; max-width: 800px; margin: 0 auto; padding: 20px; }
    label { font-weight: bold; }
    .error { color: red; }
    .success { color: green; }
"""

CREATE_STYLE = COMMON_STYLE + """
    .invite-box { border: 2px solid #007bff; padding: 15px; margin-top: 20px; background-color: #f8f9fa; }
"""

JOIN_STYLE = COMMON_STYLE + """
    .completed-box { background: #e9ecef; padding: 15px; border-radius: 5px; }
"""

PLAN_STYLE = COMMON_STYLE + """
    .activity-card { border-left: 5px solid #007bff; padding: 15px; margin: 15px 0; background: #fdfdfd; box-shadow: 2px 2px 5px #eee; }
    .travel-info { font-style: italic; color: #666; margin-left: 20px; }
    .score { font-size: 1.5em; font-weight: bold; color: #d63384; }
    .budget { font-weight: bold; color: #198754; }
    .copy-btn { background-color: #007bff; color: white; border: none; padding: 10px 20px; border-radius: 5px; cursor: pointer; font-weight: bold; margin-bottom: 20px; }
    .copy-btn:hover { background-color: #0056b3; }
"""