from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import login_required, current_user
from werkzeug.security import check_password_hash, generate_password_hash
from datetime import datetime, timezone, timedelta
import uuid

from controllers.extensions import db  # Import db from extensions, not from app
from models.models import User, ParkingLot, ParkingSpot, Reservation
from controllers.utils import (allocate_parking_spot, release_parking_spot, get_dashboard_stats, get_user_dashboard_stats, create_parking_spots_for_lot, format_duration)
from forms.forms import LoginForm, RegistrationForm, ParkingLotForm, BookParkingForm, EditProfileForm

# Create a Blueprint instead of using app directly
main = Blueprint('main', __name__)


# Decorator required login
def login_required(f):
    """Decorator to require login"""
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('main.login'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

# Decorator for admin access
def admin_required(f):
    """Decorator to require admin access"""
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('main.login'))
        
        user = User.query.get(session['user_id'])
        
        if not user:
            flash('User not found. Please log in again.', 'danger')
            session.clear()  # Clear invalid session
            return redirect(url_for('main.login'))
        
        if not user.is_admin():
            flash('Admin access required.', 'danger')
            return redirect(url_for('main.user_dashboard'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

@main.route('/')
def index():
    """Render the home page"""
    total_lots = ParkingLot.query.count()
    total_spots = ParkingSpot.query.count()
    available_spots = ParkingSpot.query.filter_by(status='A').count()
    
    return render_template('index.html', 
                           total_lots=total_lots,
                           total_spots=total_spots,
                           available_spots=available_spots)

@main.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
        if user and user.is_admin():
            return redirect(url_for('main.admin_dashboard'))
        return redirect(url_for('main.user_dashboard'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        
        if user and check_password_hash(user.password_hash, form.password.data):
            session['user_id'] = user.id
            session['username'] = user.username
            session['role'] = user.role

            flash(f'Welcome back, {user.name}!', 'success')

            if user.is_admin():
                return redirect(url_for('main.admin_dashboard'))
            return redirect(url_for('main.user_dashboard'))
        else:
            flash('Invalid username or password.', 'danger')
    return render_template('login.html', form=form)

@main.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    
    if 'user_id' in session:
        flash('You are already logged in.', 'warning')
        return redirect(url_for('main.user_dashboard'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        existing_user = User.query.filter_by(username=form.username.data).first()
        if existing_user:
            flash('Username already exists. Please choose a different one.', 'danger')
            return redirect(url_for('main.register'))
        
        new_user = User(
            username=form.username.data,
            password_hash=generate_password_hash(form.password.data),
            name=form.name.data,
            mobile=form.mobile.data,
            email=form.email.data,
            address=form.address.data,
            pin_code=form.pin_code.data,
            role='user'  # Default role for new users
        )
        db.session.add(new_user)
        db.session.commit()
        
        flash('Registration successful! You can now log in.', 'success')
        return redirect(url_for('main.login'))
    
    return render_template('register_new.html', form=form)

@main.route('/logout')
def logout():
    """User logout"""
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('main.index'))

# Admin Dashboard
@main.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    """Render admin dashboard with statistics"""
    stats = get_dashboard_stats()
    recent_reservations = Reservation.query.order_by(Reservation.parking_timestamp.desc()).limit(10).all()

    return render_template('admin_dashboard.html', stats=stats, recent_reservations=recent_reservations, format_duration=format_duration)

@main.route('/admin/lots')
@admin_required
def manage_lots():
    """Render parking lots management page"""
    form = ParkingLotForm()
    lots = ParkingLot.query.all()
    
    # Calculate counts for each lot and add as attributes
    for lot in lots:
        # Calculate available spots
        lot.available_spots_count = ParkingSpot.query.filter_by(
            lot_id=lot.id, 
            status='A'
        ).count()
        
        # Calculate occupied spots
        lot.occupied_spots_count = ParkingSpot.query.filter_by(
            lot_id=lot.id, 
            status='O'
        ).count()
        
        # Calculate total spots
        lot.total_spots_count = ParkingSpot.query.filter_by(
            lot_id=lot.id
        ).count()
    
    
    return render_template('manage_lots.html', lots=lots, form=form)

@main.route('/admin/lots/new', methods=['GET', 'POST'])
@admin_required
def new_lot():
    """Create a new parking lot"""
    form = ParkingLotForm()
    if form.validate_on_submit():
        lot = ParkingLot(
            parking_lot_id=form.parking_lot_id.data,
            prime_location_name=form.prime_location_name.data,
            address=form.address.data,
            pin_code=form.pin_code.data,
            price_per_hour=form.price_per_hour.data,
            maximum_number_of_spots=form.maximum_number_of_spots.data,
            latitude=form.latitude.data,
            longitude=form.longitude.data,
            floors=form.floors.data
        )

        db.session.add(lot)
        db.session.commit()

        # Create parking spots for the new lot
        create_parking_spots_for_lot(lot.id, lot.maximum_number_of_spots)
        flash('New parking lot created successfully!', 'success')
        return redirect(url_for('main.manage_lots'))
    return render_template('new_lot.html', form=form, lots=ParkingLot.query.all())

@main.route('/admin/lots/<int:lot_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_lot(lot_id):
    """Edit an existing parking lot"""
    lot = ParkingLot.query.get_or_404(lot_id)
    form = ParkingLotForm(obj=lot)
    
    if form.validate_on_submit():
        orginal_spots = lot.maximum_number_of_spots

        lot.parking_lot_id = form.parking_lot_id.data
        lot.prime_location_name = form.prime_location_name.data
        lot.address = form.address.data
        lot.pin_code = form.pin_code.data
        lot.price_per_hour = form.price_per_hour.data
        lot.maximum_number_of_spots = form.maximum_number_of_spots.data
        lot.latitude = form.latitude.data
        lot.longitude = form.longitude.data
        lot.floors = form.floors.data

        # Handle changes in number of spots
        if lot.maximum_number_of_spots > orginal_spots:
            # Add new spots
            for i in range(orginal_spots + 1, form.maximum_number_of_spots.data + 1):
                spot = ParkingSpot(
                    lot_id=lot.id,
                    spot_number=f"{lot.prime_location_name[:3].upper()}-{i:03d}",
                    status='A',  # Set status to available
                )
                db.session.add(spot)
        elif lot.maximum_number_of_spots < orginal_spots:
            # Remove excess spots (only if they're available)
            spots_to_remove = ParkingSpot.query.filter(
                ParkingSpot.lot_id == lot.id,
                ParkingSpot.status == 'A'
            ).order_by(ParkingSpot.id.desc()).limit(orginal_spots - form.maximum_number_of_spots.data).all()

            for spot in spots_to_remove:
                db.session.delete(spot)
        db.session.commit()
        flash('Parking lot updated successfully!', 'success')
        return redirect(url_for('main.manage_lots'))
    else:
        # for debugging form validation errors
        if form.errors:
            for field, errors in form.errors.items():
                for error in errors:
                    flash(f'{field}: {error}', 'danger')
                    
        # Add count calculations before rendering template
    lots = ParkingLot.query.all()
    for lot_obj in lots:
        # Calculate available spots
        lot_obj.available_spots_count = ParkingSpot.query.filter_by(
            lot_id=lot_obj.id, 
            status='A'
        ).count()
        
        # Calculate occupied spots
        lot_obj.occupied_spots_count = ParkingSpot.query.filter_by(
            lot_id=lot_obj.id, 
            status='O'
        ).count()
        
        # Calculate total spots
        lot_obj.total_spots_count = ParkingSpot.query.filter_by(
            lot_id=lot_obj.id
        ).count()

    return render_template('manage_lots.html', form=form, lots=lots, editing=lot)


   #return render_template('manage_lots.html', form=form, lots=ParkingLot.query.all(), editing=lot)

@main.route('/admin/lots/<int:lot_id>/delete', methods=['POST'])
@admin_required
def delete_lot(lot_id):
    """Delete a parking lot"""
    lot = ParkingLot.query.get_or_404(lot_id)
    
    # Check if all spots are available before deleting
    occupied_spots = ParkingSpot.query.filter_by(lot_id=lot.id, status='O').count()
    if occupied_spots > 0:
        flash('Cannot delete lot with occupied spots.', 'danger')
        return redirect(url_for('main.manage_lots'))
    
    db.session.delete(lot)
    db.session.commit()
    flash('Parking lot deleted successfully!', 'success')
    return redirect(url_for('main.manage_lots'))

@main.route('/parking-spots')
@login_required
def parking_spots():
    lots = ParkingLot.query.options(db.joinedload(ParkingLot.parking_spots)).all()
    spots = ParkingSpot.query.all()
    
    return render_template('parking_spots.html', 
                         lots=lots, 
                         spots=spots, 
                         format_duration=format_duration)

@main.route('/admin/users')
@admin_required
def admin_users():
    """Render user management page"""
    users = User.query.filter_by(role='user').all()
    return render_template('admin_dashboard.html', users=users, view='users')

# User Dashboard
@main.route('/user/dashboard')
@login_required
def user_dashboard():
    """Render user dashboard"""
    user = User.query.get(session['user_id'])

    if not user:
        flash('User not found. Please log in again.', 'danger')
        session.clear()
        return redirect(url_for('main.login'))
    if user.is_admin():
        return redirect(url_for('main.admin_dashboard'))

    stats = get_user_dashboard_stats(user.id)
    recent_reservations = Reservation.query.filter_by(user_id=user.id).order_by(Reservation.parking_timestamp.desc()).limit(5).all()
    active_reservations = Reservation.query.filter_by(user_id=user.id, leaving_timestamp=None).all()

    return render_template('user_dashboard.html', user=user, stats=stats, recent_reservations=recent_reservations, active_reservations=active_reservations, format_duration=format_duration)

ist = timezone(timedelta(hours=5, minutes=29))
@main.route('/user/booking', methods=['GET', 'POST'])
@login_required
def book_parking():
    """Book a parking spot"""
    user = User.query.get(session['user_id'])
    
    if not user:
        flash('User not found. Please log in again.', 'danger')
        session.clear()
        return redirect(url_for('main.login'))
    
    if user.is_admin():
        return redirect(url_for('main.admin_dashboard'))
    
    active_reservations = Reservation.query.filter_by(user_id=user.id, leaving_timestamp=None).all()
    
    # Form Creation
    form = BookParkingForm()
    
    # Get available lots and set up form choices
    available_lots = []
    lot_choices = []
    
    lots = ParkingLot.query.all()
    for lot in lots:
        available_count = ParkingSpot.query.filter_by(lot_id=lot.id, status='A').count()
        if available_count > 0:
            lot.available_spots_count = available_count
            available_lots.append(lot)
            choice_label = f"{lot.prime_location_name} - {available_count} spots (₹{lot.price_per_hour}/hr)"
            lot_choices.append((lot.id, choice_label))
    
    # Set form choices
    form.lot_id.choices = lot_choices
    
    # ADD DEBUG CODE
    if request.method == 'POST':
        print(f"Form data: {request.form}")
        print(f"Form validation: {form.validate_on_submit()}")
        print(f"Form errors: {form.errors}")
    
    if form.validate_on_submit():
        # Rest of your booking logic remains the same...
        spot = allocate_parking_spot(form.lot_id.data)
        if not spot:
            flash('No available parking spots in the selected lot.', 'danger')
            return redirect(url_for('main.book_parking'))
        
        booking_id = f"BK{datetime.now().strftime('%Y%m%d')}{uuid.uuid4().hex[:8].upper()}"
        vehicle_type_default = form.vehicle_type.data if hasattr(form, 'vehicle_type') else 'car'
        
        reservation = Reservation(
            booking_id=booking_id,
            user_id=user.id,
            spot_id=spot.id,
            vehicle_number=form.vehicle_number.data.upper(),
            vehicle_type=vehicle_type_default,
            booking_date=form.booking_date.data if hasattr(form, 'booking_date') else None,
            booking_time=form.booking_time.data if hasattr(form, 'booking_time') else None,
            parking_timestamp=datetime.now(ist),
            parking_cost=None,
            leaving_timestamp=None,
            payment_status='pending',
            payment_method=None
        )

        db.session.add(reservation)
        db.session.commit()

        flash(f'Parking spot {spot.spot_number} booked successfully for {vehicle_type_default}!', 'success')
        return redirect(url_for('main.user_dashboard'))
    else:
        # Show form errors as flash messages
        if request.method == 'POST':
            for field, errors in form.errors.items():
                for error in errors:
                    flash(f'{field}: {error}', 'danger')

    return render_template('book_parking.html', user=user, form=form, active_reservations=active_reservations, lots=available_lots)

@main.route('/user/release/<int:reservation_id>')
@login_required
def release_parking(reservation_id):
    """Release a booked parking spot"""
    user = User.query.get(session['user_id'])
    reservation = Reservation.query.get_or_404(reservation_id)

    # Check if the reservation belongs to the user
    if reservation.user_id != user.id:
        flash('You can only release your own reservations.', 'danger')
        return redirect(url_for('main.user_dashboard'))
    
    # Release the parking spot
    if reservation.leaving_timestamp:
        flash('This reservation has already been released.', 'info')
        return redirect(url_for('main.user_dashboard'))
    
    updated_reservation, error = release_parking_spot(reservation.spot_id)

    if error:
        flash(error, 'danger')
    else:
        flash(f'Parking released successfully! Total cost: ₹{updated_reservation.parking_cost:.2f}', 'success')
    
    return redirect(url_for('main.user_dashboard'))

# User Profile
@main.route('/user/profile')
@login_required
def user_profile():
    """Render user profile page"""
    user = User.query.get(session['user_id'])
    if not user:
        flash('User not found. Please log in again.', 'danger')
        session.clear()
        return redirect(url_for('main.login'))
    
    all_reservations = Reservation.query.filter_by(user_id=user.id).order_by(Reservation.parking_timestamp.desc()).all()
    
    # Calculate statistics in Python (much cleaner)
    completed_reservations = [r for r in all_reservations if r.leaving_timestamp]
    total_spent = sum(r.parking_cost or 0 for r in completed_reservations)
    
    # Calculate average session duration
    if completed_reservations:
        total_duration_seconds = sum(r.get_duration().total_seconds() for r in completed_reservations)
        avg_duration_hours = round(total_duration_seconds / len(completed_reservations) / 3600, 1)
    else:
        avg_duration_hours = 0
    
    profile_stats = {
        'total_spent': total_spent,
        'avg_duration_hours': avg_duration_hours,
        'completed_count': len(completed_reservations)
    }
    
    return render_template('user_profile.html', 
                         user=user, 
                         reservations=all_reservations, 
                         format_duration=format_duration,
                         profile_stats=profile_stats)


@main.route('/user/profile/edit', methods=['GET', 'POST'])
@login_required
def edit_profile():
    """Edit user profile"""
    user = User.query.get(session['user_id'])
    
    if not user:
        flash('User not found. Please log in again.', 'danger')
        session.clear()
        return redirect(url_for('main.login'))
    
    """if user.is_admin():
        return redirect(url_for('main.admin_dashboard'))"""
    
    form = EditProfileForm(original_email=user.email, original_mobile=user.mobile, obj=user)
    
    if form.validate_on_submit():
        # Check current password if user wants to change password
        if form.current_password.data:
            if not check_password_hash(user.password_hash, form.current_password.data):
                flash('Current password is incorrect.', 'danger')
                return render_template('edit_profile.html', form=form, user=user)
            
            # Update password if new password provided
            if form.new_password.data:
                user.password_hash = generate_password_hash(form.new_password.data)
                flash('Password updated successfully!', 'success')
        
        # Update other profile fields
        user.name = form.name.data
        user.email = form.email.data
        user.mobile = form.mobile.data
        user.address = form.address.data
        user.pin_code = form.pin_code.data
        
        try:
            db.session.commit()
            flash('Profile updated successfully!', 'success')
            return redirect(url_for('main.user_profile'))
        except Exception as e:
            db.session.rollback()
            flash('Error updating profile. Please try again.', 'danger')
    
    # Clear password fields for security
    form.current_password.data = ''
    form.new_password.data = ''
    form.confirm_password.data = ''
    
    return render_template('edit_profile.html', form=form, user=user)


@main.route('/user/profile/delete', methods=['POST'])
@login_required
def delete_profile():
    """Delete user profile"""
    user = User.query.get(session['user_id'])
    
    if not user:
        flash('User not found. Please log in again.', 'danger')
        session.clear()
        return redirect(url_for('main.login'))
    
    if user.is_admin():
        flash('Admin accounts cannot be deleted.', 'danger')
        return redirect(url_for('main.user_profile'))
    
    # Check for active reservations
    active_reservations = Reservation.query.filter_by(
        user_id=user.id, 
        leaving_timestamp=None
    ).count()
    
    if active_reservations > 0:
        flash('Cannot delete profile with active parking reservations. Please release all parking spots first.', 'danger')
        return redirect(url_for('main.user_profile'))
    
    try:
        # Delete user's reservations first (due to foreign key constraints)
        Reservation.query.filter_by(user_id=user.id).delete()
        
        # Delete the user
        db.session.delete(user)
        db.session.commit()
        
        # Clear session
        session.clear()
        
        flash('Your profile has been permanently deleted.', 'info')
        return redirect(url_for('main.index'))
        
    except Exception as e:
        db.session.rollback()
        flash('Error deleting profile. Please try again or contact support.', 'danger')
        return redirect(url_for('main.user_profile'))
    
@main.route('/admin/summary')
@login_required
def summary():
    user = User.query.get(session['user_id'])
    if not user.role == "admin": 
        return render_template("user_dashboard.html", user=user, error="You do not have permission to view this page.")

    # Build per_lot_stats as previously discussed, INCLUDING REVENUE
    per_lot_stats = []
    available_per_lot = []
    occupied_per_lot = [] 
    
    for lot in ParkingLot.query.all():
        # Revenue calculation
        total_revenue = db.session.query(db.func.sum(Reservation.parking_cost)) \
            .join(ParkingSpot, Reservation.spot_id == ParkingSpot.id) \
            .filter(ParkingSpot.lot_id == lot.id).scalar() or 0

        per_lot_stats.append({
            'name': lot.prime_location_name,
            'revenue': total_revenue
        })
        
        # Available spots calculation
        available_spots = ParkingSpot.query.filter_by(lot_id=lot.id, status='A').count()
        available_per_lot.append({
            'name': lot.prime_location_name,
            'available': available_spots
        })

        occupied_spots = ParkingSpot.query.filter_by(lot_id=lot.id, status='O').count()
        occupied_per_lot.append({
            'name': lot.prime_location_name,
            'occupied': occupied_spots
        })

    return render_template("summary.html", 
                         per_lot_stats=per_lot_stats,
                         available_per_lot=available_per_lot,
                         occupied_per_lot=occupied_per_lot)

from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from flask_login import login_required, current_user
from models.models import User, ParkingLot, ParkingSpot, Reservation
from controllers.extensions import db

@main.route('/api/parking-spot/<int:spot_id>', methods=['GET'])
@login_required
def get_parking_spot(spot_id):
    """Get parking spot details"""
    if not current_user.is_admin():
        return jsonify({'error': 'Admin access required'}), 403
    
    try:
        spot = ParkingSpot.query.get_or_404(spot_id)
        
        return jsonify({
            'id': spot.id,
            'spot_number': spot.spot_number,
            'floor': spot.floor,
            'status': spot.status,
            'vehicle_type': spot.vehicle_type,
            'lot_id': spot.lot_id,
            'lot_name': spot.parking_lot.prime_location_name
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@main.route('/api/parking-spot/<int:spot_id>', methods=['PUT'])
@login_required
def update_parking_spot(spot_id):
    """Update parking spot"""
    if not current_user.is_admin():
        return jsonify({'error': 'Admin access required'}), 403
    
    try:
        spot = ParkingSpot.query.get_or_404(spot_id)
        data = request.get_json()
        
        # Validate spot number uniqueness within the lot
        if data.get('spot_number') != spot.spot_number:
            existing_spot = ParkingSpot.query.filter_by(
                lot_id=spot.lot_id,
                spot_number=data.get('spot_number')
            ).first()
            
            if existing_spot:
                return jsonify({'error': 'Spot number already exists in this lot'}), 400
        
        # Update spot details
        spot.spot_number = data.get('spot_number', spot.spot_number)
        spot.floor = data.get('floor', spot.floor)
        spot.vehicle_type = data.get('vehicle_type', spot.vehicle_type)
        spot.status = data.get('status', spot.status)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Parking spot updated successfully',
            'spot': {
                'id': spot.id,
                'spot_number': spot.spot_number,
                'floor': spot.floor,
                'status': spot.status,
                'vehicle_type': spot.vehicle_type
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@main.route('/api/parking-spot/<int:spot_id>', methods=['DELETE'])
@login_required
def delete_parking_spot(spot_id):
    """Delete parking spot (only if available)"""
    if not current_user.is_admin():
        return jsonify({'error': 'Admin access required'}), 403
    
    try:
        spot = ParkingSpot.query.get_or_404(spot_id)
        
        # Check if spot is available
        if spot.status != 'A':
            return jsonify({'error': 'Cannot delete occupied parking spot'}), 400
        
        # Check if there are any active reservations
        active_reservations = Reservation.query.filter_by(
            spot_id=spot.id, 
            leaving_timestamp=None
        ).count()
        
        if active_reservations > 0:
            return jsonify({'error': 'Cannot delete spot with active reservations'}), 400
        
        # Delete the spot
        db.session.delete(spot)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Parking spot deleted successfully'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@main.route('/api/end-parking/<int:spot_id>', methods=['POST'])
@login_required
def end_parking_session(spot_id):
    """End parking session for a spot"""
    try:
        spot = ParkingSpot.query.get_or_404(spot_id)
        
        # Find active reservation
        reservation = Reservation.query.filter_by(
            spot_id=spot.id,
            leaving_timestamp=None
        ).first()
        
        if not reservation:
            return jsonify({'error': 'No active reservation found'}), 400
        
        # End the reservation
        from datetime import datetime, timezone
        reservation.leaving_timestamp = datetime.now(timezone.utc)
        reservation.parking_cost = reservation.calculate_cost()
        
        # Update spot status
        spot.status = 'A'
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Parking session ended successfully'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
    
@main.route('/admin/delete-spot/<int:spot_id>', methods=['DELETE'])
@login_required
@admin_required  # Your admin decorator
def delete_spot(spot_id):
    try:
        spot = ParkingSpot.query.get_or_404(spot_id)
        
        # Check if spot is currently occupied
        if spot.status == 'O':
            # End any active reservations first
            active_reservation = spot.get_current_reservation()
            if active_reservation:
                active_reservation.end_time = datetime.utcnow()
                active_reservation.status = 'completed'
        
        # Delete the spot
        db.session.delete(spot)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Parking spot deleted successfully'})
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@main.route('/admin/end-parking/<int:spot_id>', methods=['POST'])
@login_required
@admin_required
def admin_end_parking(spot_id):
    try:
        spot = ParkingSpot.query.get_or_404(spot_id)
        
        if spot.status != 'O':
            return jsonify({'success': False, 'message': 'Spot is not currently occupied'}), 400
        
        # End the current reservation
        active_reservation = spot.get_current_reservation()
        if active_reservation:
            active_reservation.end_time = datetime.utcnow()
            active_reservation.status = 'completed'
            spot.status = 'A'  # Set to available
            
            db.session.commit()
            return jsonify({'success': True, 'message': 'Parking session ended successfully'})
        else:
            return jsonify({'success': False, 'message': 'No active reservation found'}), 400
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500



# Error handling
@main.errorhandler(404)
def page_not_found(error):
    """Handle 404 errors"""
    return render_template('base.html', error='Page not found'), 404

@main.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    db.session.rollback()
    return render_template('base.html', error_message='Internal server error'), 500