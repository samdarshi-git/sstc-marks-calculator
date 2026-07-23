# app.py
from flask import Flask, render_template, request

from werkzeug.exceptions import RequestEntityTooLarge
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address


app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024

limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=["100 per hour"]
)

@app.after_request
def add_security_headers(response):
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = (
        "geolocation=(), microphone=(), camera=()"
    )

    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self' https://cdn.jsdelivr.net 'unsafe-inline'; "
        "style-src 'self' https://cdn.jsdelivr.net 'unsafe-inline'; "
        "img-src 'self' 'unsafe-inline' data:;"
    )

    return response

@app.errorhandler(RequestEntityTooLarge)
def file_too_large(e):
    return "Request size exceeds the 2 MB limit.", 413

def validate_base64_image(image):
    if image is None:
        raise ValueError("Missing image")

    if len(image) > 400000:
        raise ValueError("Image too large")

    if not image.startswith("data:image/png;base64,"):
        raise ValueError("Invalid image")

    
# ============================================================
# Common Calculation Function
# ============================================================
def validate_marks(marks):
    """
    Ensure every semester mark is an integer between 0 and 1000.
    """
    if len(marks) != 8:
        raise ValueError("Exactly 8 marks are required.")

    for m in marks:
        if not isinstance(m, int):
            raise ValueError("Marks must be integers.")

        if not (0 <= m <= 1000):
            raise ValueError("Marks must be between 0 and 1000.")


def validate_spi(spi):
    """
    Ensure every SPI is between 0 and 10.
    """
    if len(spi) != 8:
        raise ValueError("Exactly 8 SPI values are required.")

    for s in spi:
        if not isinstance(s, (int, float)):
            raise ValueError("Invalid SPI.")

        if not (0 <= s <= 10):
            raise ValueError("SPI must be between 0 and 10.")
        
def calculate_result(marks, spi, include_special=False):

    result = {
        "cpi2": None,
        "p1_cpi2": None,
        "p2_cpi2": None,
        "p5": None
    }

    # ---------------- CPI ----------------

    avg12 = (spi[0] + spi[1]) / 2
    cpi1 = (avg12 + sum(spi[2:])) / 7

    result["cpi1"] = round(cpi1, 3)

    if include_special:
        avg1234 = sum(spi[:4]) / 2
        cpi2 = (avg1234 + sum(spi[4:])) / 6

        result["cpi2"] = round(cpi2, 3)

    # ---------------- Percentage ----------------

    result["p1_cpi1"] = round(cpi1 * 9.5, 2)
    result["p2_cpi1"] = round((cpi1 - 0.5) * 10, 2)

    if include_special:
        result["p1_cpi2"] = round(cpi2 * 9.5, 2)
        result["p2_cpi2"] = round((cpi2 - 0.5) * 10, 2)

    result["p3"] = round(sum(marks) / 80, 2)

    avg_marks12 = (marks[0] + marks[1]) / 2
    result["p4"] = round((avg_marks12 + sum(marks[2:])) / 70, 2)

    if include_special:
        avg_marks1234 = sum(marks[:4]) / 2
        result["p5"] = round((avg_marks1234 + sum(marks[4:])) / 60, 2)

    return result


# ============================================================
# Home Page
# ============================================================

@app.route("/", methods=["GET", "POST"])
@limiter.limit("20 per minute")
def index():

    marks = [0] * 8
    spi = [0] * 8

    result = {
        "cpi2": None,
        "p1_cpi2": None,
        "p2_cpi2": None,
        "p5": None
    }

    if request.method == "POST":
        try:
            marks = [int(request.form.get(f"m{i}", 0)) for i in range(1, 9)]
            spi = [float(request.form.get(f"s{i}", 0)) for i in range(1, 9)]
            validate_marks(marks)
            validate_spi(spi)

            include_special = bool(request.form.get("special"))

            result = calculate_result(
                marks,
                spi,
                include_special
            )
        except (ValueError, TypeError):
            return "Invalid input received.", 400

    return render_template(
        "index.html",
        marks=marks,
        spi=spi,
        result=result
    )


# ============================================================
# Print Page
# ============================================================

@app.route("/print", methods=["POST"])
@limiter.limit("20 per minute")
def print_page():
    try:
        marks = [int(request.form.get(f"m{i}", 0)) for i in range(1, 9)]
        spi = [float(request.form.get(f"s{i}", 0)) for i in range(1, 9)]

        validate_marks(marks)
        validate_spi(spi)

        include_special = bool(request.form.get("special"))

        result = calculate_result(
            marks,
            spi,
            include_special
        )

        marks_graph = request.form.get("marks_graph", "")
        spi_graph = request.form.get("spi_graph", "")
    
        validate_base64_image(marks_graph)
        validate_base64_image(spi_graph)

    except (ValueError, TypeError):
        return "Invalid input received.", 400

    

    return render_template(
        "print.html",
        marks=marks,
        spi=spi,
        result=result,
        student=request.form.get("student", ""),
        college=request.form.get("college", ""),
        marks_graph=marks_graph,
        spi_graph=spi_graph,
    )

# ============================================================

if __name__ == "__main__":
    app.run(debug=True)