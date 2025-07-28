from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, FloatField, IntegerField, TextAreaField, SelectField, DateField, TimeField, SubmitField
from wtforms.validators import DataRequired, Email, Length, NumberRange, ValidationError, EqualTo
from models.models import User, ParkingLot
from datetime import datetime, date

# Login Form
class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=4, max=80)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6, max=35)])

# Registration Form
class RegistrationForm(FlaskForm):
    name = StringField('Full Name', validators=[DataRequired(), Length(min=2, max=100)])
    username = StringField('Username', validators=[DataRequired(), Length(min=4, max=80)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6, max=35)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password', message='Passwords do not match.')])
    address = StringField('Address', validators=[DataRequired(), Length(max=200)])
    pin_code = StringField('Pin Code', validators=[DataRequired(), Length(min=6, max=6)])
    mobile = StringField('Phone Number', validators=[DataRequired(), Length(min=10, max=15)])

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Username already exists. Please choose a different one.')
    
    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email already exists. Please choose a different one.')
    
    def validate_mobile(self, mobile):
        user = User.query.filter_by(mobile=mobile.data).first()
        if user:
            raise ValidationError('Phone number already exists. Please choose a different one.')

# Manager Form
class ManagerForm(FlaskForm):
    name = StringField('Manager Name', validators=[DataRequired(), Length(min=2, max=100)])
    username = StringField('Manager ID', validators=[DataRequired(), Length(min=3, max=80)])
    mobile = StringField('Mobile Number', validators=[DataRequired(), Length(min=10, max=15)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6, max=35)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password', message="Passwords do not match.")])
    address = StringField('Address', validators=[DataRequired(), Length(max=200)])
    pin_code = StringField('Pin Code', validators=[DataRequired(), Length(min=6, max=6)])

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Manager ID already exists. Please choose a different one.')
    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email already exists. Please choose a different one.')
    def validate_mobile(self, mobile):
        user = User.query.filter_by(mobile=mobile.data).first()
        if user:
            raise ValidationError('Mobile number already exists. Please choose a different one.')

# Staff Form
class StaffForm(FlaskForm):
    name = StringField('Staff Name', validators=[DataRequired(), Length(min=2, max=100)])
    username = StringField('Staff ID', validators=[DataRequired(), Length(min=3, max=80)])
    mobile = StringField('Mobile Number', validators=[DataRequired(), Length(min=10, max=15)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6, max=35)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password', message="Passwords do not match.")])
    address = StringField('Address', validators=[DataRequired(), Length(max=200)])
    pin_code = StringField('Pin Code', validators=[DataRequired(), Length(min=6, max=6)])

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Staff ID already exists. Please choose a different one.')
    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email already exists. Please choose a different one.')
    def validate_mobile(self, mobile):
        user = User.query.filter_by(mobile=mobile.data).first()
        if user:
            raise ValidationError('Mobile number already exists. Please choose a different one.')

# Parking Lot Form
class ParkingLotForm(FlaskForm):
    parking_lot_id = StringField('Parking Lot ID', validators=[DataRequired(), Length(min=3, max=20)])
    prime_location_name = StringField('Prime Location', validators=[DataRequired(), Length(max=200)])
    address = StringField('Address', validators=[DataRequired(), Length(max=200)])
    pin_code = StringField('Pin Code', validators=[DataRequired(), Length(min=6, max=6)])
    latitude = FloatField('Latitude', validators=[DataRequired(), NumberRange(min=-90, max=90)])
    longitude = FloatField('Longitude', validators=[DataRequired(), NumberRange(min=-180, max=180)])
    price_per_hour = FloatField('Price per Hour (₹)', validators=[DataRequired(), NumberRange(min=1)])
    maximum_number_of_spots = IntegerField('Capacity (Total Slots)', validators=[DataRequired(), NumberRange(min=1, max=1000)])
    floors = IntegerField('Number of Floors', validators=[DataRequired(), NumberRange(min=1, max=10)])  # fixed typo: foors -> floors

    def validate_parking_lot_id(self, parking_lot_id):
        lot = ParkingLot.query.filter_by(parking_lot_id=parking_lot_id.data).first()
        if lot:
            raise ValidationError('Parking Lot ID already exists. Please choose a different one.')
    
def available_spots_count(self):
        """Get count of available parking spots for this lot"""
        from models.models import ParkingSpot
        return ParkingSpot.query.filter_by(lot_id=self.id, status='A').count()
    
def occupied_spots_count(self):
    #Get count of occupied parking spots for this lot
    from models.models import ParkingSpot
    return ParkingSpot.query.filter_by(lot_id=self.id, status='O').count()
    
def total_spots_count(self):
    #Get total number of parking spots for this lot
    from models.models import ParkingSpot
    return ParkingSpot.query.filter_by(lot_id=self.id).count()

# Book Parking Form
class BookParkingForm(FlaskForm):
    lot_id = SelectField('Select Parking Lot', coerce=int, validators=[DataRequired()], choices=[])
    vehicle_number = StringField('Vehicle Number', validators=[DataRequired(), Length(min=3, max=15)])
    vehicle_type = SelectField('Vehicle Type', choices=[('car', 'Car'), ('bike', 'Bike'), ('truck', 'Truck')], default='car', validators=[DataRequired()])
    booking_date = DateField('Booking Date', format='%d-%m-%Y', default=date.today, validators=[DataRequired()])
    booking_time = TimeField('Booking Time', format='%H:%M', default=datetime.now().time, validators=[DataRequired()])
    submit = SubmitField('Book Parking Spot')
    # duration = IntegerField('Duration (in hours)', validators=[DataRequired(), NumberRange(min=1)])
    def validate_booking_date(self, booking_date):
        if booking_date.data < date.today():
            raise ValidationError('Booking date cannot be in the past.')

    def validate_booking_time(self, booking_time):
        if self.booking_date.data == date.today() and booking_time.data < datetime.now().time():
            raise ValidationError('Booking time cannot be in the past for today.')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.lot_id.choices = [
            (lot.id, f"{lot.prime_location_name} - ₹{lot.price_per_hour}/hr ({lot.available_spots()} slots available)")
            for lot in ParkingLot.query.all() if lot.available_spots() > 0
        ]

# Payment Form
class PaymentForm(FlaskForm):
    amount = FloatField('Amount (₹)', validators=[DataRequired(), NumberRange(min=1)])
    payment_method = SelectField('Payment Method', choices=[
        ('credit_card', 'Credit Card'),
        ('debit_card', 'Debit Card'),
        ('net_banking', 'Net Banking'),
        ('upi', 'UPI')
    ], validators=[DataRequired()])
    card_number = StringField('Card Number', validators=[Length(min=16, max=16)])
    card_expiry = StringField('Card Expiry (MM/YY)', validators=[Length(min=5, max=5)])
    card_cvv = StringField('CVV', validators=[Length(min=3, max=3)])
    upi_id = StringField('UPI ID', validators=[Length(max=50)])
    notes = TextAreaField('Notes', validators=[Length(max=200)])

    def validate_card_number(self, card_number):
        if card_number.data and (not card_number.data.isdigit() or len(card_number.data) != 16):
            raise ValidationError('Invalid card number. It should be 16 digits long.')

    def validate_card_expiry(self, card_expiry):
        d = card_expiry.data
        if d and (len(d) != 5 or not d[:2].isdigit() or d[2] != '/' or not d[3:].isdigit()):
            raise ValidationError('Invalid card expiry format. Use MM/YY.')

    def validate_card_cvv(self, card_cvv):
        if card_cvv.data and (not card_cvv.data.isdigit() or len(card_cvv.data) != 3):
            raise ValidationError('Invalid CVV. It should be 3 digits long.')

    def validate_upi_id(self, upi_id):
        if upi_id.data and ('@' not in upi_id.data or len(upi_id.data) < 5):
            raise ValidationError('Invalid UPI ID. It should contain "@" and be at least 5 characters long.')

# Feedback Form
class FeedbackForm(FlaskForm):
    rating = IntegerField('Rating (1-5)', validators=[DataRequired(), NumberRange(min=1, max=5)])
    comments = TextAreaField('Comments', validators=[Length(max=500)])
    user_id = IntegerField('User ID', validators=[DataRequired()])

    def validate_user_id(self, user_id):
        user = User.query.get(user_id.data)
        if not user:
            raise ValidationError('Invalid User ID. User does not exist.')

# Contact Us Form
class ContactUsForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired(), Length(min=2, max=100)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    subject = StringField('Subject', validators=[DataRequired(), Length(min=5, max=200)])
    message = TextAreaField('Message', validators=[DataRequired(), Length(min=10, max=1000)])

    # Example: If you want to restrict to only alphabetic names (not usually a good idea)
    def validate_name(self, name):
        # Allow spaces and letters for human names
        if not all(c.isalpha() or c.isspace() for c in name.data):
            raise ValidationError('Name must contain only alphabetic characters and spaces.')

# Search Form
class SearchForm(FlaskForm):
    query = StringField('Search', validators=[DataRequired(), Length(min=2, max=100)])

    def validate_query(self, query):
        q = query.data.replace(' ', '')
        if not q.isalnum():
            raise ValidationError('Search query must contain only alphanumeric characters and spaces.')

# Parking History Form
class ParkingHistoryForm(FlaskForm):
    parking_lot_id = SelectField('Parking Lot', coerce=int, validators=[DataRequired()])
    from_date = DateField('From Date', format='%d-%m-%Y', validators=[DataRequired()])
    to_date = DateField('To Date', format='%d-%m-%Y', validators=[DataRequired()])

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.parking_lot_id.choices = [(0, 'All Parking Lots')] + [(lot.id, lot.prime_location_name) for lot in ParkingLot.query.all()]

# Edit profile Form
class EditProfileForm(FlaskForm):
    name = StringField('Full Name', validators=[DataRequired(), Length(min=2, max=100)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    mobile = StringField('Mobile Number', validators=[DataRequired(), Length(min=10, max=15)])
    address = TextAreaField('Address', validators=[DataRequired(), Length(max=200)])
    pin_code = StringField('Pin Code', validators=[DataRequired(), Length(min=6, max=6)])
    
    # Password change 
    current_password = PasswordField('Current Password')
    new_password = PasswordField('New Password', validators=[Length(min=6, max=35)])
    confirm_password = PasswordField('Confirm New Password', validators=[EqualTo('new_password', message='Passwords must match')])
    submit = SubmitField('Update Profile')

    def __init__(self, original_email, original_mobile, *args, **kwargs):
        super(EditProfileForm, self).__init__(*args, **kwargs)
        self.original_email = original_email
        self.original_mobile = original_mobile

    def validate_email(self, email):
        if email.data != self.original_email:
            user = User.query.filter_by(email=email.data).first()
            if user:
                raise ValidationError('Email already exists. Please choose a different one.')

    def validate_mobile(self, mobile):
        if mobile.data != self.original_mobile:
            user = User.query.filter_by(mobile=mobile.data).first()
            if user:
                raise ValidationError('Mobile number already exists. Please choose a different one.')

    def validate_current_password(self, current_password):
        if self.new_password.data and not current_password.data:
            raise ValidationError('Current password is required to set a new password.')

    def validate_new_password(self, new_password):
        if self.current_password.data and not new_password.data:
            raise ValidationError('New password is required.')