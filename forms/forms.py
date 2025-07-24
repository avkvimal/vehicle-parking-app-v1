# import necessary libraries and modules
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, FloatField, IntegerField, TextAreaField, SelectField, DateField, TimeField
from wtforms.validators import DataRequired, Email, Length, NumberRange, ValidationError
from models.models import User, ParkingLot

# Login Form
class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=4, max=80)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6, max=35)])

# Registration Form
class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=4, max=80)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6, max=35)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), Length(min=6, max=35)])
    address = StringField('Address', validators=[DataRequired(), Length(max=200)])
    pin_code = StringField('Pin Code', validators=[DataRequired(), Length(min=6, max=6)])
    phone_number = StringField('Phone Number', validators=[DataRequired(), Length(min=10, max=15)])

    # Custom validation for unique username
    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Username already exists. Please choose a different one.')
    
    # Custom validation for unique email
    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email already exists. Please choose a different one.')
    
    # Custom validation for phone number
    def validate_phone_number(self, phone_number):
        user = User.query.filter_by(phone_number=phone_number.data).first()
        if user:
            raise ValidationError('Phone number already exists. Please choose a different one.')

    # Custom validation for matching passwords
    def validate_confirm_password(self, confirm_password):
        if self.password.data != confirm_password.data:
            raise ValidationError('Passwords do not match.')
   
# Manager form
class ManagerForm(FlaskForm):
    name = StringField('Manager Name', validators=[DataRequired(), Length(min = 2, max=100)])
    username = StringField('Manager ID', validators=[DataRequired(), Length(min=3, max=80)])
    mobile = StringField('Mobile Number', validators=[DataRequired(), Length(min=10, max=15)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6, max=35)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), Length(min=6, max=35)])

    # Custom validation for unique manager username
    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Manager ID already exists. Please choose a different one.')
        
    # Custom validation for unique manager email
    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email already exists. Please choose a different one.')
        
    # Custom validation for mobile number
    def validate_mobile(self, mobile):
        user = User.query.filter_by(phone_number=mobile.data).first()
        if user:
            raise ValidationError('Mobile number already exists. Please choose a different one.')
    
    # Custom validation for matching passwords
    def validate_confirm_password(self, confirm_password):
        if self.password.data != confirm_password.data:
            raise ValidationError('Passwords do not match.')
        
# Staff Form
class StaffForm(FlaskForm):
    name = StringField('Staff Name', validators=[DataRequired(), Length(min=2, max=100)])
    username = StringField('Staff ID', validators=[DataRequired(), Length(min=3, max=80)])
    mobile = StringField('Mobile Number', validators=[DataRequired(), Length(min=10, max=15)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6, max=35)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), Length(min=6, max=35)])

    # Custom validation for unique staff username
    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Staff ID already exists. Please choose a different one.')
        
    # Custom validation for unique staff email
    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email already exists. Please choose a different one.')
        
    # Custom validation for mobile number
    def validate_mobile(self, mobile):
        user = User.query.filter_by(phone_number=mobile.data).first()
        if user:
            raise ValidationError('Mobile number already exists. Please choose a different one.')
    
    # Custom validation for matching passwords
    def validate_confirm_password(self, confirm_password):
        if self.password.data != confirm_password.data:
            raise ValidationError('Passwords do not match.')

# Parking Lot Form
class ParkingLotForm(FlaskForm):
    parking_lot_id = StringField('Parking Lot ID', validators=[DataRequired(), Length(min=3, max=20)])
    prime_location = StringField('Prime Location', validators=[DataRequired(), Length(max=200)])
    address = StringField('Address', validators=[DataRequired(), Length(max=200)])
    pin_code = StringField('Pin Code', validators=[DataRequired(), Length(min=6, max=6)])
    latitude = FloatField('Latitude', validators=[DataRequired(), NumberRange(min=-90, max=90)])
    longitude = FloatField('Longitude', validators=[DataRequired(), NumberRange(min=-180, max=180)])
    price_per_hour = FloatField('Price per Hour (₹)', validators=[DataRequired(), NumberRange(min=1)])
    maximum_number_of_slots = IntegerField('Capacity (Total Slots)', validators=[DataRequired(), NumberRange(min=1, max=1000)])
    foors = IntegerField('Number of Floors', validators=[DataRequired(), NumberRange(min=1, max=10)])
    
    # Validation for unique parking lot ID
    def validate_parking_lot_id(self, parking_lot_id):
        lot = ParkingLot.query.filter_by(parking_lot_id=parking_lot_id.data).first()
        if lot:
            raise ValidationError('Parking Lot ID already exists. Please choose a different one.')
        
# Book Parking Form
class BookParkingForm(FlaskForm):
    lot_id = SelectField('Select Parking Lot', coerce=int, validators=[DataRequired()])
    vehicle_number = StringField('Vehicle Number', validators=[DataRequired(), Length(min=3, max=15)])
    vehicle_type = SelectField('Vehicle Type', choices=[('car', 'car'), ('bike', 'bike'), ('truck', 'truck')], default='car', validators=[DataRequired()])
    booking_date = DateField('Booking Date', format='%Y-%m-%d', validators=[DataRequired()])
    booking_time = TimeField('Booking Time', format='%H:%M', validators=[DataRequired()])
    # duration = IntegerField('Duration (in hours)', validators=[DataRequired(), NumberRange

    def __init__(self, *args, **kwargs):
        super(BookParkingForm, self).__init__(*args, **kwargs)
        # Populate choice with available parking lots
        self.lot_id.choices = [
            (
                lot.id,
                f"{lot.prime_location} - ₹{lot.price_per_hour}/hr ({lot.get_available_slots_count()} slots available)"
            )
            for lot in ParkingLot.query.all() if lot.get_available_slots_count() > 0
        ]
                               
# Payment Form
class PaymentForm(FlaskForm):
    amount = FloatField('Amount (₹)', validators=[DataRequired(), NumberRange(min=1)])
    payment_method = SelectField('Payment Method', choices=[('credit_card', 'Credit Card'), ('debit_card', 'Debit Card'), ('net_banking', 'Net Banking'), ('upi', 'UPI')], validators=[DataRequired()])
    card_number = StringField('Card Number', validators=[Length(min=16, max=16)])
    card_expiry = StringField('Card Expiry (MM/YY)', validators=[Length(min=5, max=5)])
    card_cvv = StringField('CVV', validators=[Length(min=3, max=3)])
    upi_id = StringField('UPI ID', validators=[Length(max=50)])
    notes = TextAreaField('Notes', validators=[Length(max=200)])
    # Custom validation for card number
    def validate_card_number(self, card_number):
        if not card_number.data.isdigit() or len(card_number.data) != 16:
            raise ValidationError('Invalid card number. It should be 16 digits long.')
    # Custom validation for card expiry
    def validate_card_expiry(self, card_expiry):
        if len(card_expiry.data) != 5 or not card_expiry.data[0:2].isdigit() or not card_expiry.data[3:5].isdigit() or card_expiry.data[2] != '/':
            raise ValidationError('Invalid card expiry format. Use MM/YY format.')
    
    # Custom validation for CVV
    def validate_card_cvv(self, card_cvv):
        if not card_cvv.data.isdigit() or len(card_cvv.data) != 3:
            raise ValidationError('Invalid CVV. It should be 3 digits long.')   
    
# Custom validation for UPI ID
    def validate_upi_id(self, upi_id):
        if '@' not in upi_id.data or len(upi_id.data) < 5:
            raise ValidationError('Invalid UPI ID. It should contain "@" and be at least 5 characters long.')

# Feedback Form
class FeedbackForm(FlaskForm):
    rating = IntegerField('Rating (1-5)', validators=[DataRequired(), NumberRange(min=1, max=5)])
    comments = TextAreaField('Comments', validators=[Length(max=500)])
    user_id = IntegerField('User ID', validators=[DataRequired()])
    
    # Custom validation for rating
    def validate_rating(self, rating):
        if rating.data < 1 or rating.data > 5:
            raise ValidationError('Rating must be between 1 and 5.')

    # Custom validation for user ID
    def validate_user_id(self, user_id):
        user = User.query.get(user_id.data)
        if not user:
            raise ValidationError('Invalid User ID. User does not exist.')

# Contact Us Form
class ContactUsForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired(), Length(min=2, max=100)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    subject = StringField('Subject', validators=[DataRequired(), Length(max=200)])
    message = TextAreaField('Message', validators=[DataRequired(), Length(max=1000)])
    
    # Custom validation for email
    def validate_email(self, email):
        if not email.data or '@' not in email.data:
            raise ValidationError('Invalid email address.')
    
    # Custom validation for message length
    def validate_message(self, message):
        if len(message.data) < 10:
            raise ValidationError('Message must be at least 10 characters long.')
    
# Custom validation for subject length
    def validate_subject(self, subject):
        if len(subject.data) < 5:
            raise ValidationError('Subject must be at least 5 characters long.')
    if len(subject.data) > 200:
            raise ValidationError('Subject must not exceed 200 characters.')
    if len(message.data) > 1000:
            raise ValidationError('Message must not exceed 1000 characters.')
    if len(name.data) < 2:
            raise ValidationError('Name must be at least 2 characters long.')
    if len(name.data) > 100:
            raise ValidationError('Name must not exceed 100 characters.')
    if not name.data.isalpha():
            raise ValidationError('Name must contain only alphabetic characters.')
    if not email.data or '@' not in email.data:
            raise ValidationError('Invalid email address.')
    if not subject.data or len(subject.data) < 5:
            raise ValidationError('Subject must be at least 5 characters long.')
    if not message.data or len(message.data) < 10:
            raise ValidationError('Message must be at least 10 characters long.')
    if len(message.data) > 1000:
            raise ValidationError('Message must not exceed 1000 characters.')
    
# Search Form
class SearchForm(FlaskForm):
    query = StringField('Search', validators=[DataRequired(), Length(min=2, max=100)])
    
    # Custom validation for search query
    def validate_query(self, query):
        if len(query.data) < 2:
            raise ValidationError('Search query must be at least 2 characters long.')
        if len(query.data) > 100:
            raise ValidationError('Search query must not exceed 100 characters.')
        if not query.data.isalnum():
            raise ValidationError('Search query must contain only alphanumeric characters.')

# Parking History Form
class ParkingHistoryForm(FlaskForm):
    parking_lot_name = StringField('Parking Lot Name', coerce=int, choices=[], validators=[DataRequired()])
    from_date = DateField('From Date', format='%Y-%m-%d', validators=[DataRequired()])
    to_date = DateField('To Date', format='%Y-%m-%d', validators=[DataRequired()])

    def __init__(self, *args, **kwargs):
        super(ParkingHistoryForm, self).__init__(*args, **kwargs)
        # Populate choice with available parking lots
        self.parking_lot_name.choices = [('', 'All Parking Lots')] + [(lot.id, lot.prime_location_name) for lot in ParkingLot.query.all()]