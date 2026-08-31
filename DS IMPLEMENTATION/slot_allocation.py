import sqlite3


# =====================================================
# DATA STRUCTURE 1: ARRAY / LIST
# PARKING SLOT CATEGORIES
# =====================================================

NORMAL_SLOTS = [
    "A1", "A2", "A3", "A4", "A5",
    "A6", "A7", "A8", "A9", "A10"
]

EV_SLOTS = [
    "B1", "B2", "B3", "B4", "B5"
]

ACCESSIBLE_SLOTS = [
    "B6", "B7", "B8", "B9", "B10"
]


# All slots
slots = NORMAL_SLOTS + EV_SLOTS + ACCESSIBLE_SLOTS


# =====================================================
# DATA STRUCTURE 2: HASH MAP
# Vehicle Number -> Booking Details
# =====================================================

bookings = {}


# =====================================================
# DATA STRUCTURE 3: LINKED LIST
# BOOKING HISTORY
# =====================================================

class BookingNode:

    def __init__(self, vehicle_no, vehicle_type, slot, status):

        self.vehicle_no = vehicle_no
        self.vehicle_type = vehicle_type
        self.slot = slot
        self.status = status
        self.next = None


class BookingHistory:

    def __init__(self):

        self.head = None


    def add_booking(
        self,
        vehicle_no,
        vehicle_type,
        slot,
        status
    ):

        new_node = BookingNode(
            vehicle_no,
            vehicle_type,
            slot,
            status
        )

        # First node
        if self.head is None:

            self.head = new_node

            return


        # Add at end
        current = self.head

        while current.next:

            current = current.next

        current.next = new_node


    def get_history(self):

        history = []

        current = self.head

        while current:

            history.append({
                "vehicle_no": current.vehicle_no,
                "vehicle_type": current.vehicle_type,
                "slot": current.slot,
                "status": current.status
            })

            current = current.next

        return history


# Linked List Object
booking_history = BookingHistory()


# =====================================================
# DATABASE CONNECTION
# =====================================================

def get_connection():

    return sqlite3.connect("parking.db")


# =====================================================
# GET SLOT CATEGORY
# =====================================================

def get_slot_category(slot):

    if slot in NORMAL_SLOTS:

        return "Normal"

    elif slot in EV_SLOTS:

        return "EV"

    elif slot in ACCESSIBLE_SLOTS:

        return "Accessible"

    return "Unknown"


# =====================================================
# GET SLOTS BASED ON VEHICLE TYPE
# =====================================================

def get_slots_for_vehicle(vehicle_type):

    vehicle_type = vehicle_type.lower()

    if vehicle_type == "ev":

        return EV_SLOTS

    elif vehicle_type == "accessible":

        return ACCESSIBLE_SLOTS

    else:

        return NORMAL_SLOTS


# =====================================================
# CHECK DUPLICATE VEHICLE
# =====================================================

def get_vehicle_booking(vehicle_no):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        SELECT vehicle_no, vehicle_type, slot, status
        FROM parking
        WHERE vehicle_no = ?
    """, (vehicle_no,))

    booking = cursor.fetchone()

    conn.close()

    return booking


# =====================================================
# GET OCCUPIED + RESERVED SLOTS
# =====================================================

def get_unavailable_slots():

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        SELECT slot
        FROM parking
        WHERE status IN ('Occupied', 'Reserved')
    """)

    unavailable = [
        row[0]
        for row in cursor.fetchall()
    ]

    conn.close()

    return unavailable


# =====================================================
# ALLOCATE SLOT
# =====================================================

def allocate_slot(
    vehicle_no,
    vehicle_type="Normal"
):

    vehicle_no = vehicle_no.upper().strip()


    # Empty validation
    if not vehicle_no:

        return None, "Please enter vehicle number."


    # Check existing booking
    existing = get_vehicle_booking(vehicle_no)

    if existing:

        return (
            existing[2],
            "Vehicle already has slot "
            + existing[2]
        )


    # Get correct category slots
    allowed_slots = get_slots_for_vehicle(
        vehicle_type
    )


    # Get unavailable slots
    unavailable = get_unavailable_slots()


    # Find first available slot
    for slot in allowed_slots:

        if slot not in unavailable:

            conn = get_connection()

            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO parking
                (
                    vehicle_no,
                    vehicle_type,
                    slot,
                    status
                )
                VALUES (?, ?, ?, ?)
            """, (
                vehicle_no,
                vehicle_type,
                slot,
                "Occupied"
            ))

            conn.commit()

            conn.close()


            # Add to Hash Map
            bookings[vehicle_no] = {
                "slot": slot,
                "vehicle_type": vehicle_type,
                "status": "Occupied"
            }


            # Add to Linked List History
            booking_history.add_booking(
                vehicle_no,
                vehicle_type,
                slot,
                "Occupied"
            )


            return (
                slot,
                vehicle_type
                + " slot allocated successfully!"
            )


    return (
        None,
        vehicle_type
        + " parking slots are full."
    )


# =====================================================
# RESERVE SLOT
# =====================================================

def reserve_slot(
    vehicle_no,
    vehicle_type="Normal"
):

    vehicle_no = vehicle_no.upper().strip()


    if not vehicle_no:

        return None, "Please enter vehicle number."


    # Check duplicate booking
    existing = get_vehicle_booking(vehicle_no)

    if existing:

        return (
            existing[2],
            "Vehicle already has slot "
            + existing[2]
        )


    allowed_slots = get_slots_for_vehicle(
        vehicle_type
    )

    unavailable = get_unavailable_slots()


    # Find first available slot
    for slot in allowed_slots:

        if slot not in unavailable:

            conn = get_connection()

            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO parking
                (
                    vehicle_no,
                    vehicle_type,
                    slot,
                    status
                )
                VALUES (?, ?, ?, ?)
            """, (
                vehicle_no,
                vehicle_type,
                slot,
                "Reserved"
            ))

            conn.commit()

            conn.close()


            # Hash Map
            bookings[vehicle_no] = {
                "slot": slot,
                "vehicle_type": vehicle_type,
                "status": "Reserved"
            }


            # Linked List
            booking_history.add_booking(
                vehicle_no,
                vehicle_type,
                slot,
                "Reserved"
            )


            return (
                slot,
                vehicle_type
                + " slot reserved successfully!"
            )


    return (
        None,
        vehicle_type
        + " parking slots are full."
    )


# =====================================================
# GET ALL CURRENT BOOKINGS
# =====================================================

def get_all_bookings():

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            vehicle_no,
            vehicle_type,
            slot,
            status
        FROM parking
        ORDER BY id DESC
    """)

    data = cursor.fetchall()

    conn.close()


    # Rebuild Hash Map from database
    bookings.clear()

    for row in data:

        vehicle_no = row[0]

        bookings[vehicle_no] = {
            "vehicle_type": row[1],
            "slot": row[2],
            "status": row[3]
        }


    return data


# =====================================================
# GET BOOKING HISTORY
# LINKED LIST TRAVERSAL
# =====================================================

def get_booking_history():

    return booking_history.get_history()


# =====================================================
# GET SLOT STATUS
# =====================================================

def get_slot_status():

    status = {}


    # Initially all slots available
    for slot in slots:

        status[slot] = {
            "status": "Available",
            "category": get_slot_category(slot)
        }


    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        SELECT slot, status
        FROM parking
    """)

    rows = cursor.fetchall()

    conn.close()


    # Update dynamic status
    for slot, current_status in rows:

        if slot in status:

            status[slot]["status"] = current_status


    return status


# =====================================================
# GET BOOKING BY VEHICLE
# HASH MAP LOOKUP
# =====================================================

def find_booking(vehicle_no):

    vehicle_no = vehicle_no.upper().strip()


    # Check Hash Map first
    if vehicle_no in bookings:

        return bookings[vehicle_no]


    # Database fallback
    booking = get_vehicle_booking(vehicle_no)


    if booking:

        return {
            "vehicle_no": booking[0],
            "vehicle_type": booking[1],
            "slot": booking[2],
            "status": booking[3]
        }


    return None


# =====================================================
# CANCEL / DELETE BOOKING
# =====================================================

def delete_booking(vehicle_no):

    vehicle_no = vehicle_no.upper().strip()


    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM parking
        WHERE vehicle_no = ?
    """, (vehicle_no,))

    deleted = cursor.rowcount

    conn.commit()

    conn.close()


    # Remove from Hash Map
    if vehicle_no in bookings:

        del bookings[vehicle_no]


    if deleted > 0:

        return True, "Booking cancelled successfully."

    else:

        return False, "Vehicle booking not found."


# =====================================================
# GET SLOT STATISTICS
# =====================================================

def get_slot_statistics():

    slot_status = get_slot_status()


    total = len(slots)

    available = 0
    occupied = 0
    reserved = 0


    for data in slot_status.values():

        if data["status"] == "Available":

            available += 1

        elif data["status"] == "Occupied":

            occupied += 1

        elif data["status"] == "Reserved":

            reserved += 1


    return {
        "total": total,
        "available": available,
        "occupied": occupied,
        "reserved": reserved
    }