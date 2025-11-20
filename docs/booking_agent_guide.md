# 🤖 Booking Agent Documentation

## Overview

The Booking Agent is an intelligent automated system for booking rides on behalf of users. It provides both a Python API and a command-line interface for programmatic and interactive ride booking.

## Features

- **Automated Ride Booking**: Book rides programmatically without manual intervention
- **Eligibility Checking**: Automatically validates if a user can book a ride
- **Driver Availability**: Finds and tracks available drivers
- **Retry Logic**: Configurable retry mechanism for failed bookings
- **Booking History**: Tracks all booking attempts with timestamps
- **Active Ride Management**: Monitors user's current ride status
- **Ride Cancellation**: Cancel pending rides that haven't been accepted

## Components

### 1. BookingAgent Class

The core agent class that handles all booking operations.

```python
from ride_request_app.server.booking_agent import create_booking_agent
from ride_request_app.server.database import SessionLocal

# Create database session
db = SessionLocal()

# Create agent for user 1
agent = create_booking_agent(user_id=1, db=db)

# Book a ride
success, ride, error = agent.book_ride(
    source="Downtown Plaza",
    destination="Airport Terminal"
)

if success:
    print(f"Ride booked! ID: {ride.id}")
else:
    print(f"Booking failed: {error}")
```

### 2. API Endpoints

The agent provides REST API endpoints for integration:

#### Book a Ride
```bash
POST /api/agent/book_ride
{
    "user_id": 1,
    "source": "Downtown Plaza",
    "destination": "Airport Terminal",
    "auto_retry": false
}
```

#### Get Agent Status
```bash
GET /api/agent/status/{user_id}
```

#### Cancel a Ride
```bash
POST /api/agent/cancel_ride
{
    "user_id": 1,
    "ride_id": 5
}
```

#### Get Available Drivers
```bash
GET /api/agent/available_drivers?user_id=1
```

#### Get Active Ride
```bash
GET /api/agent/active_ride/{user_id}
```

### 3. Command-Line Interface

The agent includes a CLI for manual testing and automation:

#### Book a Ride
```bash
python ride_request_app/agent_cli.py book \
    --user-id 1 \
    --source "Downtown Plaza" \
    --destination "Airport Terminal"
```

#### Book with Retry
```bash
python ride_request_app/agent_cli.py book \
    --user-id 1 \
    --source "Downtown Plaza" \
    --destination "Airport Terminal" \
    --retry
```

#### Check Agent Status
```bash
python ride_request_app/agent_cli.py status --user-id 1
```

#### List Available Drivers
```bash
python ride_request_app/agent_cli.py drivers --user-id 1
```

#### Get Active Ride
```bash
python ride_request_app/agent_cli.py active --user-id 1
```

#### Cancel a Ride
```bash
python ride_request_app/agent_cli.py cancel --user-id 1 --ride-id 5
```

## Configuration

The agent can be configured with various options:

```python
from ride_request_app.server.booking_agent import BookingAgentConfig, BookingAgent

config = BookingAgentConfig(
    user_id=1,
    preferred_pickup_locations=["Downtown", "Airport"],
    preferred_destinations=["Mall", "Station"],
    auto_accept_available_driver=True,
    max_retry_attempts=3
)

agent = BookingAgent(config=config, db=db)
```

### Configuration Options

- **user_id**: User ID for the agent
- **preferred_pickup_locations**: List of preferred pickup locations (optional)
- **preferred_destinations**: List of preferred destinations (optional)
- **auto_accept_available_driver**: Automatically accept available drivers
- **max_retry_attempts**: Maximum number of retry attempts (default: 3)

## Usage Examples

### Example 1: Simple Booking

```python
from ride_request_app.server.database import SessionLocal
from ride_request_app.server.booking_agent import create_booking_agent

db = SessionLocal()
agent = create_booking_agent(user_id=1, db=db)

success, ride, error = agent.book_ride(
    source="City Center",
    destination="Beach Resort"
)

if success:
    print(f"✅ Ride booked! ID: {ride.id}, Status: {ride.status}")
else:
    print(f"❌ Booking failed: {error}")

db.close()
```

### Example 2: Booking with Status Check

```python
from ride_request_app.server.database import SessionLocal
from ride_request_app.server.booking_agent import create_booking_agent

db = SessionLocal()
agent = create_booking_agent(user_id=2, db=db)

# Check if user can book
is_eligible, message = agent.check_user_eligibility()
if not is_eligible:
    print(f"Cannot book: {message}")
    db.close()
    exit()

# Check available drivers
available_drivers = agent.find_available_drivers()
print(f"Available drivers: {len(available_drivers)}")

# Book the ride
success, ride, error = agent.book_ride(
    source="Train Station",
    destination="Hotel"
)

if success:
    print(f"✅ Ride booked successfully!")
    status = agent.get_agent_status()
    print(f"Agent Status: {status}")
else:
    print(f"❌ Failed: {error}")

db.close()
```

### Example 3: Booking with Retry Logic

```python
from ride_request_app.server.database import SessionLocal
from ride_request_app.server.booking_agent import create_booking_agent

db = SessionLocal()
agent = create_booking_agent(user_id=3, db=db, max_retry_attempts=5)

# Try booking with automatic retry
success, ride, error = agent.book_ride_with_retry(
    source="Office Building",
    destination="Home"
)

# Check booking history
history = agent.get_booking_history()
print(f"Total attempts: {len(history)}")
for record in history:
    print(f"  - {record['timestamp']}: {record['message']}")

db.close()
```

### Example 4: Using the Agent via API

```bash
# Start the server
python -m uvicorn ride_request_app.server.main:app --reload --port 8000

# In another terminal, use curl to book a ride
curl -X POST "http://localhost:8000/api/agent/book_ride" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "source": "Airport",
    "destination": "Hotel Downtown",
    "auto_retry": true
  }'

# Check agent status
curl "http://localhost:8000/api/agent/status/1"

# Get available drivers
curl "http://localhost:8000/api/agent/available_drivers?user_id=1"
```

## Agent Methods

### Core Methods

#### `book_ride(source, destination, request_metadata=None)`
Book a single ride without retry logic.

**Returns:** `(success: bool, ride: RideRequest, error: str)`

#### `book_ride_with_retry(source, destination, request_metadata=None)`
Book a ride with automatic retry on failure.

**Returns:** `(success: bool, ride: RideRequest, error: str)`

#### `check_user_eligibility()`
Check if user is eligible to book a ride.

**Returns:** `(is_eligible: bool, error_message: str)`

#### `find_available_drivers()`
Find all available drivers.

**Returns:** `List[Driver]`

#### `get_user_active_ride()`
Get user's current active ride.

**Returns:** `RideRequest or None`

#### `cancel_pending_ride(ride_id)`
Cancel a pending ride.

**Returns:** `(success: bool, error_message: str)`

#### `get_agent_status()`
Get comprehensive agent status.

**Returns:** `Dict` with status information

#### `get_booking_history()`
Get all booking attempts made by the agent.

**Returns:** `List[Dict]` with booking records

## Business Rules

The agent follows these business rules:

1. **One Active Ride**: Users can only have one active ride at a time (pending or accepted)
2. **Driver Availability**: Only shows available drivers (not currently on another ride)
3. **Validation**: Validates source and destination before booking
4. **Error Handling**: Gracefully handles errors and provides detailed messages
5. **Audit Trail**: Maintains a complete history of all booking attempts

## Integration Guide

### Integrating with External Systems

```python
# Example: Integrate with a scheduling system
from ride_request_app.server.database import SessionLocal
from ride_request_app.server.booking_agent import create_booking_agent
from datetime import datetime

def schedule_ride(user_id, source, destination, scheduled_time):
    """Schedule a ride for a specific time"""
    # Wait until scheduled time...
    # Then book the ride
    
    db = SessionLocal()
    agent = create_booking_agent(user_id=user_id, db=db)
    
    success, ride, error = agent.book_ride(source, destination)
    
    db.close()
    
    return {
        "scheduled_time": scheduled_time,
        "success": success,
        "ride_id": ride.id if success else None,
        "error": error
    }
```

### Monitoring and Logging

```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def monitored_booking(user_id, source, destination):
    """Booking with monitoring"""
    db = SessionLocal()
    agent = create_booking_agent(user_id=user_id, db=db)
    
    logger.info(f"Starting booking for user {user_id}")
    
    success, ride, error = agent.book_ride(source, destination)
    
    if success:
        logger.info(f"Booking successful: Ride ID {ride.id}")
    else:
        logger.error(f"Booking failed: {error}")
    
    # Log agent status
    status = agent.get_agent_status()
    logger.info(f"Agent status: {status}")
    
    db.close()
    
    return success
```

## Troubleshooting

### Common Issues

1. **"User already has an active ride"**
   - Solution: Wait for the current ride to complete or cancel it first

2. **"No available drivers"**
   - Solution: Check driver availability using `find_available_drivers()`

3. **"User not found"**
   - Solution: Verify the user ID exists in the database

4. **Database connection errors**
   - Solution: Check database configuration in `database.py`

## Testing

Test the booking agent:

```bash
# Test booking
python ride_request_app/agent_cli.py book --user-id 1 --source "Test Source" --destination "Test Destination"

# Check status
python ride_request_app/agent_cli.py status --user-id 1

# List drivers
python ride_request_app/agent_cli.py drivers --user-id 1
```

## Best Practices

1. **Always close database sessions** after using the agent
2. **Handle errors gracefully** - check success status before using ride object
3. **Use retry logic** for production environments
4. **Monitor agent history** for debugging
5. **Check eligibility** before attempting to book
6. **Log all operations** in production systems

## Future Enhancements

Potential future features:
- Scheduled bookings for future times
- Preferred driver selection
- Price estimation
- Route optimization
- Multi-stop rides
- Ride sharing capabilities
- Real-time notifications
- Machine learning for demand prediction

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review the API documentation
3. Check the booking history for error details
4. Verify database connectivity and data integrity
