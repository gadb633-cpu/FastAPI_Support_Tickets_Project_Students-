import logging
from fastapi import FastAPI,HTTPException,Request
from pydantic import BaseModel,Field
from helper_func import get_ticket_id,check_status_in_list,calculate_summary,change_status
from starlette.middleware.base import BaseHTTPMiddleware

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

app = FastAPI()

class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        client_ip = request.client.host
        method = request.method
        url = request.url.path

        logger.info(f"Request: {method} {url} from {client_ip}")

        response = await call_next(request)

        status_code = response.status_code
        logger.info(f"Response: {method} {url} returned {status_code} to {client_ip}")

        return response

app.add_middleware(LoggingMiddleware)

tickets = []
total = {
  "total": 0,
  "open": 0,
  "in_progress": 0,
  "closed": 0,
  "high_priority_active": 0
}
class Ticket(BaseModel):
    id:int = Field(default=len(tickets)+1)
    customer_name:str
    title:str
    description:str = Field(min_length=5)
    priority:str
    status:str = Field(default="OPEN")

class Status(BaseModel):
    status:str

@app.post("/tickets",status_code=201)
async def post_ticket(ticket:Ticket):
    if ticket.customer_name=="" or  ticket.title=="":
        raise HTTPException(status_code=422,detail="can't be empty!!")
    if ticket.priority.upper() not in ["MEDIUM","LOW","HIGH"]:
        raise HTTPException(status_code=422,detail="just in [MEDIUM,LOW, HIGH] !!")
    tickets.append(ticket)
    calculate_summary(total,ticket)
    return tickets

@app.get("/tickets/summary")
async def get_summary():
    return total

@app.get("/tickets")
async def get_tickets(status:str=None,priority:str=None):
    result = []
    for t in tickets:
        if status == None and priority == None:
            result.append(t)
        elif t.status == status or t.priority == priority:
            result.append(t)
    return result

@app.get("/tickets/{ticket_id}")
async def get_ticket(ticket_id:int):
    result = get_ticket_id(ticket_id,tickets)
    if not result:
        raise HTTPException(status_code=404,detail="Ticket not found")
    return result

@app.patch("/tickets/{ticket_id}/status")
async def update_status(ticket_id:int,status:Status):
    if status.status.upper() not in ["IN_PROGRESS","CLOSED","OPEN"]:
        raise HTTPException(status_code=422,detail="not in [IN_PROGRESS,CLOSED,OPEN]")
    ticket= get_ticket_id(ticket_id,tickets)
    if ticket:
        if ticket.status == "CLOSED":
            raise HTTPException(status_code=409,detail="it's closed")
        if ticket.status == "IN_PROGRESS":
            if status.status == "OPEN":
                raise HTTPException(status_code=409,detail="just for CLOSED!!")
        else:
            change_status(total,ticket,status.status)
            ticket.status = status.status
            return ticket.status 

@app.delete("/tickets/{ticket_id}",status_code=204)
async def delete_ticket(ticket_id:int):
    ticket = get_ticket_id(ticket_id,tickets)
    if ticket:
        if ticket.status == "CLOSED":
            tickets.remove(ticket)
            return
        else:
            raise HTTPException(status_code=409,detail="it's not CLOSED!!")
    raise HTTPException(status_code=404,detail="not found!!")