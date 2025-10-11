#!/usr/bin/env python3

import sys
import os
# Add parent directory to path to access ride_request_app
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ride_request_app.server.database import SessionLocal, engine
from ride_request_app.server import models

def clear_ride_data():
    """Clear all ride request data from the database"""
    db = SessionLocal()
    try:
        # Delete all ride requests
        deleted_count = db.query(models.RideRequest).delete()
        db.commit()
        print(f"🗑️  Deleted {deleted_count} ride requests")
        
        # Reset driver status to available
        drivers = db.query(models.Driver).all()
        for driver in drivers:
            driver.status = "available"
        db.commit()
        print(f"🔄 Reset {len(drivers)} drivers to available status")
        
        print("✅ Database cleaned successfully!")
        print("\n📋 Current state:")
        print(f"   - Users: {db.query(models.User).count()}")
        print(f"   - Drivers: {db.query(models.Driver).count()}")  
        print(f"   - Ride Requests: {db.query(models.RideRequest).count()}")
        
    except Exception as e:
        print(f"❌ Error clearing database: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    print("🧹 Clearing all ride data from database...")
    clear_ride_data()