import streamlit as st
import requests

API_URL = "http://192.168.1.70:5000"
BACKEND_PORT = "http://192.168.1.70:8000"

st.set_page_config("Smart Support Desk", layout="centered")

# -----------------------
# Helpers
# -----------------------
def api_headers():
    return {
        "Authorization": f"Bearer {st.session_state['token']}"
    }

def login(email, password):
    res = requests.post(
        f"{API_URL}/auth/login",
        json={"email": email, "password": password}
    )
    if res.status_code == 200:
        data = res.json()
        st.session_state["token"] = data["access_token"]
        st.session_state["role"] = data["role"]
        return True
    return False


# -----------------------
# Login Page
# -----------------------
def login_page():
    st.title("🔐 Login")

    email = st.text_input("Email")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if login(email, password):
            st.success("Login successful")
            st.rerun()
        else:
            st.error("Invalid credentials")


# -----------------------
# Create Customer
# -----------------------
def create_customer():
    st.header("👥 Create Customer")

    name = st.text_input("Name")
    email = st.text_input("Email")
    company = st.text_input("Company")
    age = st.number_input("Age", min_value=1)

    if st.button("Create Customer"):
        if not name or not email:
            st.warning("Name and Email are required")
            return

        # Local DB
        res = requests.post(
            f"{BACKEND_PORT}/sync_customers/create_customers",
            headers=api_headers(),
            json={
                "name": name,
                "email": email,
                "company": company,
                "age": age
            }
        )
        if res.status_code == 201:
            hubspot_id=res.json().get("hubspot_id")
            st.success("Customer created in hubspot")
            st.session_state["hubspot_customer_id"] = hubspot_id
        else:
            st.error("❌ Failed to create customer")
            st.rerun()

        st.success("✅ Customer created & synced to HubSpot")

def create_ticket():
    st.header("🎟️ Create Ticket")

    res = requests.get(
        f"{BACKEND_PORT}/sync_customers/hubspot/customers",
        headers=api_headers()
    )

    if res.status_code != 200:
        st.error("Failed to fetch HubSpot customers")
        st.stop()

    customers = res.json()

    if not customers:
        st.warning("No HubSpot customers found")
        st.stop()

    # email → contact_id mapping
    customer_map = {
        c["email"]: c["id"]
        for c in customers
        if c.get("email")
    }

    email = st.selectbox(
        "Customer Email",
        options=[""] + list(customer_map.keys())
    )

    title = st.text_input("Title")
    description = st.text_area("Description")
    priority = st.selectbox("Priority", ["High", "Medium", "Low"])

    if st.button("Create Ticket"):
        if not email or not title:
            st.warning("Customer and Title are required")
            return

        res = requests.post(
            f"{BACKEND_PORT}/sync_tickets/create_ticketdirectly",
            headers=api_headers(),
            json={
                "email": email,
                "title": title,
                "description": description,
                "priority": priority
            }
        )

        if res.status_code == 200:
            st.success("🎉 Ticket created & synced to HubSpot")
            st.json(res.json())
        else:
            st.error(res.text)


# -----------------------
# Main
# -----------------------
if "token" not in st.session_state:
    login_page()
else:
    st.sidebar.title("🧠 Smart Support Desk")
    st.sidebar.caption(f"Role: {st.session_state['role']}")

    page = st.sidebar.radio(
        "Navigate",
        ["Create Customer", "Create Ticket", "Logout"]
    )

    if page == "Create Customer":
        create_customer()

    elif page == "Create Ticket":
        create_ticket()

    elif page == "Logout":
        st.session_state.clear()
        st.rerun()
