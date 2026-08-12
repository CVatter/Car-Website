from flask import Flask, render_template, request, redirect, url_for, session, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
import os
import shutil


app = Flask(__name__)

# Secret key used to protect Flask sessions.
# Change this to a long random value before deploying.
app.secret_key = "CHANGE-THIS-TO-A-LONG-RANDOM-SECRET-KEY"


# -------------------------
# Admin Credentials
# -------------------------

ADMIN_USERNAME = "admin"

# This is a HASHED password.
# We will generate this properly rather than storing the actual password here.
ADMIN_PASSWORD_HASH = generate_password_hash("password")

# -------------------------
# Load Cars
# -------------------------

def get_cars():

    cars = []

    cars_folder = os.path.join(app.root_path, "cars")

    for folder in os.listdir(cars_folder):

        car_folder = os.path.join(cars_folder, folder)

        # Ignore files and only process folders
        if not os.path.isdir(car_folder):
            continue

        details_file = os.path.join(car_folder, "details.txt")

        # Ignore folders without a details.txt file
        if not os.path.exists(details_file):
            continue

        car = {}

        with open(details_file, "r") as file:

            for line in file:

                line = line.strip()

                if not line or "=" not in line:
                    continue

                key, value = line.split("=", 1)

                car[key.strip()] = value.strip()

        # Store the folder name
        car["folder"] = folder

        # Path Flask will use to serve the image
        car["image"] = f"/cars/{folder}/car.jpg"

        cars.append(car)

    return cars

# -------------------------
# User Portal
# -------------------------

@app.route("/")
def home():
    return render_template("about.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/services")
def services():
    return render_template("services.html")


@app.route("/vehicles")
def vehicles():

    cars = get_cars()

    return render_template(
        "vehicles.html",
        cars=cars
    )


@app.route("/contact")
def contact():
    return render_template("contact.html")


# -------------------------
# Admin Login
# -------------------------

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():

    # If the user is already logged in,
    # send them directly to the dashboard.
    if session.get("admin_logged_in"):
        return redirect(url_for("admin"))

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")

        # Check username and password
        if (
            username == ADMIN_USERNAME
            and check_password_hash(ADMIN_PASSWORD_HASH, password)
        ):

            session["admin_logged_in"] = True

            return redirect(url_for("admin"))

        # Login failed
        return render_template(
            "admin/login.html",
            error="Invalid username or password."
        )

    return render_template("admin/login.html")


# -------------------------
# Admin Dashboard
# -------------------------

@app.route("/admin")
def admin():

    if not session.get("admin_logged_in"):
        return redirect(url_for("admin_login"))

    cars = get_cars()

    return render_template(
        "admin/dashboard.html",
        cars=cars
    )

@app.route("/cars/<path:filename>")
def car_files(filename):

    return send_from_directory(
        os.path.join(app.root_path, "cars"),
        filename
    )

@app.route("/admin/add", methods=["GET", "POST"])
def admin_add_vehicle():

    if not session.get("admin_logged_in"):
        return redirect(url_for("admin_login"))

    if request.method == "POST":

        # Get information from the form
        year = request.form["year"]
        make = request.form["make"]
        model = request.form["model"]
        mileage = request.form["mileage"]
        transmission = request.form["transmission"]
        drive = request.form["drive"]
        price = request.form["price"]

        # Get uploaded image
        image = request.files.get("image")

        # Find the next available car number
        cars_folder = os.path.join(app.root_path, "cars")

        car_number = 1

        while os.path.exists(
            os.path.join(cars_folder, f"car_{car_number}")
        ):
            car_number += 1

        # Create the new car folder
        car_folder = os.path.join(
            cars_folder,
            f"car_{car_number}"
        )

        os.makedirs(car_folder)

        # Save the image
        if image and image.filename:

            image.save(
                os.path.join(
                    car_folder,
                    "car.jpg"
                )
            )

        # Create details.txt
        details_file = os.path.join(
            car_folder,
            "details.txt"
        )

        with open(details_file, "w") as file:

            file.write(f"year={year}\n")
            file.write(f"make={make}\n")
            file.write(f"model={model}\n")
            file.write(f"mileage={mileage}\n")
            file.write(f"transmission={transmission}\n")
            file.write(f"drive={drive}\n")
            file.write(f"price={price}\n")

        # Return to dashboard
        return redirect(url_for("admin"))

    return render_template("admin/add_vehicle.html")

@app.route("/admin/edit/<car_folder>", methods=["GET", "POST"])
def admin_edit_vehicle(car_folder):

    if not session.get("admin_logged_in"):
        return redirect(url_for("admin_login"))

    # Find the car folder
    cars_folder = os.path.join(app.root_path, "cars")

    car_folder_path = os.path.join(
        cars_folder,
        car_folder
    )

    # Make sure the folder exists
    if not os.path.isdir(car_folder_path):
        return redirect(url_for("admin"))

    # Read the existing details
    details_file = os.path.join(
        car_folder_path,
        "details.txt"
    )

    car = {}

    if os.path.exists(details_file):

        with open(details_file, "r") as file:

            for line in file:

                line = line.strip()

                if not line or "=" not in line:
                    continue

                key, value = line.split("=", 1)

                car[key.strip()] = value.strip()

    if request.method == "POST":

        # Get updated information
        year = request.form["year"]
        make = request.form["make"]
        model = request.form["model"]
        mileage = request.form["mileage"]
        transmission = request.form["transmission"]
        drive = request.form["drive"]
        price = request.form["price"]

        # Update details.txt
        with open(details_file, "w") as file:

            file.write(f"year={year}\n")
            file.write(f"make={make}\n")
            file.write(f"model={model}\n")
            file.write(f"mileage={mileage}\n")
            file.write(f"transmission={transmission}\n")
            file.write(f"drive={drive}\n")
            file.write(f"price={price}\n")

        # Check whether a new image was uploaded
        image = request.files.get("image")

        if image and image.filename:

            image.save(
                os.path.join(
                    car_folder_path,
                    "car.jpg"
                )
            )

        return redirect(url_for("admin"))

    # Used by the template
    car["folder"] = car_folder

    return render_template(
        "admin/edit_vehicle.html",
        car=car
    )

@app.route("/admin/delete/<car_folder>", methods=["POST"])
def admin_delete_vehicle(car_folder):

    if not session.get("admin_logged_in"):
        return redirect(url_for("admin_login"))

    cars_folder = os.path.join(
        app.root_path,
        "cars"
    )

    car_folder_path = os.path.join(
        cars_folder,
        car_folder
    )

    # Make sure the requested folder is actually a car folder
    if not car_folder.startswith("car_"):
        return redirect(url_for("admin"))

    # Make sure the folder exists
    if not os.path.isdir(car_folder_path):
        return redirect(url_for("admin"))

    # Delete the entire car folder
    shutil.rmtree(car_folder_path)

    return redirect(url_for("admin"))

# -------------------------
# Logout
# -------------------------

@app.route("/admin/logout")
def admin_logout():

    session.clear()

    return redirect(url_for("admin_login"))


# -------------------------
# Run Application
# -------------------------

if __name__ == "__main__":
    app.run(debug=True)