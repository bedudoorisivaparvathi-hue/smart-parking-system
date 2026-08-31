from flask import Flask, render_template, request, redirect, url_for, flash
import qrcode
import io
import base64

from navigation import bfs
from prediction import predict_best_slot
from slot_allocation import (
    allocate_slot,
    reserve_slot,
    get_all_bookings,
    get_slot_status,
    delete_booking,
    get_slot_statistics,
    find_booking,
    get_booking_history
)

from queue_management import (
    enqueue,
    dequeue,
    get_queue,
    queue_size
)

app = Flask(__name__)
app.secret_key = "smart_parking_secret"


# =====================================================
# LOGIN
# =====================================================

@app.route("/")
def login():
    return render_template("login.html")


@app.route("/login", methods=["POST"])
def login_user():

    username = request.form.get("username")
    password = request.form.get("password")

    # Simple login
    if username == "admin" and password == "admin":
        return redirect(url_for("dashboard"))

    flash("Invalid username or password")

    return redirect(url_for("login"))

# =====================================================
# LOGOUT
# =====================================================

@app.route("/logout")
def logout():

    flash("Logged out successfully.")

    return redirect(url_for("login"))

# =====================================================
# DASHBOARD
# =====================================================

@app.route("/dashboard")
def dashboard():

    stats = get_slot_statistics()

    return render_template(
        "dashboard.html",
        total_slots=stats["total"],
        available=stats["available"],
        occupied=stats["occupied"],
        reserved=stats["reserved"],
        queue_count=queue_size()
    )

# =====================================================
# SLOT ALLOCATION PAGE
# =====================================================

@app.route("/slots")
def slots():

    slot_status = get_slot_status()

    return render_template(
        "slot.html",
        slot_status=slot_status
    )


# =====================================================
# ALLOCATE SLOT
# =====================================================

@app.route("/allocate", methods=["POST"])
def allocate():

    vehicle_no = request.form.get("vehicle_no")
    vehicle_type = request.form.get(
        "vehicle_type",
        "Normal"
    )

    slot, message = allocate_slot(
        vehicle_no,
        vehicle_type
    )

    flash(message)

    if slot:
        return redirect(
            url_for(
                "booking_qr",
                vehicle_no=vehicle_no
            )
        )

    return redirect(url_for("slots"))


# =====================================================
# RESERVE SLOT
# =====================================================

@app.route("/reserve", methods=["POST"])
def reserve():

    vehicle_no = request.form.get("vehicle_no")
    vehicle_type = request.form.get(
        "vehicle_type",
        "Normal"
    )

    slot, message = reserve_slot(
        vehicle_no,
        vehicle_type
    )

    flash(message)

    # Reservation successful ayithe QR page ki vellali
    if slot:

        return redirect(
            url_for(
                "booking_qr",
                vehicle_no=vehicle_no
            )
        )

    return redirect(url_for("slots"))


# =====================================================
# CANCEL BOOKING
# =====================================================

@app.route("/cancel", methods=["POST"])
def cancel():

    vehicle_no = request.form.get("vehicle_no")

    success, message = delete_booking(vehicle_no)

    flash(message)

    return redirect(url_for("slots"))


# =====================================================
# BOOKING LIST
# =====================================================

@app.route("/bookings")
def bookings_page():

    booking_list = get_all_bookings()

    return render_template(
        "bookings.html",
        bookings=booking_list
    )
# =====================================================
# BOOKING HISTORY
# LINKED LIST TRAVERSAL
# =====================================================

@app.route("/history")
def history_page():

    history = get_booking_history()

    return render_template(
        "history.html",
        history=history
    )
# =====================================================
# AI SLOT PREDICTION
# =====================================================

@app.route("/prediction", methods=["GET", "POST"])
def prediction():

    result = None

    if request.method == "POST":

        vehicle_type = request.form.get(
            "vehicle_type",
            "Normal"
        )

        result = predict_best_slot(
            vehicle_type
        )

    return render_template(
        "prediction.html",
        result=result
    )
# =====================================================
# QUEUE MANAGEMENT PAGE
# =====================================================

@app.route("/queue")
def queue_page():

    queue = get_queue()

    return render_template(
        "queue.html",
        queue=queue,
        queue_size=queue_size(),
        slot_status=get_slot_status()
    )


# =====================================================
# ADD VEHICLE TO QUEUE
# ENQUEUE
# =====================================================

@app.route("/enqueue", methods=["POST"])
def add_to_queue():

    vehicle_no = request.form.get("vehicle_no")

    vehicle_type = request.form.get(
        "vehicle_type",
        "Normal"
    )

    success, message = enqueue(
        vehicle_no,
        vehicle_type
    )

    flash(message)

    return redirect(
        url_for("queue_page")
    )


# =====================================================
# PROCESS QUEUE + AUTOMATIC SLOT ALLOCATION
# =====================================================

@app.route("/dequeue", methods=["POST"])
def process_queue():

    # Remove first vehicle using FIFO
    vehicle = dequeue()

    if vehicle is None:

        flash("Queue is empty.")

        return redirect(url_for("queue_page"))


    vehicle_no = vehicle["vehicle_no"]

    vehicle_type = vehicle["vehicle_type"]


    # Automatically allocate correct slot
    slot, message = allocate_slot(
        vehicle_no,
        vehicle_type
    )


    # If slot is not available
    if slot is None:

        flash(message)

        return redirect(url_for("queue_page"))


    # Success
    flash(
        vehicle_no
        + " processed successfully. "
        + "Allocated Slot: "
        + slot
    )


    # Send vehicle to navigation
    return redirect(
        url_for(
            "navigation_page",
            vehicle_no=vehicle_no,
            slot=slot
        )
    )
# =====================================================
# BFS NAVIGATION
# =====================================================

@app.route("/navigation")
def navigation_page():

    vehicle_no = request.args.get("vehicle_no")

    slot = request.args.get("slot")


    # Find shortest path using BFS
    path = bfs(
        "ENTRY",
        slot
    )


    return render_template(
        "navigation.html",
        vehicle_no=vehicle_no,
        slot=slot,
        path=path
    )

# =====================================================
# QR GENERATION
# =====================================================

@app.route("/booking_qr/<vehicle_no>")
def booking_qr(vehicle_no):

    booking = find_booking(vehicle_no)

    if not booking:

        flash("Booking not found")

        return redirect(url_for("slots"))

    qr_data = f"""
SMART PARKING SYSTEM

Vehicle Number: {vehicle_no}
Slot: {booking['slot']}
Vehicle Type: {booking['vehicle_type']}
Status: {booking['status']}
"""

    qr = qrcode.QRCode(
        version=1,
        box_size=10,
        border=4
    )

    qr.add_data(qr_data)

    qr.make(fit=True)

    img = qr.make_image(
        fill_color="black",
        back_color="white"
    )

    buffer = io.BytesIO()

    img.save(
        buffer,
        format="PNG"
    )

    qr_image = base64.b64encode(
        buffer.getvalue()
    ).decode()

    return render_template(
        "qr.html",
        qr_image=qr_image,
        vehicle_no=vehicle_no,
        booking=booking
    )


# =====================================================
# RUN APPLICATION
# =====================================================

if __name__ == "__main__":

    app.run(
        debug=True
    )