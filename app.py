
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from datetime import datetime

from database import (
    create_database,
    add_donation,
    get_all_donations,
    claim_donation,
    complete_donation,
    delete_donation
)


# Initialize Flask application
app = Flask(__name__)

app.secret_key = "food_management_secret_key"


# Create database automatically
create_database()


# Homepage / Dashboard
@app.route("/")
def home():

    donations = get_all_donations()

    now_string = datetime.now().strftime(
        "%Y-%m-%dT%H:%M"
    )

    available = sum(
        1 for d in donations
        if d["status"] == "Available"
        and d["expiry"] > now_string
    )

    claimed = sum(
        1 for d in donations
        if d["status"] == "Claimed"
    )

    completed = sum(
        1 for d in donations
        if d["status"] == "Completed"
    )

    return render_template(
        "index.html",
        donations=donations,
        available=available,
        claimed=claimed,
        completed=completed,
        now_string=now_string
    )


# Add food donation
@app.route("/add-food", methods=["GET", "POST"])
def add_food():

    if request.method == "POST":

        food_name = request.form.get(
            "food_name", ""
        ).strip()

        quantity = request.form.get(
            "quantity", ""
        ).strip()

        food_type = request.form.get(
            "food_type", ""
        ).strip()

        donor_name = request.form.get(
            "donor_name", ""
        ).strip()

        contact = request.form.get(
            "contact", ""
        ).strip()

        location = request.form.get(
            "location", ""
        ).strip()

        expiry = request.form.get(
            "expiry", ""
        ).strip()

        notes = request.form.get(
            "notes", ""
        ).strip()


        # Validate required fields
        required_fields = [
            food_name,
            quantity,
            food_type,
            donor_name,
            contact,
            location,
            expiry
        ]

        if not all(required_fields):

            flash(
                "Please fill in all required fields.",
                "error"
            )

            return redirect(url_for("add_food"))


        # Validate expiry date
        try:

            expiry_date = datetime.strptime(
                expiry,
                "%Y-%m-%dT%H:%M"
            )

        except ValueError:

            flash(
                "Invalid expiry date.",
                "error"
            )

            return redirect(url_for("add_food"))


        if expiry_date <= datetime.now():

            flash(
                "Expiry date must be in the future.",
                "error"
            )

            return redirect(url_for("add_food"))


        # Validate contact number
        if not contact.isdigit() or len(contact) != 10:

            flash(
                "Enter a valid 10-digit contact number.",
                "error"
            )

            return redirect(url_for("add_food"))


        # Save donation in database
        add_donation(
            food_name,
            quantity,
            food_type,
            donor_name,
            contact,
            location,
            expiry,
            notes
        )


        flash(
            "Food donation added successfully!",
            "success"
        )

        return redirect(url_for("home"))


    return render_template("add_food.html")


# Claim food donation
@app.route("/claim/<int:donation_id>", methods=["POST"])
def claim(donation_id):

    organization = request.form.get(
        "organization", ""
    ).strip()

    org_contact = request.form.get(
        "org_contact", ""
    ).strip()


    if not organization or not org_contact:

        flash(
            "Enter organization name and contact.",
            "error"
        )

        return redirect(url_for("home"))


    if not org_contact.isdigit() or len(org_contact) != 10:

        flash(
            "Enter a valid 10-digit contact number.",
            "error"
        )

        return redirect(url_for("home"))


    success = claim_donation(
        donation_id,
        organization,
        org_contact
    )


    if success:

        flash(
            "Donation claimed successfully!",
            "success"
        )

    else:

        flash(
            "This donation is expired or no longer available.",
            "error"
        )


    return redirect(url_for("home"))


# Complete food donation
@app.route("/complete/<int:donation_id>", methods=["POST"])
def complete(donation_id):

    success = complete_donation(donation_id)


    if success:

        flash(
            "Donation marked as completed!",
            "success"
        )

    else:

        flash(
            "Unable to update donation status.",
            "error"
        )


    return redirect(url_for("home"))


# Delete food donation
@app.route("/delete/<int:donation_id>", methods=["POST"])
def delete(donation_id):

    success = delete_donation(donation_id)


    if success:

        flash(
            "Donation deleted successfully.",
            "success"
        )

    else:

        flash(
            "Donation not found.",
            "error"
        )


    return redirect(url_for("home"))


# Run application
if __name__ == "__main__":

    app.run(debug=True)
