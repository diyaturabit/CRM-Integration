from models.HubspotContact import HubspotContact
from models.InternalCustomer import InternalCustomer
from models.InternalTickets import InternalTickets
from models.HubspotTickets import HubspotTicket

HUBSPOT_PIPELINE_ID="0"
def internal_support_to_hubspot_customer(customer:InternalCustomer)->HubspotContact:
    return HubspotContact(
        email=customer.email,
        firstname=customer.name,
        company=customer.company
        # age=customer.age
    )

STATUS_TO_STAGE = {
    "Open": "1",
    "Inprogress": "2",
    "Close": "4"
}

PRIORITY_MAP = {
    "low": "LOW",
    "medium": "MEDIUM",
    "high": "HIGH",
    "urgent": "URGENT"
}

def internal_support_to_hubspot_ticket(ticket:InternalTickets)->HubspotTicket:
    ticket_status = ticket.status.capitalize() if ticket.status else "Open"
    hs_stage = STATUS_TO_STAGE.get(ticket_status, STATUS_TO_STAGE["Open"])
    return HubspotTicket(
        subject=ticket.title,
        content=ticket.description,
        hs_pipeline=HUBSPOT_PIPELINE_ID,    
        hs_pipeline_stage=hs_stage,
        hs_ticket_priority=ticket.priority.upper(),
        internal_ticket_id=str(ticket.id)
        
    )



