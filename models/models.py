# Import Modules
from datetime import datetime, timezone, timedelta
import math
from controllers.extensions import db

# User Model
class User(db.Model):
    """User model admin, manager, staff and regular user"""
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    mobile = db.Column(db.String(15), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    address = db.Column(db.Text, nullable=True)
    pin_code = db.Column(db.String(6), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='user')
    created_at = db.Column(db.DateTime, default=datetime.now(timezone.utc))
    
    # Relationships with reservations
    reservations = db.relationship('Reservation', backref='user', lazy=True)

    def __repr__(self):
        return f'<User {self.username}>'
    
    def is_admin(self):
        """Check if user is admin"""
        return self.role == 'admin'
    
    def is_manager(self):
        """Check if user is manager"""
        return self.role == 'manager'
    
    def is_staff(self):
        """Check if user is staff"""
        return self.role == 'staff'

# ParkingLot Model (FIXED - Removed duplicate, no circular imports)
class ParkingLot(db.Model):
    """Parking lot model for parking lots"""
    
    id = db.Column(db.Integer, primary_key=True)
    parking_lot_id = db.Column(db.String(20), unique=True, nullable=False)  # User-friendly ID
    prime_location_name = db.Column(db.String(100))
    address = db.Column(db.Text, nullable=False)
    pin_code = db.Column(db.String(6), nullable=False)
    price_per_hour = db.Column(db.Float, nullable=False)
    maximum_number_of_spots = db.Column(db.Integer, nullable=False)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    floors = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now(timezone.utc))

    # Relationships with parking spots
    parking_spots = db.relationship("ParkingSpot", backref="parking_lot", lazy=True, cascade='all, delete-orphan')
    reservations = db.relationship(
        'Reservation',
        secondary='parking_spot',
        primaryjoin='ParkingLot.id == ParkingSpot.lot_id',
        secondaryjoin='ParkingSpot.id == Reservation.spot_id',
        viewonly=True
    )

    def __repr__(self):
        return f'<ParkingLot {self.prime_location_name}>'
    
    # FIXED: No circular imports - direct query access
    def available_spots(self):
        """Get count of available parking spots for this lot"""
        return ParkingSpot.query.filter_by(lot_id=self.id, status='A').count()
    
    def occupied_spots(self):
        """Get count of occupied parking spots for this lot"""
        return ParkingSpot.query.filter_by(lot_id=self.id, status='O').count()
    
    def get_spots_on_floor(self, floor_number):
        """Get all spots on a given floor"""
        return ParkingSpot.query.filter_by(lot_id=self.id, floor=floor_number).all()
    
    def available_spots_count(self):
        """Get count of available parking spots for this lot"""
        return ParkingSpot.query.filter_by(lot_id=self.id, status='A').count()
    
    def occupied_spots_count(self):
        """Get count of occupied parking spots for this lot"""
        return ParkingSpot.query.filter_by(lot_id=self.id, status='O').count()
    
    def total_spots_count(self):
        """Get total number of parking spots for this lot"""
        return ParkingSpot.query.filter_by(lot_id=self.id).count()

# ParkingSpot Model (ADDED - Was missing)
class ParkingSpot(db.Model):
    """Parking spot model for parking spots in a parking lot"""
    
    id = db.Column(db.Integer, primary_key=True)
    spot_number = db.Column(db.String(20), nullable=False)
    lot_id = db.Column(db.Integer, db.ForeignKey('parking_lot.id'), nullable=False)
    floor = db.Column(db.Integer, default=1, nullable=False)
    status = db.Column(db.String(1), default='A', nullable=False)  # A for Available, O for Occupied
    created_at = db.Column(db.DateTime, default=datetime.now(timezone.utc))
    vehicle_type = db.Column(db.String(20), nullable=False, default='car')

    # Relationships with reservations
    reservations = db.relationship('Reservation', backref='parking_spot', lazy=True)
    reservations = db.relationship('Reservation', backref='parking_spot', 
                                 cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<ParkingSpot {self.spot_number} - {self.status}>'
    
    def is_available(self):
        """Check if parking spot is available"""
        return self.status == 'A'
    
    def get_current_reservation(self):
        """Get current reservation for this parking spot"""
        return Reservation.query.filter_by(
            spot_id=self.id,
            leaving_timestamp=None
        ).first()
    def delete_with_cleanup(self):
        """Delete spot with proper cleanup of related data"""
        # End any active reservations
        active_reservations = Reservation.query.filter_by(
            parking_spot_id=self.id,
            status='active'
        ).all()
        
        for reservation in active_reservations:
            reservation.end_time = datetime.now(timezone.utc)
            reservation.status = 'completed'
        
        db.session.delete(self)

# Reservation Model (FIXED - Removed duplicate end_time assignment and fixed method reference)
class Reservation(db.Model):
    """Reservation model for parking spot reservations"""
    
    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.String(20), unique=True, nullable=False)  # Unique booking ID
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    spot_id = db.Column(db.Integer, db.ForeignKey('parking_spot.id'), nullable=False)
    parking_timestamp = db.Column(db.DateTime, default=datetime.now(timezone.utc))
    leaving_timestamp = db.Column(db.DateTime, nullable=True)  # Nullable if not yet left
    parking_cost = db.Column(db.Float, nullable=True)  # Nullable until leaving
    vehicle_number = db.Column(db.String(20), nullable=False)
    vehicle_type = db.Column(db.String(20), nullable=False, default='car')  
    booking_date = db.Column(db.Date, nullable=False, default=lambda: datetime.now(timezone.utc).date())
    booking_time = db.Column(db.Time, nullable=False, default=lambda: datetime.now(timezone.utc).time())
    payment_status = db.Column(db.String(20), default='pending', nullable=False)  # e.g., pending, completed, cancelled
    payment_method = db.Column(db.String(20), default='online', nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now(timezone.utc))

    # Relationships are defined via backref in other models

    def __repr__(self):
        return f'<Reservation {self.id} by User {self.user_id}>'
    
    
    def calculate_cost(self):
        """Calculate parking cost based on actual parking duration"""
        if not self.leaving_timestamp:
            return 0  # No cost until parking is ended
        
        # Calculate duration from parking_timestamp to leaving_timestamp
        duration = self.leaving_timestamp - self.parking_timestamp
        if duration.total_seconds() < 90:
            return 0
        hours = max(0.5, math.ceil(duration.total_seconds() / 3600))
        
        # Get the hourly rate from the parking lot
        hourly_rate = self.parking_spot.parking_lot.price_per_hour
        return hours * hourly_rate
    
    def get_duration(self):
        """Get duration of parking with consistent timezone handling"""
        if not self.parking_timestamp:
            return timedelta(0)
        
        # FIXED: Always convert to UTC for consistent calculation
        if self.parking_timestamp.tzinfo is None:
            parking_start = self.parking_timestamp.replace(tzinfo=timezone.utc)
        else:
            parking_start = self.parking_timestamp.astimezone(timezone.utc)
        
        # Handle end_time consistently
        if self.leaving_timestamp:
            if self.leaving_timestamp.tzinfo is None:
                end_time = self.leaving_timestamp.replace(tzinfo=timezone.utc)
            else:
                end_time = self.leaving_timestamp.astimezone(timezone.utc)
        else:
            end_time = datetime.now(timezone.utc)
        
        # Calculate duration in UTC (eliminates timezone confusion)
        duration = end_time - parking_start
        
        # Safety check for negative durations
        if duration.total_seconds() < 0:
            return timedelta(0)
        
        return duration
    
    def is_active(self):
        """Check if reservation is still active"""
        return self.leaving_timestamp is None

# Payment Model (FIXED - Better relationship definition)
class Payment(db.Model):
    """Payment model for parking reservations"""
    
    id = db.Column(db.Integer, primary_key=True)
    reservation_id = db.Column(db.Integer, db.ForeignKey('reservation.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    payment_method = db.Column(db.String(20), default='online', nullable=False)  # e.g., online, cash
    status = db.Column(db.String(20), default='pending', nullable=False)  # e.g., pending, completed, failed
    transaction_id = db.Column(db.String(50), unique=True, nullable=True)  # Unique transaction ID
    created_at = db.Column(db.DateTime, default=datetime.now(timezone.utc))

    reservation = db.relationship('Reservation', backref='payments', lazy=True)
    
    def __repr__(self):
        return f'<Payment {self.transaction_id} - ₹{self.amount}>'
