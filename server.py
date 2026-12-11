import json

from flask import Flask, flash, redirect, render_template, request, url_for


def load_clubs():
    with open("clubs.json") as c:
        list_of_clubs = json.load(c)["clubs"]
        return list_of_clubs


def load_competitions():
    with open("competitions.json") as comps:
        list_of_competitions = json.load(comps)["competitions"]
        return list_of_competitions


app = Flask(__name__)
app.secret_key = "something_special"

competitions = load_competitions()
clubs = load_clubs()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/showSummary", methods=["POST"])
def show_summary():
    """
    This function handles the submission of the email form on the index page.
    It retrieves the email from the form, searches for the corresponding club in the clubs list,
    and renders the welcome page with the club and competitions if found.
    If the email is not found, it flashes an error message and returns the index page with a 400 status code.

    :return:
        Render the welcome page with club & competitions if found,
        otherwise render the index page with an error message.
    """

    # QA - Cleaning the input from leading/trailing whitespace
    email = request.form["email"].strip()

    # QA - In case frontend validation is bypassed, check for empty email and handle error gracefully
    if email == "":
        flash("Empty email not allowed. Please enter a valid email.", "error")

        return render_template("index.html"), 400  # 400 - Bad Request

    # QA - Using next() with a default value to avoid IndexError if no club is found
    club = next((club for club in clubs if club["email"] == email), None)
    if club is None:
        flash("No club found with the provided email. Please try again.", "error")

        return render_template("index.html"), 404  # 404 - Resource Not Found

    return render_template("welcome.html", club=club, competitions=competitions)


@app.route("/book/<competition>/<club>")
def book(competition, club):
    found_club = next(c for c in clubs if c["name"] == club)
    found_competition = next(c for c in competitions if c["name"] == competition)
    if found_club and found_competition:
        return render_template(
            "booking.html", club=found_club, competition=found_competition
        )
    else:
        flash("Something went wrong-please try again")
        return render_template("welcome.html", club=club, competitions=competitions)


@app.route("/purchasePlaces", methods=["POST"])
def purchase_places():
    competition = next(
        c for c in competitions if c["name"] == request.form["competition"]
    )
    club = next(c for c in clubs if c["name"] == request.form["club"])
    places_required = int(request.form["places"])
    competition["numberOfPlaces"] = int(competition["numberOfPlaces"]) - places_required
    flash("Great-booking complete!")
    return render_template("welcome.html", club=club, competitions=competitions)


# TODO: Add route for points display


@app.route("/logout")
def logout():
    return redirect(url_for("index"))
