from collections import deque


# Queue Data Structure
# FIFO = First In First Out

vehicle_queue = deque()


# Add vehicle to rear of queue
def enqueue(vehicle_no, vehicle_type="Normal"):

    vehicle_no = vehicle_no.upper().strip()

    if not vehicle_no:
        return False, "Enter vehicle number."

    # Check duplicate vehicle
    for vehicle in vehicle_queue:

        if vehicle["vehicle_no"] == vehicle_no:

            return False, "Vehicle already exists in queue."

    vehicle_queue.append({
        "vehicle_no": vehicle_no,
        "vehicle_type": vehicle_type
    })

    return True, "Vehicle added to queue successfully."


# Remove first vehicle from queue
def dequeue():

    if len(vehicle_queue) == 0:

        return None

    return vehicle_queue.popleft()


# Get all vehicles
def get_queue():

    return list(vehicle_queue)


# Get queue size
def queue_size():

    return len(vehicle_queue)