from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from contextlib import asynccontextmanager
from sqlmodel import Session, select
from database import get_session, create_db_and_tables
from models import MenuItem, Order
from typing import List, Optional, Any, Dict
import json
from datetime import datetime

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🚀 Starting POS API...")
    try:
        create_db_and_tables()
        print("✅ Database ready")
    except Exception as e:
        print(f"❌ Database error: {e}")
    yield
    print("👋 Shutting down...")

app = FastAPI(title="Python POS API", lifespan=lifespan)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_index():
    try:
        return FileResponse("index.html")
    except FileNotFoundError:
        return JSONResponse(status_code=404, content={"error": "index.html not found"})

@app.post("/api/orders", status_code=status.HTTP_201_CREATED)
async def create_order(request: Dict[str, Any], db: Session = Depends(get_session)):
    """Create a new order - handles frontend format."""
    
    print("\n📥 Received order request:")
    print(json.dumps(request, indent=2))
    
    try:
        # Extract data from frontend format
        customer_name = request.get('customer_name', 'Anonymous')
        
        # Handle total_price or total_amount
        total_amount = request.get('total_price') or request.get('total_amount') or 0
        
        # Since frontend doesn't send items, create a default item
        # This ensures the order has something in items_json
        items = []
        
        # Check if items are in the request
        if 'items' in request and request['items']:
            items = request['items']
        elif 'cart' in request and request['cart']:
            items = request['cart']
        else:
            # If no items provided, create a placeholder
            items = [{
                "menu_item_id": 1,
                "quantity": 1,
                "name": "Product",
                "price": total_amount if total_amount > 0 else 15.00
            }]
        
        # Process items
        processed_items = []
        for item in items:
            processed_item = {
                "menu_item_id": item.get('menu_item_id') or item.get('id', 1),
                "quantity": item.get('quantity', 1),
                "name": item.get('name', 'Product'),
                "price": float(item.get('price', total_amount if total_amount > 0 else 15.00))
            }
            processed_items.append(processed_item)
        
        # Calculate total if not provided or if zero
        if total_amount == 0 and processed_items:
            total_amount = sum(item['price'] * item['quantity'] for item in processed_items)
        
        items_json = json.dumps(processed_items)
        
        # Create order
        order = Order(
            total_amount=float(total_amount),
            customer_name=customer_name,
            items_json=items_json,
            status="pending"
        )
        
        db.add(order)
        db.commit()
        db.refresh(order)
        
        print(f"✅ Order {order.id} created: ${total_amount} - {len(processed_items)} items")
        
        return {
            "status": "success",
            "order_id": order.id,
            "total_amount": total_amount,
            "message": "Order placed successfully"
        }
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Keep your existing endpoints
@app.post("/api/admin/menu", status_code=status.HTTP_201_CREATED)
def add_menu_item(item: MenuItem, db: Session = Depends(get_session)):
    db.add(item)
    db.commit()
    db.refresh(item)
    return item

@app.get("/api/admin/menu")
def get_menu_items(db: Session = Depends(get_session)):
    items = db.exec(select(MenuItem)).all()
    return items

@app.get("/api/orders")
def get_all_orders(db: Session = Depends(get_session)):
    orders = db.exec(select(Order)).all()
    return [
        {
            "id": order.id,
            "total_amount": order.total_amount,
            "customer_name": order.customer_name,
            "status": order.status,
            "created_at": order.created_at.isoformat(),
            "items": json.loads(order.items_json) if order.items_json else []
        }
        for order in orders
    ]

@app.get("/api/orders/{order_id}")
def get_order(order_id: int, db: Session = Depends(get_session)):
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    items = json.loads(order.items_json) if order.items_json else []
    return {
        "id": order.id,
        "total_amount": order.total_amount,
        "customer_name": order.customer_name,
        "status": order.status,
        "created_at": order.created_at.isoformat(),
        "items": items
    }

@app.delete("/api/orders/{order_id}")
def delete_order(order_id: int, db: Session = Depends(get_session)):
    """Delete an order (for testing)."""
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    db.delete(order)
    db.commit()
    return {"message": f"Order {order_id} deleted"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.get("/admin")
def admin_dashboard():
    """Serve the admin dashboard."""
    try:
        return FileResponse("admin.html")
    except FileNotFoundError:
        return JSONResponse(status_code=404, content={"error": "admin.html not found"})
    