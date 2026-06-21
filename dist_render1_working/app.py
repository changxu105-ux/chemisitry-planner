from flask import Flask, render_template, request, redirect, url_for
import uuid
from logic.preferences import DateRequest, PartnerPreference
from logic.analyzer import PreferenceAnalyzer
from logic.planner import DatePlanner

app = Flask(__name__)

# Temporary in-memory storage for the demo
requests_db = {}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/partner-input/<request_id>')
def partner_input(request_id):
    date_req = requests_db.get(request_id)
    if not date_req:
        return f"Error: Request {request_id} not found.", 404
    return render_template('partner_input.html', 
                           request_id=request_id, 
                           location=date_req.location)

@app.route('/create-request', methods=['POST'])
def create_request():
    request_id = str(uuid.uuid4())
    try:
        data = request.form
        
        # Defensive parsing of list-based inputs
        interests = [i.strip() for i in data.get('interests', '').split(',') if i.strip()]
        avoided = [i.strip() for i in data.get('avoided_activities', '').split(',') if i.strip()]
        
        try:
            budget_val = int(data.get('budget', 100))
        except (ValueError, TypeError) as e:
            # Fallback for invalid budget inputs
            budget_val = 100

        date_req = DateRequest(
            initiator_name=data.get('initiator_name', 'Someone'),
            location=data.get('location', 'Unknown'),
            date_time=data.get('date_time', ''),
            duration=data.get('duration', '2-4 hours'),
            interests=interests,
            intention=data.get('intention', 'casual catch-up'),
            vibe=data.get('vibe', 'relaxed'),
            budget=budget_val,
            travel_pref=data.get('travel_pref', 'short taxi'),
            avoided_activities=avoided,
            relationship_stage=data.get('relationship_stage', 'dating'),
            activity_level=data.get('activity_level', 'medium'),
            dietary_pref=data.get('dietary_pref', 'none')
        )
        
        # Validate required fields as per :plainFunctionality:
        is_valid, error_msg = date_req.validate()
        if not is_valid:
            return f"Data Integrity Error: {error_msg}", 400

        requests_db[request_id] = date_req
        
        # Generate the PartnerInputRequest invitation view
        return render_template('invitation.html', 
                               initiator_name=date_req.initiator_name,
                               location=date_req.location, 
                               request_id=request_id)

    except Exception as e:
        return f"System Error processing DateRequest for ID {request_id}: {str(e)}", 500

@app.route('/submit-partner-preference/<request_id>', methods=['POST'])
def submit_partner_preference(request_id):
    date_req = requests_db.get(request_id)
    if not date_req:
        return f"Error: Request session {request_id} is invalid or has expired.", 404
    
    try:
        data = request.form
        
        try:
            budget_val = int(data.get('budget', 100))
        except (ValueError, TypeError):
            budget_val = 100

        # Constructing PartnerPreference object
        partner_prefs = PartnerPreference(
            partner_name=data.get('partner_name', 'Partner'),
            date_time=data.get('date_time', ''),
            interests=[i.strip() for i in data.get('interests', '').split(',') if i.strip()],
            vibe=data.get('vibe', 'relaxed'),
            activity_level=data.get('activity_level', 'medium'),
            travel_pref=data.get('travel_pref', 'short taxi'),
            budget=budget_val,
            avoided_activities=[i.strip() for i in data.get('avoided_activities', '').split(',') if i.strip()],
            dietary_pref=data.get('dietary_pref', 'none')
        )

        # Defensive validation
        is_valid, error_msg = partner_prefs.validate()
        if not is_valid:
            return f"Data Integrity Error: {error_msg}", 400

        # Link preferences to the main request
        date_req.partner_prefs = partner_prefs
        
        # Generate SharedPreferenceProfile which identifies :SharedInterest: items
        try:
            date_req.shared_profile = PreferenceAnalyzer.create_shared_profile(date_req, partner_prefs)
        except Exception as e:
            error_details = f"User IDs: {date_req.initiator_name} & {partner_prefs.partner_name}"
            return f"Analysis Error: Could not merge preferences. {error_details}. Error: {str(e)}", 500

        # Generate the primary DatePlan
        planner = DatePlanner()
        plan = planner.generate_plan(
            date_req.shared_profile, 
            location=date_req.location, 
            date_time=date_req.date_time
        )

        return render_template('plan_result.html', 
                               plan=plan, 
                               partner_name=partner_prefs.partner_name,
                               summary=date_req.shared_profile.match_summary)
    
    except Exception as e:
        return f"System Error processing Partner Preferences for ID {request_id}: {str(e)}", 500

if __name__ == '__main__':
    print("Chemistry Planner starting on http://localhost:5000")
    app.run(debug=True)