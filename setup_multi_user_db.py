from ride_request_app.server.database import engine, SessionLocal
from ride_request_app.server.models import Base, User, Driver
from sqlalchemy.orm import Session

def recreate_database():
    print("🗄️ Recreating database tables...")
    
    # Drop all tables
    Base.metadata.drop_all(bind=engine)
    print("✅ Dropped existing tables")
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    print("✅ Created new tables")
    
    # Add users
    db = SessionLocal()
    try:
        users = [
            User(id=1, name="Arjun Kumar", email="arjun.kumar@email.com"),
            User(id=2, name="Priya Sharma", email="priya.sharma@email.com"),
            User(id=3, name="Rahul Verma", email="rahul.verma@email.com"),
            User(id=4, name="Anita Desai", email="anita.desai@email.com"),
            User(id=5, name="Vikram Singh", email="vikram.singh@email.com")
        ]
        
        for user in users:
            db.add(user)
        
        # Add drivers
        drivers = [
            Driver(id=1, name="Driver 1", status="available"),
            Driver(id=2, name="Driver 2", status="available"),
            Driver(id=3, name="Driver 3", status="available")
        ]
        
        for driver in drivers:
            db.add(driver)
        
        db.commit()
        print("✅ Added 5 users and 3 drivers")
        
    except Exception as e:
        print(f"❌ Error adding data: {e}")
        db.rollback()
    finally:
        db.close()
    
    print("🎉 Database setup complete!")

if __name__ == "__main__":
    recreate_database()