from fastapi import FastAPI, Depends, Request, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import os
from typing import List

from . import models, schemas, crud
from .database import engine, SessionLocal
from .booking_agent import create_booking_agent, BookingAgentConfig

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# Setup templates with absolute path
template_dir = os.path.join(os.path.dirname(os.path.realpath(__file__)), "templates")
print(f"Template directory: {template_dir}")
templates = Jinja2Templates(directory=template_dir)

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Admin routes
@app.get("/")
def admin_control(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse("admin.html", {"request": request})

@app.get("/user/{user_id}")
def user_dashboard(request: Request, user_id: int, db: Session = Depends(get_db)):
    try:
        user = crud.get_user(db, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        user_rides = crud.get_user_rides(db, user_id)
        
        # Check if user has an active ride (pending or accepted)
        active_ride = next((ride for ride in user_rides if ride.status in ["pending", "accepted"]), None)
        
        return templates.TemplateResponse(
            "user_dashboard.html",
            {
                "request": request,
                "user": user,
                "rides": user_rides,
                "active_ride": active_ride,
                "success_message": request.query_params.get("success_message"),
                "error_message": request.query_params.get("error_message")
            }
        )
    except Exception as e:
        return templates.TemplateResponse(
            "user_dashboard.html",
            {
                "request": request,
                "user": None,
                "rides": [],
                "active_ride": None,
                "success_message": None,
                "error_message": str(e)
            }
        )

@app.post("/ride_request/", response_model=schemas.RideRequest)
def create_ride_request(ride_request: schemas.RideRequestCreate, db: Session = Depends(get_db)):
    # Check if user already has an active ride
    existing_active_ride = db.query(models.RideRequest).filter(
        models.RideRequest.user_id == ride_request.user_id,
        models.RideRequest.status.in_(["pending", "accepted"])
    ).first()
    
    if existing_active_ride:
        raise HTTPException(
            status_code=400, 
            detail="You already have an active ride. Please wait for it to complete before booking another."
        )
    
    return crud.create_ride_request(db=db, ride=ride_request)

# Driver routes
@app.get("/driver/{driver_id}")
def driver_page(request: Request, driver_id: int, db: Session = Depends(get_db)):
    try:
        driver = crud.get_driver(db, driver_id)
        if not driver:
            raise HTTPException(status_code=404, detail="Driver not found")
        
        return templates.TemplateResponse(
            "driver.html",
            {
                "request": request,
                "driver_id": driver_id,
                "driver": driver
            }
        )
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Driver not found: {str(e)}")

@app.get("/rides/", response_model=List[schemas.RideRequest])
def get_rides(status: str = "pending", driver_id: int = None, db: Session = Depends(get_db)):
    if driver_id:
        # Get driver's current status
        driver = crud.get_driver(db, driver_id)
        if not driver:
            raise HTTPException(status_code=404, detail="Driver not found")
        
        # Check if driver has active ride
        active_ride = db.query(models.RideRequest).filter(
            models.RideRequest.driver_id == driver_id, 
            models.RideRequest.status == "accepted"
        ).first()
        
        if active_ride:
            # Driver is busy - show only one next ride (queue)
            pending_rides = crud.get_rides_by_status(db, "pending")
            return pending_rides[:1] if pending_rides else []
        else:
            # Driver is available - show all pending rides
            return crud.get_rides_by_status(db, status)
    else:
        # Default behavior for admin/general use
        return crud.get_rides_by_status(db, status)

@app.get("/get_driver/{driver_id}", response_model=schemas.Driver)
def get_driver_details(driver_id: int, db: Session = Depends(get_db)):
    driver = crud.get_driver(db, driver_id)
    if not driver:
        raise HTTPException(status_code=404, detail="Driver not found")
    return driver

@app.get("/my_rides/{driver_id}", response_model=List[schemas.RideRequest])
def get_driver_rides(driver_id: int, db: Session = Depends(get_db)):
    driver = crud.get_driver(db, driver_id)
    if not driver:
        raise HTTPException(status_code=404, detail="Driver not found")
    return crud.get_driver_rides(db, driver_id)

@app.post("/accept_ride/{ride_id}")
def accept_ride(ride_id: int, accept_data: schemas.AcceptRide, db: Session = Depends(get_db)):
    # Check if driver already has an active ride
    existing_active_ride = db.query(models.RideRequest).filter(
        models.RideRequest.driver_id == accept_data.driver_id,
        models.RideRequest.status == "accepted"
    ).first()
    
    if existing_active_ride:
        raise HTTPException(
            status_code=400, 
            detail="Driver already has an active ride. Complete current ride first."
        )
    
    ride = crud.accept_ride(db, ride_id, accept_data.driver_id)
    if not ride:
        raise HTTPException(status_code=404, detail="Ride not found or already accepted by another driver")
    return ride

@app.post("/complete_ride/{ride_id}", response_model=schemas.RideRequest)
def complete_ride(ride_id: int, db: Session = Depends(get_db)):
    ride = crud.complete_ride(db, ride_id)
    if not ride:
        raise HTTPException(status_code=404, detail="Ride not found or not in accepted state")
    return ride

# API endpoint for user rides (for auto-refresh)
@app.get("/api/user_rides/{user_id}", response_model=List[schemas.RideRequest])
def get_user_rides_api(user_id: int, db: Session = Depends(get_db)):
    return crud.get_user_rides(db, user_id)

# Admin API endpoints
@app.get("/api/admin/dashboard")
def get_admin_dashboard_data(db: Session = Depends(get_db)):
    try:
        users = crud.get_all_users(db)
        drivers = crud.get_all_drivers(db)
        all_rides = crud.get_all_rides(db)
        
        # Convert users to dict
        users_data = []
        for user in users:
            users_data.append({
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "phone": f"User {user.id} Contact"  # Placeholder since no phone in model
            })
        
        # Convert drivers to dict with status
        drivers_data = []
        for driver in drivers:
            active_rides = [ride for ride in all_rides if ride.driver_id == driver.id and ride.status == "accepted"]
            is_busy = len(active_rides) > 0
            drivers_data.append({
                "id": driver.id,
                "name": driver.name,
                "phone": f"Driver {driver.id} Contact",  # Placeholder since no phone in model
                "vehicle_number": f"VEH-{driver.id:03d}",  # Generated vehicle number
                "status": driver.status if hasattr(driver, 'status') else ("busy" if is_busy else "available"),
                "current_rides": len(active_rides)
            })
        
        # Convert rides to dict
        rides_data = []
        for ride in all_rides:
            # Get user and driver names for display
            user_name = next((u.name for u in users if u.id == ride.user_id), f"User {ride.user_id}")
            driver_name = next((d.name for d in drivers if d.id == ride.driver_id), None) if ride.driver_id else None
            
            rides_data.append({
                "id": ride.id,
                "user_id": ride.user_id,
                "user_name": user_name,
                "driver_id": ride.driver_id,
                "driver_name": driver_name,
                "source": ride.source,
                "destination": ride.destination,
                "status": ride.status,
                "created_at": ride.created_at.isoformat() if hasattr(ride, 'created_at') and ride.created_at else None
            })
        
        return {
            "users": users_data,
            "drivers": drivers_data,
            "rides": rides_data,
            "stats": {
                "total_users": len(users_data),
                "total_drivers": len(drivers_data),
                "available_drivers": len([d for d in drivers_data if d["status"] == "available"]),
                "pending_rides": len([r for r in rides_data if r["status"] == "pending"]),
                "active_rides": len([r for r in rides_data if r["status"] == "accepted"]),
                "completed_rides": len([r for r in rides_data if r["status"] == "completed"])
            }
        }
    except Exception as e:
        print(f"Admin API Error: {str(e)}")  # Add logging
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")

@app.get("/api/admin/user/{user_id}")
def get_user_details_for_admin(user_id: int, db: Session = Depends(get_db)):
    try:
        user = crud.get_user(db, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        user_rides = crud.get_user_rides(db, user_id)
        
        # Get last ride info
        last_ride = None
        if user_rides:
            last_ride_obj = max(user_rides, key=lambda x: x.id)  # Get most recent ride by ID
            last_ride = {
                "id": last_ride_obj.id,
                "source": last_ride_obj.source,
                "destination": last_ride_obj.destination,
                "status": last_ride_obj.status,
                "driver_id": last_ride_obj.driver_id
            }
        
        # Check if user is currently active (has pending or accepted rides)
        active_rides = [ride for ride in user_rides if ride.status in ["pending", "accepted"]]
        is_active = len(active_rides) > 0
        
        return {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "total_rides": len(user_rides),
            "completed_rides": len([r for r in user_rides if r.status == "completed"]),
            "pending_rides": len([r for r in user_rides if r.status == "pending"]),
            "active_rides": len([r for r in user_rides if r.status == "accepted"]),
            "is_currently_active": is_active,
            "last_ride": last_ride,
            "recent_rides": [
                {
                    "id": ride.id,
                    "source": ride.source,
                    "destination": ride.destination,
                    "status": ride.status,
                    "driver_id": ride.driver_id
                } for ride in sorted(user_rides, key=lambda x: x.id, reverse=True)[:5]
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/admin/driver/{driver_id}")
def get_driver_details_for_admin(driver_id: int, db: Session = Depends(get_db)):
    try:
        driver = crud.get_driver(db, driver_id)
        if not driver:
            raise HTTPException(status_code=404, detail="Driver not found")
        
        driver_rides = crud.get_driver_rides(db, driver_id)
        
        # Get current ride info
        current_ride = None
        current_ride_obj = next((ride for ride in driver_rides if ride.status == "accepted"), None)
        if current_ride_obj:
            user = crud.get_user(db, current_ride_obj.user_id)
            current_ride = {
                "id": current_ride_obj.id,
                "user_name": user.name if user else f"User {current_ride_obj.user_id}",
                "source": current_ride_obj.source,
                "destination": current_ride_obj.destination,
                "status": current_ride_obj.status
            }
        
        # Check driver status
        is_busy = current_ride is not None
        
        return {
            "id": driver.id,
            "name": driver.name,
            "status": "busy" if is_busy else "available",
            "total_rides": len(driver_rides),
            "completed_rides": len([r for r in driver_rides if r.status == "completed"]),
            "current_ride": current_ride,
            "is_currently_busy": is_busy,
            "recent_rides": [
                {
                    "id": ride.id,
                    "user_id": ride.user_id,
                    "source": ride.source,
                    "destination": ride.destination,
                    "status": ride.status
                } for ride in sorted(driver_rides, key=lambda x: x.id, reverse=True)[:5]
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Booking Agent API endpoints
@app.post("/api/agent/book_ride")
def agent_book_ride(
    user_id: int,
    source: str,
    destination: str,
    auto_retry: bool = False,
    db: Session = Depends(get_db)
):
    """
    Book a ride using the booking agent
    
    Args:
        user_id: User ID for booking
        source: Pickup location
        destination: Drop-off location
        auto_retry: Whether to retry on failure
        db: Database session
    
    Returns:
        Booking result with ride details
    """
    try:
        # Create booking agent
        agent = create_booking_agent(user_id=user_id, db=db)
        
        # Book ride with or without retry
        if auto_retry:
            success, ride, error = agent.book_ride_with_retry(source, destination)
        else:
            success, ride, error = agent.book_ride(source, destination)
        
        if success:
            return {
                "success": True,
                "message": "Ride booked successfully",
                "ride": {
                    "id": ride.id,
                    "user_id": ride.user_id,
                    "source": ride.source,
                    "destination": ride.destination,
                    "status": ride.status,
                    "driver_id": ride.driver_id
                },
                "agent_history": agent.get_booking_history()
            }
        else:
            return {
                "success": False,
                "message": error,
                "ride": None,
                "agent_history": agent.get_booking_history()
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Agent booking error: {str(e)}")

@app.get("/api/agent/status/{user_id}")
def get_agent_status(user_id: int, db: Session = Depends(get_db)):
    """
    Get the status of booking agent for a user
    
    Args:
        user_id: User ID
        db: Database session
    
    Returns:
        Agent status information
    """
    try:
        agent = create_booking_agent(user_id=user_id, db=db)
        status = agent.get_agent_status()
        return status
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting agent status: {str(e)}")

@app.post("/api/agent/cancel_ride")
def agent_cancel_ride(
    user_id: int,
    ride_id: int,
    db: Session = Depends(get_db)
):
    """
    Cancel a pending ride using the booking agent
    
    Args:
        user_id: User ID
        ride_id: Ride ID to cancel
        db: Database session
    
    Returns:
        Cancellation result
    """
    try:
        agent = create_booking_agent(user_id=user_id, db=db)
        success, error = agent.cancel_pending_ride(ride_id)
        
        if success:
            return {
                "success": True,
                "message": "Ride cancelled successfully",
                "ride_id": ride_id
            }
        else:
            return {
                "success": False,
                "message": error,
                "ride_id": ride_id
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error cancelling ride: {str(e)}")

@app.get("/api/agent/available_drivers")
def get_available_drivers_for_agent(user_id: int, db: Session = Depends(get_db)):
    """
    Get list of available drivers through the agent
    
    Args:
        user_id: User ID (for agent context)
        db: Database session
    
    Returns:
        List of available drivers
    """
    try:
        agent = create_booking_agent(user_id=user_id, db=db)
        available_drivers = agent.find_available_drivers()
        
        return {
            "count": len(available_drivers),
            "drivers": [
                {
                    "id": driver.id,
                    "name": driver.name,
                    "status": driver.status
                }
                for driver in available_drivers
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting available drivers: {str(e)}")

@app.get("/api/agent/active_ride/{user_id}")
def get_user_active_ride_via_agent(user_id: int, db: Session = Depends(get_db)):
    """
    Get user's active ride using the agent
    
    Args:
        user_id: User ID
        db: Database session
    
    Returns:
        Active ride information or None
    """
    try:
        agent = create_booking_agent(user_id=user_id, db=db)
        active_ride = agent.get_user_active_ride()
        
        if active_ride:
            return {
                "has_active_ride": True,
                "ride": {
                    "id": active_ride.id,
                    "user_id": active_ride.user_id,
                    "source": active_ride.source,
                    "destination": active_ride.destination,
                    "status": active_ride.status,
                    "driver_id": active_ride.driver_id
                }
            }
        else:
            return {
                "has_active_ride": False,
                "ride": None
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting active ride: {str(e)}")
