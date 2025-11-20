# 🚀 Booking Agent Quick Reference

## Installation

```bash
# Already included in requirements.txt
pip install fastapi uvicorn sqlalchemy psycopg2-binary python-multipart Jinja2
```

## Quick Start

### 1. Python API

```python
from ride_request_app.server.database import SessionLocal
from ride_request_app.server.booking_agent import create_booking_agent

# Create session and agent
db = SessionLocal()
agent = create_booking_agent(user_id=1, db=db)

# Book a ride
success, ride, error = agent.book_ride(
    source="Downtown",
    destination="Airport"
)

if success:
    print(f"✅ Ride {ride.id} booked!")
else:
    print(f"❌ Error: {error}")

db.close()
```

### 2. Command Line

```bash
# Book a ride
python ride_request_app/agent_cli.py book \
    --user-id 1 \
    --source "Downtown" \
    --destination "Airport"

# Check status
python ride_request_app/agent_cli.py status --user-id 1

# List drivers
python ride_request_app/agent_cli.py drivers --user-id 1
```

### 3. REST API

```bash
# Start server
python -m uvicorn ride_request_app.server.main:app --reload --port 8000

# Book via curl
curl -X POST "http://localhost:8000/api/agent/book_ride" \
  -H "Content-Type: application/json" \
  -d '{"user_id": 1, "source": "Downtown", "destination": "Airport", "auto_retry": true}'
```

## Core Methods

| Method | Description |
|--------|-------------|
| `book_ride()` | Book a single ride |
| `book_ride_with_retry()` | Book with automatic retry |
| `check_user_eligibility()` | Check if user can book |
| `find_available_drivers()` | Get available drivers |
| `get_user_active_ride()` | Get user's current ride |
| `cancel_pending_ride()` | Cancel a pending ride |
| `get_agent_status()` | Get comprehensive status |
| `get_booking_history()` | Get all booking attempts |

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/agent/book_ride` | POST | Book a ride |
| `/api/agent/status/{user_id}` | GET | Get status |
| `/api/agent/cancel_ride` | POST | Cancel ride |
| `/api/agent/available_drivers` | GET | List drivers |
| `/api/agent/active_ride/{user_id}` | GET | Get active ride |

## Configuration Options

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

## Business Rules

✅ One active ride per user
✅ Only show available drivers
✅ Validate source/destination
✅ Graceful error handling
✅ Complete audit trail

## Common Use Cases

### 1. Simple Booking
```python
agent = create_booking_agent(user_id=1, db=db)
success, ride, error = agent.book_ride("City Center", "Airport")
```

### 2. Check Before Booking
```python
agent = create_booking_agent(user_id=1, db=db)
is_eligible, msg = agent.check_user_eligibility()
if is_eligible:
    success, ride, error = agent.book_ride("Source", "Dest")
```

### 3. Book with Retry
```python
agent = create_booking_agent(user_id=1, db=db, max_retry_attempts=5)
success, ride, error = agent.book_ride_with_retry("Source", "Dest")
```

### 4. Monitor Active Ride
```python
agent = create_booking_agent(user_id=1, db=db)
active_ride = agent.get_user_active_ride()
if active_ride:
    print(f"Ride {active_ride.id}: {active_ride.status}")
```

### 5. Get Full Status
```python
agent = create_booking_agent(user_id=1, db=db)
status = agent.get_agent_status()
print(f"Eligible: {status['is_eligible_to_book']}")
print(f"Active ride: {status['has_active_ride']}")
print(f"Available drivers: {status['available_drivers_count']}")
```

## CLI Commands Reference

```bash
# Book a ride
python ride_request_app/agent_cli.py book \
    --user-id USER_ID \
    --source "PICKUP" \
    --destination "DROPOFF" \
    [--retry]

# Check agent status
python ride_request_app/agent_cli.py status --user-id USER_ID

# List available drivers
python ride_request_app/agent_cli.py drivers --user-id USER_ID

# Get active ride
python ride_request_app/agent_cli.py active --user-id USER_ID

# Cancel a ride
python ride_request_app/agent_cli.py cancel \
    --user-id USER_ID \
    --ride-id RIDE_ID
```

## Error Handling

```python
agent = create_booking_agent(user_id=1, db=db)
success, ride, error = agent.book_ride("Source", "Dest")

if not success:
    if "already has an active ride" in error:
        print("User is currently on another ride")
    elif "not found" in error:
        print("User does not exist")
    else:
        print(f"Booking error: {error}")
```

## Full Documentation

See `docs/booking_agent_guide.md` for complete documentation.

## Testing

See `test_booking_agent_examples.py` for test examples.

---

**Need Help?**
- Check the [full documentation](docs/booking_agent_guide.md)
- Review the [demo script](demo_agent.py)
- See [test examples](test_booking_agent_examples.py)
