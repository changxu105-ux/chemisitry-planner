"""
This module contains the HTML body fragments specifically for the itinerary display
of the Chemistry Planner.
"""

PLAN_BODY_FRAGMENT = """
    <h1>Chemistry Planner: The Itinerary</h1>
    <div class="chemistry-score-container" style="background: #f0f9ff; border: 2px solid #007bff; padding: 15px; border-radius: 10px; text-align: center; margin-bottom: 20px;">
        <span style="font-size: 1.2em; color: #0056b3; font-weight: bold;">Chemistry Score</span>
        <div style="font-size: 2.5em; color: #007bff; font-weight: 800;">{{ plan.chemistry_score }}%</div>
        <small style="color: #666;">How well this date aligns with both your interests!</small>
    </div>
    {% if plan.compromise_explanation %}
    <p class="compromise" style="background-color: #e9ecef; padding: 10px; border-radius: 5px; border-left: 5px solid #007bff;">
        <strong>The Compromise:</strong> {{ plan.compromise_explanation }}
    </p>
    {% endif %}
    <div class="charm-line-container" style="margin: 20px 0; text-align: center; font-style: italic; color: #495057; font-size: 1.1em;">
        "{{ plan.charm_line }}"
    </div>

    <div style="text-align: center;">
        <button class="copy-btn" onclick="copyPlanToClipboard()">Copy Itinerary to Clipboard</button>
    </div>
    
    <div id="plain-text-plan" style="display: none;">
        DATE PLAN: {{ plan.charm_line }}
        Chemistry Score: {{ plan.chemistry_score }}%
        {% for i in range(plan.activities|length) %}
        Stop {{ i+1 }}: {{ plan.activities[i].name }} ({{ plan.activities[i].description }})
        {% endfor %}
        Total Estimate: ${{ plan.total_budget_estimate }}
    </div>
    
    <h3>Your Schedule:</h3>
    {% for i in range(plan.activities|length) %}
        <div class="activity-card">
            <strong>Stop {{ i+1 }}: {{ plan.activities[i].name }}</strong> ({{ plan.activities[i].category }})<br>
            <small>Vibe: {{ plan.activities[i].vibe }} | Est. Cost: ${{ plan.activities[i].estimated_cost }}</small>
            <p>{{ plan.activities[i].description }}</p>
            <p style="font-style: italic; color: #28a745; font-size: 0.9em;">✨ {{ plan.activities[i].match_explanation }}</p>
        </div>
        
        {% if i < plan.travel_estimates|length %}
            <div class="travel-info" style="margin: 10px 0 10px 30px; font-weight: bold; color: #555;">
                <span style="font-size: 1.2em;">↓</span> 
                {{ plan.travel_estimates[i].duration_minutes }} min travel via {{ plan.travel_estimates[i].mode }}
            </div>
        {% endif %}
    {% endfor %}

    <hr>
    <p class="budget">Estimated Total Cost: ${{ plan.total_budget_estimate }}</p>
    <p>Location: {{ location }}</p>

    {% if plan.local_events %}
    <div class="extras-section">
        <h3>Happening Nearby:</h3>
        <ul>
        {% for event in plan.local_events %}
            <li><strong>{{ event.title }}</strong> at {{ event.venue }} ({{ event.time }})<br><small>{{ event.description }}</small></li>
        {% endfor %}
        </ul>
    </div>
    {% endif %}

    {% if plan.nearby_places %}
    <div class="extras-section">
        <h3>Places You Might Like:</h3>
        <ul>
        {% for place in plan.nearby_places %}
            <li><strong>{{ place.name }}</strong> - ⭐ {{ place.rating }}<br><small>{{ place.address }} | {{ place.tags|join(', ') }}</small></li>
        {% endfor %}
        </ul>
    </div>
    {% endif %}

    {% if backup_plan %}
    <hr>
    <h2 style="color: #6c757d;">Backup Plan (Weather-Safe Alternative)</h2>
    <div class="charm-line-container" style="margin: 15px 0; font-style: italic; color: #6c757d;">
        "{{ backup_plan.charm_line }}"
    </div>
    {% for i in range(backup_plan.activities|length) %}
        <div class="activity-card" style="border-left-color: #6c757d; background: #f8f9fa;">
            <strong>Stop {{ i+1 }}: {{ backup_plan.activities[i].name }}</strong> ({{ backup_plan.activities[i].category }})<br>
            <p>{{ backup_plan.activities[i].description }}</p>
        </div>
    {% endfor %}
    <p class="budget">Estimated Backup Cost: ${{ backup_plan.total_budget_estimate }}</p>
    {% endif %}

    <br><a href="/">Plan another date</a>
"""