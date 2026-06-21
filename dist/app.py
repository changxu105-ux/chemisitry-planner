from flask import Flask, render_template, request, redirect, url_for, flash
from services import ValidationService, DatePlanningService
import logging

app = Flask(__name__)
app.secret_key = 'chemistry_planner_secret'

# In-memory storage for the demo
date_requests = {}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/create-request', methods=['POST'])
def create_request():
    try:
        errors = ValidationService.validate_date_request(request.form)
        if errors:
            for error in errors:
                flash(f"Validation Error: {error}", "error")
            return redirect(url_for('index'))

        new_request = DatePlanningService.create_date_request(request.form)
        date_requests[new_request.id] = new_request
        
        return redirect(url_for('share_request', request_id=new_request.id))

    except Exception as e:
        app.logger.error(f"Failed to create DateRequest: {str(e)}", exc_info=True)
        flash(f"An internal error occurred: {str(e)}", "error")
        return redirect(url_for('index'))

@app.route('/share/<request_id>')
def share_request(request_id):
    req = date_requests.get(request_id)
    if not req:
        app.logger.error(f"Share request failed: ID {request_id} not found.")
        return "Request not found", 404
    
    # Generate the mock shareable invitation message
    share_url = url_for('partner_input', request_id=request_id, _external=True)
    
    # Constructing a descriptive message based on the DateRequest
    invitation_msg = (
        f"Hey! {req.initiator_name} is planning a '{req.vibe}' date in {req.location} "
        f"for your next {req.intention}. They've shared their preferences—now it's your turn! "
        f"Help shape the date here: {share_url}"
    )
    
    req.invitation_message = invitation_msg
    
    return render_template('share.html', invitation=invitation_msg, request_id=request_id)

@app.route('/partner-input/<request_id>')
def partner_input(request_id):
    req = date_requests.get(request_id)
    if not req:
        app.logger.error(f"Partner input failed: ID {request_id} not found.")
        return "This date invitation is no longer valid.", 404
    return render_template('partner_input.html', req=req)

@app.route('/submit-partner-input/<request_id>', methods=['POST'])
def submit_partner_input(request_id):
    req = date_requests.get(request_id)
    if not req:
        app.logger.error(f"Submission failed: Request {request_id} not found.")
        return "Request not found", 404

    try:
        errors = ValidationService.validate_partner_input(request.form)
        if errors:
            for error in errors:
                flash(f"Validation Error: {error}", "error")
            return redirect(url_for('partner_input', request_id=request_id))

        DatePlanningService.process_partner_submission(req, request.form)

        flash(f"Thanks {req.partner_pref.name}! Your preferences have been shared with {req.initiator_name}.", "success")
        return redirect(url_for('match_summary', request_id=request_id))

    except Exception as e:
        app.logger.error(f"Error processing partner input for {request_id}: {str(e)}", exc_info=True)
        flash(f"An error occurred: {str(e)}", "error")
        return redirect(url_for('partner_input', request_id=request_id))

@app.route('/match-summary/<request_id>')
def match_summary(request_id):
    req = date_requests.get(request_id)
    if not req or not req.shared_profile:
        return "Match summary not ready.", 404
    return render_template('match_summary.html', req=req)

@app.route('/itinerary/<request_id>')
def view_itinerary(request_id):
    req = date_requests.get(request_id)
    if not req or not req.primary_plan:
        return "Itinerary not ready.", 404
    return render_template('itinerary.html', req=req)

if __name__ == '__main__':
    app.run(debug=True)