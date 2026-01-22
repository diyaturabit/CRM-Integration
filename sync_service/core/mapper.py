from models.HubspotContact import HubspotContact
from models.InternalCustomer import InternalCustomer

def internal_support_to_hubspot(customer:InternalCustomer)->HubspotContact:
    return HubspotContact(
        email=customer.email,
        firstname=customer.name,
        company=customer.company
        # age=customer.age
    )