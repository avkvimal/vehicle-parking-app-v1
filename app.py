#libraries
import os
import logging

from datetime import datetime, timedelta, timezone
from flask import Flask, session
from controllers.extensions import db

from werkzeug.middleware.proxy_fix import ProxyFix
from werkzeug.security import generate_password_hash

# Configure Logging Setup
logging.basicConfig(level=logging.DEBUG)


# Flask app Creation
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "dev-secret-key")
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

# Database Configuration
database_url = os.environ.get("DATABASE_URL")
if database_url and "neon.tech" in database_url:
    logging.warning("Neon database detected but may be disabled, falling back to SQLite")
    database_url = "sqlite:///parking_app.db"
elif not database_url:
    database_url = "sqlite:///parking_app.db"

# SQLAlchemy to choose db
app.config["SQLALCHEMY_DATABASE_URI"] = database_url

# Connection String for SQLAlchemy to the chosen db
if database_url.startswith("sqlite"):
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
        "pool_timeout": 20,
        "pool_recycle": -1,
        "pool_pre_ping": True,
    }
else:
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
        "pool_recycle": 300,
        "pool_pre_ping": True,
        "pool_timeout": 20,
    }

# Flask estensions initilization with app configuration
db.init_app(app)

# Admin User Creation Helper
def create_admin_user():
    "Create default admin user if it doesn't exist"
    from models.models import User
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            username='admin',
            name='Administrator',
            mobile='9876543210',
            email='admin@thanundi.com',
            password_hash=generate_password_hash('admin123'),
            address='Administrator, Thānundi, Chennai-01',
            pin_code='600001',  
            role='admin',
            created_at=datetime.now(timezone.utc)
        )
    demo = User.query.filter_by(username='demo').first()
    if not demo:
        demo = User(
            username='demo',
            name='Demo User',
            mobile='0123456789',
            email='demo@thanundi.com',
            password_hash=generate_password_hash('demo123'),
            address='Demo User, Thānundi, Chennai-01',
            pin_code='600001',  
            role='user',
            created_at=datetime.now(timezone.utc)
        )

        db.session.add(admin)
        db.session.add(demo)
        db.session.commit()
        logging.info("Default adminuser created: username=admin, password=admin123 \n Default demouser created: username=demo, password=demo123")
        
# Sample Parking Lot Creation Helper
def create_sample_parking_lots():
    "Create  sample parking lots if none exist"
    from models.models import ParkingLot
    from controllers.utils import create_parking_spots_for_lot
    if ParkingLot.query.count() == 0:
        sample_lots = [
            {
                'parking_lot_id': 'PL001',
                'prime_location_name': 'Chennai International Airport',
                'address': 'GST Road, Meenambakkam, Chennai',
                'pin_code': '600027',
                'price_per_hour': 120.0,
                'maximum_number_of_spots': 600,
                'floors': 4,
                'latitude': 12.9941,
                'longitude': 80.1709
            },
            {
                'parking_lot_id': 'PL002',
                'prime_location_name': 'Central Railway Station',
                'address': 'Kannappar Thidal, Park Town, Chennai',
                'pin_code': '600003',
                'price_per_hour': 60.0,
                'maximum_number_of_spots': 350,
                'floors': 2,
                'latitude': 13.0827,
                'longitude': 80.2757
            },
            {
                'parking_lot_id': 'PL003',
                'prime_location_name': 'CMBT Metro Station',
                'address': 'Koyambedu, Chennai',
                'pin_code': '600107',
                'price_per_hour': 40.0,
                'maximum_number_of_spots': 200,
                'floors': 3,
                'latitude': 13.0701,
                'longitude': 80.2105
            },
            {
                'parking_lot_id': 'PL004',
                'prime_location_name': 'Express Avenue Mall',
                'address': 'No. 2, Club House Road, Royapettah, Chennai',
                'pin_code': '600014',
                'price_per_hour': 70.0,
                'maximum_number_of_spots': 500,
                'floors': 5,
                'latitude': 13.0602,
                'longitude': 80.2648
            },
            {
                'parking_lot_id': 'PL005',
                'prime_location_name': 'Tidel Park',
                'address': '4, Rajiv Gandhi Salai, Taramani, Chennai',
                'pin_code': '600113',
                'price_per_hour': 80.0,
                'maximum_number_of_spots': 420,
                'floors': 4,
                'latitude': 12.9846,
                'longitude': 80.2486
            },
            {
                'parking_lot_id': 'PL006',
                'prime_location_name': 'Phoenix MarketCity',
                'address': '142, Velachery Main Road, Velachery, Chennai',
                'pin_code': '600042',
                'price_per_hour': 70.0,
                'maximum_number_of_spots': 600,
                'floors': 6,
                'latitude': 12.9890,
                'longitude': 80.2189
            }
        ]
        for lot_data in sample_lots:
            lot = ParkingLot(**lot_data)
            db.session.add(lot)
            db.session.flush() # Get the lot ID

            # Create parking spots for ths lot
            create_parking_spots_for_lot(lot.id, lot.maximum_number_of_spots)
        db.session.commit()
        logging.info("Sample parking lots created successfully")

# App 
with app.app_context():
    # Import models to ensure tables are created
    from models.models import User

    # Drop all tabls and receate them (for development)
    db.drop_all()
    db.create_all()

    # Create default admin user
    create_admin_user()

    # Create sample parking lots
    create_sample_parking_lots()

# Make session available in all templates
@app.context_processor
def inject_session():
    return dict(session=session)


# Import routes after app initilization
#import controllers.routes as routes

from controllers.routes import main
app.register_blueprint(main)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
    # Importing routes for debugging
    with app.app_context():
        print("Registered routes:")
        for rule in app.url_map.iter_rules():
            print(f"  {rule.endpoint}: {rule.rule}")
