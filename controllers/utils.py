# Import modules
from datetime import datetime, timedelta
from models.models import ParkingLot, ParkingSpot, Reservation, User
from controllers.extensions import db

# Allocate a parking spot to a user
def allocate_parking_spot(lot_id):
    """Allocate first available parking spot in the specified lot"""
    available_spot = ParkingSpot.query.filter_by(lot_id=lot_id, status='A').first()

    # Check if spot is available
    if available_spot:
        # FIXED: Use 'O' (letter O) instead of '0' (zero)
        available_spot.status = 'O'
        db.session.commit()
        return available_spot
    
    return None

# Release a parking spot
def release_parking_spot(spot_id):
    """Release a parking spot by setting its status to available"""
    spot = ParkingSpot.query.get(spot_id)

    if not spot:
        return None, "Parking spot not found"
    
    # Find active reservation for the spot
    reservation = Reservation.query.filter_by(spot_id=spot_id, leaving_timestamp=None).first()

    if not reservation:
        return None, "No active reservation found for this spot"

    # Update reservation leaving timestamp
    reservation.leaving_timestamp = datetime.now()
    # Calculate parking cost
    reservation.parking_cost = reservation.calculate_cost()
    # Update spot status to available
    spot.status = 'A'
    db.session.commit()

    return reservation, None

def get_dashboard_stats():
    """Get statistics for admin dashboard"""
    total_lots = ParkingLot.query.count()
    total_spots = ParkingSpot.query.count()
    # FIXED: Use 'O' (letter O) instead of '0' (zero)
    occupied_spots = ParkingSpot.query.filter_by(status='O').count()
    available_spots = ParkingSpot.query.filter_by(status='A').count()
    total_users = User.query.filter_by(role='user').count()
    active_reservations = Reservation.query.filter(Reservation.leaving_timestamp.is_(None)).count()

    return {
        'total_lots': total_lots,
        'total_spots': total_spots,
        'occupied_spots': occupied_spots,
        'available_spots': available_spots,
        'total_users': total_users,
        'active_reservations': active_reservations
    }

# User Dashboard Stats
def get_user_dashboard_stats(user_id):
    """Get user specific dashboard statistics"""
    total_reservations = Reservation.query.filter_by(user_id=user_id).count()
    active_reservations = Reservation.query.filter_by(user_id=user_id, leaving_timestamp=None).count()
    completed_reservations = Reservation.query.filter(
        Reservation.user_id==user_id, 
        Reservation.leaving_timestamp.is_not(None)
    ).all()

    total_spent = sum(r.parking_cost or 0 for r in completed_reservations)

    return {
        'total_reservations': total_reservations,
        'active_reservations': active_reservations,
        'total_spent': total_spent,
        'completed_reservations': len(completed_reservations)  # FIXED: Return count, not list
    }

# FIXED: Create parking spots for a new lot
def create_parking_spots_for_lot(lot_id, num_spots):
    """Create parking spots for a new parking lot"""
    lot = ParkingLot.query.get(lot_id)
    if not lot:
        return False
    
    spots_per_floor = num_spots // lot.floors
    remaining_spots = num_spots % lot.floors

    spot_counter = 1
    for floor in range(1, lot.floors + 1):
        # Calculate number of spots for this floor
        floor_spots = spots_per_floor + (1 if remaining_spots > 0 else 0)
        if remaining_spots > 0:
            remaining_spots -= 1  # FIXED: Decrement remaining_spots
        
        for i in range(1, floor_spots + 1):
            spot = ParkingSpot(
                lot_id=lot_id,
                spot_number=f"{lot.parking_lot_id}-F{floor:02d}-{i:03d}",
                floor=floor,
                status='A',  # Set status to available
                vehicle_type='car'  # Default vehicle type
            )
            db.session.add(spot)
            spot_counter += 1

    db.session.commit()
    return True

# Generate unique booking ID
def generate_booking_id():
    """Generate a unique booking ID for reservations"""
    import random
    import string
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    random_suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f"BOOK-{timestamp}-{random_suffix}"

# Generate unique transaction ID
def generate_transaction_id():
    """Generate a unique transaction ID for payments"""
    import random
    import string
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    random_suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f"TXN-{timestamp}-{random_suffix}"

def format_duration(duration):
    """Format duration in HH:MM:SS"""
    if not duration:
        return "N/A"
    total_seconds = int(duration.total_seconds())
    hours, remainder = divmod(total_seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    
    if hours > 0:
        return f"{hours:02}:{minutes:02}:{seconds:02}"
    else:
        return f"{minutes:02}:{seconds:02}"
