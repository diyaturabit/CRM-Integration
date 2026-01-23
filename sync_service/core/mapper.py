from models.HubspotContact import HubspotContact
from models.InternalCustomer import InternalCustomer
from models.InternalTickets import InternalTickets
from models.HubspotTickets import HubspotTicket


def internal_support_to_hubspot_customer(customer:InternalCustomer)->HubspotContact:
    return HubspotContact(
        email=customer.email,
        firstname=customer.name,
        company=customer.company
        # age=customer.age
    )


def internal_support_to_hubspot_ticket(ticket:InternalTickets)->HubspotTicket:
    return HubspotTicket(
        subject=ticket.title,
        content=ticket.description,
        hs_pipeline="0",          # replace with real pipeline ID
        hs_pipeline_stage="1"
        # priority=ticket.priority.lower(),
        # customer_email=ticket.customer_email,
        # customer_name=ticket.customer_name,
        # pipeline="0",
        # hs_ticket_category="general"
    )