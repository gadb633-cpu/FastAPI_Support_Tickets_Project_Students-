
def get_ticket_id(ticket_id,tickets):
    for ticket in tickets:
        if ticket.id == ticket_id:
            return ticket
    return False

def check_status_in_list(status):
    if status not in ["IN_PROGRESS","CLOSED","OPEN"]:
        return False

def calculate_summary(total,ticket):
    total["total"] +=1
    total[ticket.status.lower()] +=1
    if ticket.priority == "high" and ticket.status != "CLOSED":
        total["high_priority_active"] +=1

def change_status(total,ticket,new_status):
    total[ticket.status.lower()] -=1
    total[new_status.lower()] +=1
    if ticket.priority == "high" and new_status == "CLOSED":
        total["high_priority_active"] -=1