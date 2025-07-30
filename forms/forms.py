from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, FloatField, IntegerField, TextAreaField, RadioField, SelectField, DateField, TimeField, SubmitField
from wtforms.validators import DataRequired, Email, Length, NumberRange, ValidationError, EqualTo, Regexp
from models.models import User, ParkingLot, ParkingSpot
from datetime import datetime, date, timezone, timedelta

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
    floors = IntegerField('Number of Floors', validators=[DataRequired(), NumberRange(min=1, max=10)])

    def validate_parking_lot_id(self, parking_lot_id):
        lot = ParkingLot.query.filter_by(parking_lot_id=parking_lot_id.data).first()
        if lot:
            raise ValidationError('Parking Lot ID already exists. Please choose a different one.')

class BookParkingForm(FlaskForm):
    lot_id = SelectField(
        'Select Parking Lot',
        validators=[DataRequired(message="Please select a parking lot")],
        coerce=int
    )
    spot_id = SelectField(
        'Select Parking Spot',
        validators=[DataRequired(message="Please select a specific parking spot")],
        coerce=int
    )
    vehicle_number = StringField(
        'Vehicle Number',
        validators=[
            DataRequired(message="Vehicle number is required"),
            Length(min=4, max=15, message="Vehicle number must be between 4-15 characters"),
            Regexp('^[A-Za-z0-9]+$', message="Vehicle number can only contain letters and numbers")
        ]
    )
    vehicle_type = SelectField( 'Vehicle Type', choices=[('car', 'Car'), ('bike', 'Bike'), ('truck', 'Truck')],default='car', validators=[DataRequired()])
    booking_date = DateField('Booking Date', format='%Y-%m-%d', validators=[DataRequired(message="Please select a booking date")], render_kw={'type': 'date'})
    booking_time = TimeField('Booking Time', format='%H:%M', default=lambda: datetime.now(timezone(timedelta(hours=5, minutes=31))).time(), validators=[DataRequired()])
    submit = SubmitField('Book Parking Spot')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.lot_id.choices = [(0, 'Select a parking lot...')]
        self.spot_id.choices = [(0, 'Select a lot first...')]
    
    def populate_lot_choices(self):
        """Populate lot choices with available spots"""
        try:
            lot_choices = [(0, 'Select a parking lot...')]
            lots = ParkingLot.query.all()
            for lot in lots:
                available_count = self._get_available_spots(lot.id)
                if available_count > 0:
                    choice_label = f"{lot.prime_location_name} - ₹{lot.price_per_hour}/hr ({available_count} available)"
                    lot_choices.append((lot.id, choice_label))
            self.lot_id.choices = lot_choices
        except RuntimeError:
            # Handle case when there's no application context
            self.lot_id.choices = [(0, 'Select a parking lot...')]

    def populate_spot_choices(self, lot_id):
        """Populate spot choices for a specific lot"""
        try:
            if not lot_id or lot_id == 0:
                self.spot_id.choices = [(0, 'Select a lot first...')]
                return
            
            spot_choices = [(0, 'Select a parking spot...')]
            available_spots = ParkingSpot.query.filter_by(lot_id=lot_id, status='A').all()
            for spot in available_spots:
                spot_choices.append((spot.id, f"Spot {spot.spot_number}"))
            self.spot_id.choices = spot_choices
        except RuntimeError:
            # Handle case when there's no application context
            self.spot_id.choices = [(0, 'Select a parking spot...')]

    def validate_booking_date(self, booking_date):
        """Ensure booking date is not in the past"""
        ist = timezone(timedelta(hours=5, minutes=29))
        today_ist = datetime.now(ist).date()
        if booking_date.data < today_ist:
            raise ValidationError('Booking date cannot be in the past.')

    def validate_booking_time(self, booking_time):
        ist = timezone(timedelta(hours=5, minutes=29))
        now_ist = datetime.now(ist)
        today_ist = now_ist.date()
        current_time_ist = now_ist.time()

        if self.booking_date.data == today_ist and booking_time.data < current_time_ist:
            raise ValidationError('Booking time cannot be in the past for today.')

    
    def validate_lot_id(self, field):
        if not field.data or field.data == 0:
            raise ValidationError('Please select a parking lot')

    def validate_spot_id(self, field):
        if not field.data or field.data == 0:
            raise ValidationError('Please select a parking spot')
        try:
            # Additional validation to ensure spot exists and is available
            spot = ParkingSpot.query.get(field.data)
            if not spot:
                raise ValidationError('Selected parking spot does not exist')
            if spot.status != 'A':
                raise ValidationError('Selected parking spot is no longer available')
        except RuntimeError:
            pass
        
    
    """def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.lot_id.choices = [
            (lot.id, f"{lot.prime_location_name} - ₹{lot.price_per_hour}/hr ({self._get_available_spots(lot.id)} available)")
            for lot in ParkingLot.query.all() if self._get_available_spots(lot.id) > 0
        ]"""
    
    def _get_available_spots(self, lot_id):
        """Helper method to get available spots count"""
        try:
            return ParkingSpot.query.filter_by(lot_id=lot_id, status='A').count()
        except RuntimeError:
            # Handle case when there's no application context
            return 0

# Payment Form with better conditional validation
class PaymentForm(FlaskForm):
    amount = FloatField('Amount (₹)', validators=[DataRequired(), NumberRange(min=1)])
    payment_method = SelectField('Payment Method', choices=[
        ('credit_card', 'Credit Card'),
        ('debit_card', 'Debit Card'),
        ('net_banking', 'Net Banking'),
        ('upi', 'UPI')
    ], validators=[DataRequired()])
    card_number = StringField('Card Number')
    card_expiry = StringField('Card Expiry (MM/YY)')
    card_cvv = StringField('CVV')
    upi_id = StringField('UPI ID')
    notes = TextAreaField('Notes', validators=[Length(max=200)])

    def validate_card_number(self, card_number):
        if self.payment_method.data in ['credit_card', 'debit_card']:
            if not card_number.data:
                raise ValidationError('Card number is required for card payments.')
            if not card_number.data.isdigit() or len(card_number.data) != 16:
                raise ValidationError('Invalid card number. It should be 16 digits long.')

    def validate_card_expiry(self, card_expiry):
        if self.payment_method.data in ['credit_card', 'debit_card']:
            if not card_expiry.data:
                raise ValidationError('Card expiry is required for card payments.')
            d = card_expiry.data
            if len(d) != 5 or not d[:2].isdigit() or d[2] != '/' or not d[3:].isdigit():
                raise ValidationError('Invalid card expiry format. Use MM/YY.')

    def validate_card_cvv(self, card_cvv):
        if self.payment_method.data in ['credit_card', 'debit_card']:
            if not card_cvv.data:
                raise ValidationError('CVV is required for card payments.')
            if not card_cvv.data.isdigit() or len(card_cvv.data) != 3:
                raise ValidationError('Invalid CVV. It should be 3 digits long.')

    def validate_upi_id(self, upi_id):
        if self.payment_method.data == 'upi':
            if not upi_id.data:
                raise ValidationError('UPI ID is required for UPI payments.')
            if '@' not in upi_id.data or len(upi_id.data) < 5:
                raise ValidationError('Invalid UPI ID format.')

# Feedback Form
class FeedbackForm(FlaskForm):
    rating = IntegerField('Rating (1-5)', validators=[DataRequired(), NumberRange(min=1, max=5)])
    comments = TextAreaField('Comments', validators=[Length(max=500)])
    user_id = IntegerField('User ID', validators=[DataRequired()])

    def validate_user_id(self, user_id):
        user = User.query.get(user_id.data)
        if not user:
            raise ValidationError('Invalid User ID. User does not exist.')

# IMPROVED: Contact Us Form with better name validation
class ContactUsForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired(), Length(min=2, max=100)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    subject = StringField('Subject', validators=[DataRequired(), Length(min=5, max=200)])
    message = TextAreaField('Message', validators=[DataRequired(), Length(min=10, max=1000)])

    def validate_name(self, name):
        # More flexible name validation
        allowed_chars = set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ \'-.')
        if not all(c in allowed_chars for c in name.data):
            raise ValidationError('Name contains invalid characters.')

# Search Form
class SearchForm(FlaskForm):
    query = StringField('Search', validators=[DataRequired(), Length(min=2, max=100)])

    def validate_query(self, query):
        q = query.data.replace(' ', '')
        if not q.isalnum():
            raise ValidationError('Search query must contain only alphanumeric characters and spaces.')

# FIXED: Parking History Form with proper choices
class ParkingHistoryForm(FlaskForm):
    parking_lot_id = SelectField('Parking Lot', coerce=int, validators=[DataRequired()])
    from_date = DateField('From Date', format='%d-%m-%Y', validators=[DataRequired()])
    to_date = DateField('To Date', format='%d-%m-%Y', validators=[DataRequired()])

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.parking_lot_id.choices = [(0, 'All Parking Lots')] + [
            (lot.id, lot.prime_location_name) for lot in ParkingLot.query.all()
        ]

# Edit Profile Form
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
