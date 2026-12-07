from fastapi import FastAPI,HTTPException
from pydantic import BaseModel,Field
from uuid import UUID, uuid4

app = FastAPI()

class Ticket(BaseModel):
    id:UUID = uuid4()
    customer_name:str
    title:str
    description:str = Field(min_length=5)
    priority:str
    status:str = "open"

tickets = []

@app.post("/tickets")
def post_ticket(ticket:Ticket):
    if ticket.customer_name=="" or  ticket.title=="":
        raise HTTPException(status_code=422,detail="can't be empty!!")
    if ticket.priority not in ["MEDIUM","LOW","HIGH"]:
        raise HTTPException(status_code=422,detail="jost in [MEDIUM,LOW, HIGH] !!")
    tickets.append(ticket)
    return tickets

@app.get("/tickets")
def get_tickets(status:str=None,priority:str=None):
    result = []
    for t in tickets:
        if t.status == status or t.priority == priority:
            result.append(t)
    return result

