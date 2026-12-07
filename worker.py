# worker.py - Simplified version without Celery
import threading
from database import get_session
from models import Order

def process_order_task(order_id: int):
    """Process order synchronously (no Celery needed)"""
    print(f"Processing order {order_id}...")
    
    # Create a new session for this background thread
    session = next(get_session())
    try:
        order = session.get(Order, order_id)
        if order:
            # Simulate order processing
            print(f"Order {order_id}: Processing items...")
            # Add your order processing logic here
            print(f"Order {order_id}: Completed successfully")
        else:
            print(f"Order {order_id}: Not found")
    except Exception as e:
        print(f"Error processing order {order_id}: {e}")
    finally:
        session.close()

# For compatibility with existing code
class MockCeleryTask:
    def delay(self, order_id):
        # Run in background thread to avoid blocking
        thread = threading.Thread(target=process_order_task, args=(order_id,))
        thread.start()
        return thread

# Mock the Celery task
process_order_task_mock = MockCeleryTask()