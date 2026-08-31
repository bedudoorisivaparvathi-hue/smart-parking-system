from slot_allocation import (
    get_slot_status,
    get_slots_for_vehicle
)


# =====================================================
# AI SLOT PREDICTION
# Predict the best available slot
# =====================================================

def predict_best_slot(vehicle_type="Normal"):

    # Get all current slot statuses
    slot_status = get_slot_status()

    # Get allowed slots for vehicle type
    allowed_slots = get_slots_for_vehicle(
        vehicle_type
    )

    # Find first available suitable slot
    for slot in allowed_slots:

        if (
            slot_status[slot]["status"]
            == "Available"
        ):

            return {
                "slot": slot,
                "vehicle_type": vehicle_type,
                "prediction": (
                    "Best available slot predicted successfully."
                )
            }

    return {
        "slot": None,
        "vehicle_type": vehicle_type,
        "prediction": (
            "No suitable slot available."
        )
    }