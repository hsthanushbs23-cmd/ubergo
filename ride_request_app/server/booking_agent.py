"""
Booking Agent Module

This module provides an intelligent agent for automated ride booking.
The agent can book rides on behalf of users with configurable preferences.
"""

from typing import Optional, Dict, List
from datetime import datetime
from sqlalchemy.orm import Session
from . import models, schemas, crud


class BookingAgentConfig:
    """Configuration for the booking agent"""
    
    def __init__(
        self,
        user_id: int,
        preferred_pickup_locations: Optional[List[str]] = None,
        preferred_destinations: Optional[List[str]] = None,
        auto_accept_available_driver: bool = True,
        max_retry_attempts: int = 3
    ):
        self.user_id = user_id
        self.preferred_pickup_locations = preferred_pickup_locations or []
        self.preferred_destinations = preferred_destinations or []
        self.auto_accept_available_driver = auto_accept_available_driver
        self.max_retry_attempts = max_retry_attempts


class BookingAgent:
    """
    Intelligent Booking Agent for automated ride booking
    
    This agent can:
    - Book rides automatically for users
    - Check user's active ride status
    - Find available drivers
    - Validate booking requests
    - Handle booking errors gracefully
    """
    
    def __init__(self, config: BookingAgentConfig, db: Session):
        self.config = config
        self.db = db
        self.booking_history: List[Dict] = []
    
    def check_user_eligibility(self) -> tuple[bool, Optional[str]]:
        """
        Check if user is eligible to book a ride
        
        Returns:
            tuple: (is_eligible, error_message)
        """
        # Check if user exists
        user = crud.get_user(self.db, self.config.user_id)
        if not user:
            return False, f"User with ID {self.config.user_id} not found"
        
        # Check if user has an active ride
        user_rides = crud.get_user_rides(self.db, self.config.user_id)
        active_ride = next(
            (ride for ride in user_rides if ride.status in ["pending", "accepted"]),
            None
        )
        
        if active_ride:
            return False, f"User already has an active ride (ID: {active_ride.id}, Status: {active_ride.status})"
        
        return True, None
    
    def find_available_drivers(self) -> List[models.Driver]:
        """
        Find all available drivers
        
        Returns:
            List of available Driver objects
        """
        all_drivers = crud.get_all_drivers(self.db)
        available_drivers = []
        
        for driver in all_drivers:
            # Check if driver has active rides
            active_ride = self.db.query(models.RideRequest).filter(
                models.RideRequest.driver_id == driver.id,
                models.RideRequest.status == "accepted"
            ).first()
            
            if not active_ride:
                available_drivers.append(driver)
        
        return available_drivers
    
    def book_ride(
        self,
        source: str,
        destination: str,
        request_metadata: Optional[Dict] = None
    ) -> tuple[bool, Optional[models.RideRequest], Optional[str]]:
        """
        Book a ride for the user
        
        Args:
            source: Pickup location
            destination: Drop-off location
            request_metadata: Optional metadata about the booking request
        
        Returns:
            tuple: (success, ride_object, error_message)
        """
        # Check eligibility
        is_eligible, error_msg = self.check_user_eligibility()
        if not is_eligible:
            self._log_booking_attempt(source, destination, False, error_msg)
            return False, None, error_msg
        
        # Validate inputs
        if not source or not source.strip():
            error_msg = "Source location cannot be empty"
            self._log_booking_attempt(source, destination, False, error_msg)
            return False, None, error_msg
        
        if not destination or not destination.strip():
            error_msg = "Destination location cannot be empty"
            self._log_booking_attempt(source, destination, False, error_msg)
            return False, None, error_msg
        
        # Create ride request
        try:
            ride_request = schemas.RideRequestCreate(
                user_id=self.config.user_id,
                source=source.strip(),
                destination=destination.strip()
            )
            
            ride = crud.create_ride_request(self.db, ride_request)
            
            self._log_booking_attempt(source, destination, True, "Ride booked successfully")
            
            return True, ride, None
            
        except Exception as e:
            error_msg = f"Error creating ride request: {str(e)}"
            self._log_booking_attempt(source, destination, False, error_msg)
            return False, None, error_msg
    
    def book_ride_with_retry(
        self,
        source: str,
        destination: str,
        request_metadata: Optional[Dict] = None
    ) -> tuple[bool, Optional[models.RideRequest], Optional[str]]:
        """
        Book a ride with retry logic
        
        Args:
            source: Pickup location
            destination: Drop-off location
            request_metadata: Optional metadata about the booking request
        
        Returns:
            tuple: (success, ride_object, error_message)
        """
        attempts = 0
        last_error = None
        
        while attempts < self.config.max_retry_attempts:
            attempts += 1
            success, ride, error = self.book_ride(source, destination, request_metadata)
            
            if success:
                return True, ride, None
            
            last_error = error
            
            # Don't retry if user has active ride or doesn't exist
            if error and ("already has an active ride" in error or "not found" in error):
                break
        
        return False, None, last_error
    
    def get_user_active_ride(self) -> Optional[models.RideRequest]:
        """
        Get user's current active ride if any
        
        Returns:
            RideRequest object or None
        """
        user_rides = crud.get_user_rides(self.db, self.config.user_id)
        active_ride = next(
            (ride for ride in user_rides if ride.status in ["pending", "accepted"]),
            None
        )
        return active_ride
    
    def cancel_pending_ride(self, ride_id: int) -> tuple[bool, Optional[str]]:
        """
        Cancel a pending ride (not yet accepted by driver)
        
        Args:
            ride_id: ID of the ride to cancel
        
        Returns:
            tuple: (success, error_message)
        """
        ride = crud.get_ride(self.db, ride_id)
        
        if not ride:
            return False, f"Ride with ID {ride_id} not found"
        
        if ride.user_id != self.config.user_id:
            return False, "Cannot cancel ride that doesn't belong to this user"
        
        if ride.status != "pending":
            return False, f"Cannot cancel ride with status: {ride.status}"
        
        try:
            # Delete the pending ride
            self.db.delete(ride)
            self.db.commit()
            return True, None
        except Exception as e:
            self.db.rollback()
            return False, f"Error cancelling ride: {str(e)}"
    
    def get_booking_history(self) -> List[Dict]:
        """
        Get the agent's booking history
        
        Returns:
            List of booking attempt records
        """
        return self.booking_history.copy()
    
    def _log_booking_attempt(
        self,
        source: str,
        destination: str,
        success: bool,
        message: str
    ):
        """Log a booking attempt"""
        self.booking_history.append({
            "timestamp": datetime.now().isoformat(),
            "user_id": self.config.user_id,
            "source": source,
            "destination": destination,
            "success": success,
            "message": message
        })
    
    def get_agent_status(self) -> Dict:
        """
        Get the current status of the agent
        
        Returns:
            Dictionary with agent status information
        """
        is_eligible, error_msg = self.check_user_eligibility()
        active_ride = self.get_user_active_ride()
        available_drivers = self.find_available_drivers()
        
        return {
            "user_id": self.config.user_id,
            "is_eligible_to_book": is_eligible,
            "eligibility_message": error_msg,
            "has_active_ride": active_ride is not None,
            "active_ride_id": active_ride.id if active_ride else None,
            "active_ride_status": active_ride.status if active_ride else None,
            "available_drivers_count": len(available_drivers),
            "total_booking_attempts": len(self.booking_history),
            "successful_bookings": len([b for b in self.booking_history if b["success"]])
        }


def create_booking_agent(user_id: int, db: Session, **config_kwargs) -> BookingAgent:
    """
    Factory function to create a booking agent
    
    Args:
        user_id: User ID for the agent
        db: Database session
        **config_kwargs: Additional configuration parameters
    
    Returns:
        Configured BookingAgent instance
    """
    config = BookingAgentConfig(user_id=user_id, **config_kwargs)
    return BookingAgent(config=config, db=db)
