import os
import uuid
from flask import Flask, render_template, request, redirect, url_for, flash
from engine import DateEngine

app = Flask(__name__)
app.secret_key = os.urandom(24)

# In-memory storage for the demo (simulating a DB)
date_requests = {}

@app.route('/')
def index():
    """Landing page to create a Date Request."""
    return render_template('create_request.html')

@app.route('/create', methods=['POST'])
def create_request():
    """Handles the form submission from the Initiator."""
    try:
        request_id = str(uuid.uuid4())
        
        # Collecting Initiator Data (capturing when, who, what, how, and why)
        data = {
            'id': request_id,
            'initiator_name': request.form.get('initiator_name', 'Someone'),
            'location': request.form.get('location'),
            'date_time': request.form.get('date_time'),
            'duration': request.form.get('duration'),
            'flexibility': request.form.get('flexibility'),
            'budget': request.form.get('budget'),
            'intention': request.form.get('intention'),
            'vibe': request.form.get('vibe'),
            'relationship_stage': request.form.get('relationship_stage'),
            'activity_level': request.form.get('activity_level'),
            'dietary_preference': request.form.get('dietary_preference'),
            'interests': request.form.getlist('interests'),
            'travel_preference': request.form.get('travel_preference'),
            'avoidances': request.form.get('avoidances', ''),
            'status': 'pending_partner'
        }

        # Validation for AdditionalFunctionality
        errors = []
        if not data['location'] or not data['location'].strip():
            errors.append("Location is required.")
        if not data['date_time']:
            errors.append("Date and Time are required.")
        if not data['budget']:
            errors.append("Budget preference is required.")
        if not data['interests'] or len(data['interests']) == 0:
            errors.append("At least one interest must be selected.")

        if errors:
            for error in errors:
                flash(f"Validation Error: {error}", "danger")
            return redirect(url_for('index'))

        date_requests[request_id] = data
        
        return redirect(url_for('share_request', request_id=request_id))
    
    except Exception as e:
        app.logger.error(f"Failed to create date request: {str(e)}")
        return f"Internal Server Error: {e}", 500

@app.route('/share/<request_id>')
def share_request(request_id):
    """Displays the shareable link for the Partner."""
    req = date_requests.get(request_id)
    if not req:
        return "Request not found", 404
    
    # Generate the mock shareable message (:PartnerInputRequest:)
    try:
        share_url = url_for('partner_input', request_id=request_id, _external=True)
        initiator = req.get('initiator_name', 'Someone')
        invitation_msg = (
            f"Hi! {initiator} wants to plan a date with you using Chemistry Planner. "
            f"Please share your preferences here: {share_url}"
        )
        
        return render_template('share.html', invitation_msg=invitation_msg, share_url=share_url)
    except Exception as e:
        app.logger.error(f"Error generating shareable message for {request_id}: {str(e)}")
        return "Internal Server Error during invitation generation", 500

@app.route('/partner/<request_id>')
def partner_input(request_id):
    """Form for the Partner to provide their preferences."""
    req = date_requests.get(request_id)
    if not req:
        app.logger.error(f"Partner link accessed for non-existent ID: {request_id}")
        return "Request not found", 404
    
    return render_template('partner_input.html', request_id=request_id, initiator_name=req['initiator_name'])

@app.route('/partner/submit/<request_id>', methods=['POST'])
def submit_partner_prefs(request_id):
    """Handles the Partner's form submission."""
    req = date_requests.get(request_id)
    if not req:
        return "Request not found", 404

    try:
        # Capture PartnerPreference including AdditionalFunctionality fields
        partner_data = {
            'partner_name': request.form.get('partner_name', 'Partner'),
            'preferred_datetime': request.form.get('preferred_datetime'),
            'interests': request.form.getlist('interests'),
            'vibe': request.form.get('vibe'),
            'activity_level': request.form.get('activity_level'),
            'travel_preference': request.form.get('travel_preference'),
            'dietary_preference': request.form.get('dietary_preference'),
            'avoidances': request.form.get('avoidances')
        }

        # Validation
        if not partner_data['interests']:
            flash("Please select at least one interest.", "danger")
            return redirect(url_for('partner_input', request_id=request_id))

        req['partner_prefs'] = partner_data
        
        # Combine into SharedPreferenceProfile
        engine = DateEngine()
        try:
            req['shared_profile'] = engine.create_shared_profile(req, partner_data)
        except Exception as profile_err:
            app.logger.error(f"Failed to create shared profile for {request_id}: {str(profile_err)}")
            return f"Error creating profile: {profile_err}", 500

        req['status'] = 'preferences_complete'
        
        # Generate the primary DatePlan and BackupPlan
        try:
            primary, backup = engine.generate_plan(req['shared_profile'])
            req['plan'] = primary
            req['backup_plan'] = backup
        except Exception as plan_err:
            app.logger.error(f"Failed to generate plan for {request_id}: {str(plan_err)}")
            return f"Error generating plan: {plan_err}", 500

        return render_template('partner_success.html', 
                               request_id=request_id,
                               partner_name=partner_data['partner_name'], 
                               initiator_name=req['initiator_name'])

    except Exception as e:
        app.logger.error(f"Failed to process partner input for {request_id}: {str(e)}")
        return "Internal Error", 500

@app.route('/view-plan/<request_id>')
def view_plan(request_id):
    """Displays the final DatePlan."""
    try:
        req = date_requests.get(request_id)
        if not req or 'plan' not in req:
            return "Plan not found or not yet generated", 404
        
        return render_template('view_plan.html', 
                               plan=req['plan'], 
                               backup_plan=req.get('backup_plan'),
                               initiator=req['initiator_name'])
    except Exception as e:
        app.logger.error(f"Failed to process partner input for {request_id}: {str(e)}")
        return "Internal Error", 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)