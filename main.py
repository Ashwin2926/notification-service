import asyncio
import uuid
import json
import datetime
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, validator
from nats.aio.client import Client as NATS
# Notification Service using FastAPI and  NATS implementation.
# i am using NATS as the message broker and an in memory dictionary for data storage.

app = FastAPI()
nc = NATS()
# since i am not using a database, i am using a global store that resets on every restart. 

notifications_db = {}
class NotificationRequest(BaseModel):
    recipient: str = Field(..., min_length=1)
    message: str = Field(..., min_length=1)
    type: str

    @validator('type')
    def validate_type(cls, v):
        # checking for the three type that are allowed for the notification
        allowed = ["email", "sms", "push"]
        if v not in allowed:
            raise ValueError(f"'type' must be one of: {', '.join(allowed)}")
        return v

async def message_handler(msg):
    try:
        #this is where we handle malformed json without crashing
        data = json.loads(msg.data.decode())
        notification_id = data.get("id")
        
        if notification_id in notifications_db:
            # Updating the status to 'delivered'  
            notifications_db[notification_id].update({
                "status": "delivered",
                "delivered_at": datetime.datetime.utcnow().isoformat() + "Z"
            })
            print(f" [Worker] Delivered notification: {notification_id}")  
    except Exception as e:
        print(f" [Worker] Error: {e}") 

@app.on_event("startup")
async def startup_event():
    # Connecting to the NATS server started via Docker
    await nc.connect("nats://localhost:4222") 
    await nc.subscribe("notifications.inbound", cb=message_handler)


@app.post("/notifications", status_code=202) #the response requested
async def create_notification(req: NotificationRequest):
    notif_id = str(uuid.uuid4())
    notification = {
        "id": notif_id,
        "status": "queued",
        "recipient": req.recipient,
        "type": req.type,
        "message": req.message,
        "created_at": datetime.datetime.utcnow().isoformat() + "Z"
    }
    
    notifications_db[notif_id] = notification
    await nc.publish("notifications.inbound", json.dumps(notification).encode())
    return notification

@app.get("/notifications") 
async def list_notifications():
    return {
        "total": len(notifications_db),
        "notifications": list(notifications_db.values())
    }

@app.get("/notifications/{id}")
async def get_notification(id: str):
    if id not in notifications_db:
        raise HTTPException(status_code=404, detail="Notification not found") 
    return notifications_db[id]

@app.get("/health") 
async def health_check():
    return {
        "status": "ok",
        "nats_connected": nc.is_connected 
    }




#     curl -X POST http://127.0.0.1:3000/notifications \
# -H "Content-Type: application/json" \
# -d '{
#   "recipient": "ashwinnyamainashe@gmail.com",
#   "type": "email",
#   "message": "Your order has shipped."
# }'