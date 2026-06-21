"""
This module contains the raw HTML string constants for the Chemistry Planner.
Refactored to externalize CSS styles.
"""

from style_constants import CREATE_STYLE, JOIN_STYLE, PLAN_STYLE
from html_fragments import CREATE_BODY_FRAGMENT, JOIN_BODY_FRAGMENT
from html_plan_fragments import PLAN_BODY_FRAGMENT

# Helper to wrap body content in standard HTML boilerplate
def _wrap_body(title, style, body_content):
    # We use double curly braces to escape them for the f-string, 
    # so they remain single curly braces in the final Jinja template string.
    return f"""<!DOCTYPE html>
<html>
<head>
    <title>{title}</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        {style}
    </style>
    <script>
        function copyPlanToClipboard() {{
            const planText = document.getElementById('plain-text-plan').innerText;
            navigator.clipboard.writeText(planText).then(function() {{
                alert('Itinerary copied to clipboard!');
            }}, function(err) {{
                console.error('Could not copy text: ', err);
            }});
        }}
    </script>
</head>
<body>
{body_content}
</body>
</html>
"""

# Template for the main index page (Date Request Creation)
CREATE_DATE_TEMPLATE = _wrap_body("Chemistry Planner", CREATE_STYLE, CREATE_BODY_FRAGMENT)

# Template for the partner response page
JOIN_DATE_TEMPLATE = _wrap_body("Join Date Plan", JOIN_STYLE, JOIN_BODY_FRAGMENT)

# Template for displaying the generated Date Plan
PLAN_DETAILS_TEMPLATE = _wrap_body("Your Date Plan", PLAN_STYLE, PLAN_BODY_FRAGMENT)