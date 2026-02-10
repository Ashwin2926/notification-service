# Notification Service instuctions

##  1. Setup Instructions  
1. Install dependencies: pip install fastapi uvicorn nats-py pydantic
2. Ensure NATS is running: docker run -d --name nats-server -p 4222:4222 -p 8222:8222 nats:latest

## 2. How to Run
- uvicorn main:app --port 3000

## 3.  
curl http://localhost:3000/health
- **Post:** curl -X POST http://127.0.0.1:3000/notifications \
-H "Content-Type: application/json" \
-d '{
  "recipient": "ashwinnyamainashe@gmail.com",
  "type": "email",
  "message": "My name is ashwin."
}'
- **List All:** curl http://localhost:3000/notifications

## 4
- I chose to implement the API and the Worker within the same FastAPI process to simplify the in memory storage requirement, ensuring both components share the same dictionary without needing an external cache. I used Pydantic's validation to strictly enforce the email/sms/push type constraint and return clean 400 errors. For the worker, I implemented an asynchronous NATS subscription that processes messages without blocking the main API thread.

##  5.   
- Implement NATS JetStream for message persistence 
- Add a persistent database PostgreSQL instead of in-memory storage.
- Separate the worker into a distinct microservice for better scaling.