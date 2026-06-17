#===========================================================
# APP NAME HERE
# By YOUR NAME HERE
#===========================================================

import os
import uuid

from flask import Flask, request, session, render_template, flash, redirect, send_file, make_response
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
from os import getenv
from io import BytesIO
import html
from app.helpers import *

UPLOAD_FOLDER = os.path.join('app', 'static', 'uploads')

# Create the app
app = Flask(__name__)


#===========================================================
# App Routes Handlers
#===========================================================

#-----------------------------------------------------------
# Welcome page
#-----------------------------------------------------------
@app.get("/")
def show_welcome():
    return render_template("pages/welcome.jinja")
#-----------------------------------------------------------
# New creature form page - Show a form to add a new creature
#-----------------------------------------------------------
@app.get("/creatures/new")
def show_creature_form():
    return render_template("pages/creature_form.jinja")
#===========================================================
# upload a new creature - Handle the form submission to add a new creature
#===========================================================

@app.post("/creatures")
def add_creature():
    # Get the normal text fields from the form
    name = request.form.get('name', '').strip()
    name = html.escape(name)

    # Get the file selected via the form
    species = request.form.get('species', '').strip()
    species = html.escape(species)

    image = request.files.get('image', None)
    if not image or image.filename == '':
        flash("There was a problem uploading the image", "error")
        return redirect("/creatures")

    # Sanitise filename and make it unique
    filename = secure_filename(image.filename)
    random_prefix = uuid.uuid4().hex[:12]
    unique_filename = f"{random_prefix}_{filename}"

    # Get the path of the upload folder
    filepath = os.path.join(UPLOAD_FOLDER, unique_filename)

    # Save file to disk
    image.save(filepath)

    # Add the form data and the upload filename to the DB
    with connect_db() as db:
        sql = "INSERT INTO creatures (species, name, image_file) VALUES (?, ?, ?)"
        params = (species, name, unique_filename)
        db.execute(sql, params)

        flash(f"Creature '{name}' added", "success")
        return redirect("/creatures")
#-----------------------------------------------------------
# Creature list page - Show all the creatures
#-----------------------------------------------------------
@app.get("/creatures")
def show_all_creatures():
    with connect_db() as db:
        sql = """
            SELECT id, species, name, image_file
            FROM creatures
        """
        params = ()
        creatures = db.execute(sql, params).fetchall()

        return render_template("pages/creature_list.jinja", creatures=creatures)


#-----------------------------------------------------------
# Help page - Show some help
#-----------------------------------------------------------
@app.get("/help")
def show_help():

    flash("Flash test message")
    flash("Flash test message with a longer bit of text")
    flash("Success test message", "success")
    flash("Error test message", "error")

    return render_template("pages/help.jinja")


#===========================================================
# Configure the app
#===========================================================
load_dotenv()
app.config.from_prefixed_env()
init_logging(app)
init_text_filters(app)
init_date_filters(app)
init_error_handlers(app)
init_database()
register_commands(app)

