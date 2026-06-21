from flask import Flask, render_template_string, request, redirect, url_for, flash
import logic
import mock_data
import templates

app = Flask(__name__)
app.secret_key = "chemistry_planner_demo_key"

@app.route("/", methods=["GET", "POST"])
def index():
    invite_msg = None
    if request.method == "POST":
        try:
            # Collect data from form
            form_data = {
                "initiator_name": request.form.get("initiator_name"),
                "location": request.form.get("location"),
                "date_time": request.form.get("date_time"),
                "intention": request.form.get("intention"),
                "vibe": request.form.get("vibe"),
                "relationship_stage": request.form.get("relationship_stage"),
                "activity_level": request.form.get("activity_level"),
                "dietary_pref": request.form.getlist("dietary_pref"),
                "travel_preference": request.form.get("travel_preference"),
                "interests": request.form.getlist("interests"),
                "budget": request.form.get("budget")
            }
            new_req = logic.create_date_request(form_data)
            invite_msg = new_req.generate_invitation_message(request.host_url)
            flash("Partner Input Request created successfully!")
        except Exception as e:
            flash(f"Error: {str(e)}")

    return render_template_string(
        templates.CREATE_DATE_TEMPLATE,
        locations=mock_data.MOCK_LOCATIONS,
        intentions=mock_data.MOCK_INTENTIONS,
        vibes=mock_data.MOCK_VIBES,
        stages=mock_data.MOCK_RELATIONSHIP_STAGES,
        activity_levels=mock_data.MOCK_ACTIVITY_LEVELS,
        dietary_prefs=mock_data.MOCK_DIETARY_PREFS,
        travel_prefs=mock_data.MOCK_TRAVEL_PREFS,
        interests=mock_data.MOCK_INTERESTS,
        invite_msg=invite_msg
    )

@app.route("/join/<request_id>", methods=["GET", "POST"])
def join_date(request_id):
    try:
        date_req = logic.get_request(request_id)
        if request.method == "POST":
            # Pass the request.form (MultiDict) directly to logic
            logic.submit_partner_preference(request_id, request.form)
            flash("Preferences submitted! Chemistry Planner is now calculating your perfect date.")
            return redirect(url_for('join_date', request_id=request_id))

        return render_template_string(
            templates.JOIN_DATE_TEMPLATE, 
            req=date_req,
            vibes=mock_data.MOCK_VIBES,
        activity_levels=mock_data.MOCK_ACTIVITY_LEVELS,
        travel_prefs=mock_data.MOCK_TRAVEL_PREFS,
        interests=mock_data.MOCK_INTERESTS,
        dietary_prefs=mock_data.MOCK_DIETARY_PREFS
        )
    except KeyError:
        return "Invalid or expired Invitation Link.", 404

@app.route("/plan/<request_id>")
def view_plan(request_id):
    try:
        date_req = logic.get_request(request_id)
        if not date_req.shared_profile or not date_req.shared_profile.generated_plan:
            flash("Plan not generated yet. Please ensure both partners have submitted preferences.")
            return redirect(url_for('join_date', request_id=request_id))
            
        return render_template_string(
            templates.PLAN_DETAILS_TEMPLATE,
            plan=date_req.shared_profile.generated_plan,
            backup_plan=date_req.shared_profile.backup_plan,
            location=date_req.location
        )
    except KeyError:
        return "Plan not found.", 404

if __name__ == "__main__":
    # Robust startup for local demo
    app.run(debug=True, port=5000)