# external
from flask import Flask, render_template, g, abort
# built-in
from pathlib import Path
# local
from utils import ROOT

# *----------------------------------------------------*
#                       GLOBALS
# *----------------------------------------------------*
APP = Flask(
    __name__,
    template_folder = str(ROOT/"frontend"/"templates"),
    static_folder = str(ROOT/"frontend"/"static"),
    static_url_path = "/static"
)
# *----------------------------------------------------*
#                     DATABASE HANDLES
# *----------------------------------------------------*

# *----------------------------------------------------*
#                        ROUTES
# *----------------------------------------------------*

@APP.get("/")
def dashboard() -> str:
    return render_template("dashboard.html", title="Dashboard")


@APP.get("/frequencies")
def frequencies() -> str:
    return ""


@APP.get("/response")
def response() -> str:
    return ""


@APP.get("/baseline")
def baseline() -> str:
    return ""

# *----------------------------------------------------*
