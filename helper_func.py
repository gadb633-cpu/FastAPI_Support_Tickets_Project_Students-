
def get_ticket_id(ticket_id,tickets):
    for ticket in tickets:
        if ticket.id == ticket_id:
            return ticket
    return False

def check_status_in_list(status):
    if status.status.upper() not in ["IN_PROGRESS","CLOSED","OPEN"]:
        return False
