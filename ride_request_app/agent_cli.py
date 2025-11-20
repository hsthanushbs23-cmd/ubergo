#!/usr/bin/env python3
"""
Booking Agent CLI

Command-line interface for the booking agent to book rides automatically.
"""

import argparse
import sys
from sqlalchemy.orm import Session

# Add parent directory to path to import modules
sys.path.insert(0, '/home/runner/work/ubergo/ubergo')

from ride_request_app.server.database import SessionLocal
from ride_request_app.server.booking_agent import create_booking_agent
from ride_request_app.server import crud


def main():
    parser = argparse.ArgumentParser(description="Booking Agent CLI for automated ride booking")
    
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Book ride command
    book_parser = subparsers.add_parser('book', help='Book a ride')
    book_parser.add_argument('--user-id', type=int, required=True, help='User ID')
    book_parser.add_argument('--source', type=str, required=True, help='Pickup location')
    book_parser.add_argument('--destination', type=str, required=True, help='Drop-off location')
    book_parser.add_argument('--retry', action='store_true', help='Enable retry on failure')
    
    # Status command
    status_parser = subparsers.add_parser('status', help='Get agent status')
    status_parser.add_argument('--user-id', type=int, required=True, help='User ID')
    
    # Cancel ride command
    cancel_parser = subparsers.add_parser('cancel', help='Cancel a pending ride')
    cancel_parser.add_argument('--user-id', type=int, required=True, help='User ID')
    cancel_parser.add_argument('--ride-id', type=int, required=True, help='Ride ID to cancel')
    
    # List available drivers command
    drivers_parser = subparsers.add_parser('drivers', help='List available drivers')
    drivers_parser.add_argument('--user-id', type=int, required=True, help='User ID for context')
    
    # Active ride command
    active_parser = subparsers.add_parser('active', help='Get active ride')
    active_parser.add_argument('--user-id', type=int, required=True, help='User ID')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # Create database session
    db = SessionLocal()
    
    try:
        if args.command == 'book':
            handle_book_command(db, args)
        elif args.command == 'status':
            handle_status_command(db, args)
        elif args.command == 'cancel':
            handle_cancel_command(db, args)
        elif args.command == 'drivers':
            handle_drivers_command(db, args)
        elif args.command == 'active':
            handle_active_command(db, args)
    finally:
        db.close()


def handle_book_command(db: Session, args):
    """Handle the book command"""
    print(f"\n🤖 Booking Agent: Booking ride for User {args.user_id}")
    print(f"   Source: {args.source}")
    print(f"   Destination: {args.destination}")
    print(f"   Retry enabled: {args.retry}\n")
    
    # Create agent
    agent = create_booking_agent(user_id=args.user_id, db=db)
    
    # Book ride
    if args.retry:
        success, ride, error = agent.book_ride_with_retry(args.source, args.destination)
    else:
        success, ride, error = agent.book_ride(args.source, args.destination)
    
    if success:
        print(f"✅ Ride booked successfully!")
        print(f"   Ride ID: {ride.id}")
        print(f"   Status: {ride.status}")
        print(f"   User: {ride.user_id}")
        print(f"   Source: {ride.source}")
        print(f"   Destination: {ride.destination}")
    else:
        print(f"❌ Booking failed: {error}")
    
    # Show history
    history = agent.get_booking_history()
    if history:
        print(f"\n📊 Booking History ({len(history)} attempts):")
        for i, record in enumerate(history, 1):
            status_icon = "✅" if record["success"] else "❌"
            print(f"   {i}. {status_icon} {record['timestamp']} - {record['message']}")


def handle_status_command(db: Session, args):
    """Handle the status command"""
    print(f"\n🤖 Booking Agent: Status for User {args.user_id}\n")
    
    agent = create_booking_agent(user_id=args.user_id, db=db)
    status = agent.get_agent_status()
    
    print(f"User ID: {status['user_id']}")
    print(f"Eligible to book: {'✅ Yes' if status['is_eligible_to_book'] else '❌ No'}")
    if status['eligibility_message']:
        print(f"   Message: {status['eligibility_message']}")
    
    print(f"\nActive Ride: {'Yes' if status['has_active_ride'] else 'No'}")
    if status['has_active_ride']:
        print(f"   Ride ID: {status['active_ride_id']}")
        print(f"   Status: {status['active_ride_status']}")
    
    print(f"\nAvailable Drivers: {status['available_drivers_count']}")
    print(f"Total Booking Attempts: {status['total_booking_attempts']}")
    print(f"Successful Bookings: {status['successful_bookings']}")


def handle_cancel_command(db: Session, args):
    """Handle the cancel command"""
    print(f"\n🤖 Booking Agent: Cancelling ride {args.ride_id} for User {args.user_id}\n")
    
    agent = create_booking_agent(user_id=args.user_id, db=db)
    success, error = agent.cancel_pending_ride(args.ride_id)
    
    if success:
        print(f"✅ Ride {args.ride_id} cancelled successfully!")
    else:
        print(f"❌ Cancellation failed: {error}")


def handle_drivers_command(db: Session, args):
    """Handle the drivers command"""
    print(f"\n🤖 Booking Agent: Available Drivers\n")
    
    agent = create_booking_agent(user_id=args.user_id, db=db)
    drivers = agent.find_available_drivers()
    
    if drivers:
        print(f"Found {len(drivers)} available driver(s):\n")
        for driver in drivers:
            print(f"   🚗 Driver {driver.id}: {driver.name}")
            print(f"      Status: {driver.status}")
    else:
        print("No available drivers at the moment.")


def handle_active_command(db: Session, args):
    """Handle the active command"""
    print(f"\n🤖 Booking Agent: Active Ride for User {args.user_id}\n")
    
    agent = create_booking_agent(user_id=args.user_id, db=db)
    active_ride = agent.get_user_active_ride()
    
    if active_ride:
        print(f"Active Ride Found:")
        print(f"   Ride ID: {active_ride.id}")
        print(f"   Source: {active_ride.source}")
        print(f"   Destination: {active_ride.destination}")
        print(f"   Status: {active_ride.status}")
        print(f"   Driver ID: {active_ride.driver_id if active_ride.driver_id else 'Not assigned yet'}")
    else:
        print("No active ride found.")


if __name__ == "__main__":
    main()
