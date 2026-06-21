"""
This module contains the HTML body fragments for the Chemistry Planner.
By separating the body content from the page structure, we make the templates easier to manage.
"""

CREATE_BODY_FRAGMENT = """
    <h1>Chemistry Planner - Create a Date Request</h1>
    {% with messages = get_flashed_messages() %}
      {% if messages %}
        <ul>
          {% for msg in messages %}
            <li class="{{ 'error' if 'Error' in msg else 'success' }}">{{ msg }}</li>
          {% endfor %}
        </ul>
      {% endif %}
    {% endwith %}

    <form method="POST">
        <label>Your Name: <input type="text" name="initiator_name" required></label><br><br>
        <label>Location: 
            <select name="location">
                {% for loc in locations %}<option value="{{ loc }}">{{ loc }}</option>{% endfor %}
            </select>
        </label><br><br>
        <label>When: <input type="text" name="date_time" placeholder="e.g. Saturday Night"></label><br><br>
        <label>Intention: 
            <select name="intention">
                {% for i in intentions %}<option value="{{ i }}">{{ i }}</option>{% endfor %}
            </select>
        </label><br><br>
        <label>Vibe: 
            <select name="vibe">
                {% for v in vibes %}<option value="{{ v }}">{{ v }}</option>{% endfor %}
            </select>
        </label><br><br>
        <label>Relationship Stage: 
            <select name="relationship_stage">
                {% for stage in stages %}<option value="{{ stage }}">{{ stage }}</option>{% endfor %}
            </select>
        </label><br><br>
        <label>Activity Level: 
            <select name="activity_level">
                {% for level in activity_levels %}<option value="{{ level }}">{{ level }}</option>{% endfor %}
            </select>
        </label><br><br>
        <label>Travel Preference: 
            <select name="travel_preference">
                {% for tp in travel_prefs %}<option value="{{ tp }}">{{ tp }}</option>{% endfor %}
            </select>
        </label><br><br>
        <label>Interests:<br>
            {% for interest in interests %}
                <input type="checkbox" name="interests" value="{{ interest }}"> {{ interest }}<br>
            {% endfor %}
        </label><br>
        <label>Dietary Preferences:<br>
            {% for diet in dietary_prefs %}
                <input type="checkbox" name="dietary_pref" value="{{ diet }}"> {{ diet }}<br>
            {% endfor %}
        </label><br>
        <label>Budget ($): <input type="number" name="budget" value="100"></label><br><br>
        <button type="submit">Generate Invitation</button>
    </form>

    {% if invite_msg %}
    <div class="invite-box">
        <h3>Partner Input Request</h3>
        <p>Copy and share this invitation message with your partner:</p>
        <textarea style="width: 100%; height: 80px; padding: 10px;" readonly>{{ invite_msg }}</textarea>
    </div>
    {% endif %}
"""

JOIN_BODY_FRAGMENT = """
    <h1>Join Date Plan</h1>
    {% with messages = get_flashed_messages() %}
      {% if messages %}<p class="success">{{ messages[0] }}</p>{% endif %}
    {% endwith %}
    
    <p>You have been invited by <strong>{{ req.initiator_name }}</strong> for a date in <strong>{{ req.location }}</strong>!</p>
    
    {% if req.status == 'completed' %}
        <div class="completed-box">
            <h3>Preferences Received!</h3>
            <p>We have everything we need from both of you. The itinerary is being generated.</p>
        </div>
    {% else %}
        <form method="POST">
            <h3>Tell us your preferences:</h3>
            <label>Your Name: <input type="text" name="partner_name" required></label><br><br>
            <label>When works for you? <input type="text" name="date_time" placeholder="e.g. Saturday afternoon"></label><br><br>
            <label>Vibe: 
                <select name="vibe">
                    {% for v in vibes %}<option value="{{ v }}">{{ v }}</option>{% endfor %}
                </select>
            </label><br><br>
            <label>Activity Level: 
                <select name="activity_level">
                    {% for level in activity_levels %}<option value="{{ level }}">{{ level }}</option>{% endfor %}
                </select>
            </label><br><br>
            <label>Travel Preference: 
                <select name="travel_preference">
                    {% for tp in travel_prefs %}<option value="{{ tp }}">{{ tp }}</option>{% endfor %}
                </select>
            </label><br><br>
            <label>Interests:<br>
                {% for interest in interests %}
                    <input type="checkbox" name="interests" value="{{ interest }}"> {{ interest }}<br>
                {% endfor %}
            </label><br>
            <label>Dietary Preferences:<br>
                {% for diet in dietary_prefs %}
                    <input type="checkbox" name="dietary_pref" value="{{ diet }}"> {{ diet }}<br>
                {% endfor %}
            </label><br>
            <label>Anything to avoid? (e.g. loud music, seafood, long walks):<br>
                <textarea name="to_avoid" style="width:100%; height:50px;"></textarea>
            </label><br><br>
            <button type="submit">Submit Preferences</button>
        </form>
    {% endif %}
    <br><a href="/">Create a new date request</a>
    {% if req.status == 'completed' %}
    <br><br><a href="/plan/{{ req.request_id }}" style="padding:10px; background:#28a745; color:white; text-decoration:none; border-radius:5px;">View Your Date Plan</a>
    {% endif %}
"""