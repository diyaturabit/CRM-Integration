import streamlit as st
import requests

API_URL = "http://192.168.1.70:5000"
BACKEND_PORT = "http://192.168.1.70:8000"

st.set_page_config("Smart Support Desk", layout="centered")
st.markdown("""
<style>
/* Background */
.stApp {
    background: linear-gradient(135deg, #f5f7fa, #e4ecf5);
    font-family: 'Segoe UI', sans-serif;
}

/* Titles */
h1, h2, h3 {
    color: #1f3c88;
}


/* Buttons */
.stButton>button {
    background: linear-gradient(90deg, #1f3c88, #4e8cff);
    color: white;
    border-radius: 10px;
    padding: 10px 18px;
    font-weight: 600;
    border: none;
    transition: 0.2s ease-in-out;
}

.stButton>button:hover {
    background: linear-gradient(90deg, #163172, #356ae6);
    transform: scale(1.02);
}
/* Input fields – highlighted */
input, textarea, select {
    background-color: #ffffff !important;
    border: 2px solid #c7d2fe !important;
    border-radius: 10px !important;
    padding: 10px 12px !important;
    font-size: 15px !important;
    color: #1f2937 !important;   /* dark readable text */
    transition: all 0.2s ease-in-out;
}

/* Hover effect */
input:hover, textarea:hover, select:hover {
    border-color: #4e8cff !important;
}

/* Focus effect (when clicked) */
input:focus, textarea:focus, select:focus {
    border-color: #1f3c88 !important;
    box-shadow: 0 0 0 3px rgba(79, 112, 255, 0.25) !important;
    outline: none !important;
}


/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1f3c88, #163172);
    color: white;
}

section[data-testid="stSidebar"] * {
    color: white !important;
}

/* Success / error */
.stAlert-success {
    background-color: #e6f7ee;
    border-left: 6px solid #2ecc71;
}

.stAlert-error {
    background-color: #fdecea;
    border-left: 6px solid #e74c3c;
}
</style>
""", unsafe_allow_html=True)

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
    st.markdown("<div class='card'>", unsafe_allow_html=True)

    st.title("🔐 Smart Support Desk")
    st.caption("Sign in to manage customers & tickets")

    email = st.text_input("📧 Email")
    password = st.text_input("🔑 Password", type="password")

    if st.button("Login"):
        if login(email, password):
            st.success("Login successful")
            st.rerun()
        else:
            st.error("Invalid credentials")

    st.markdown("</div>", unsafe_allow_html=True)

# -----------------------
# Create Customer
# -----------------------
def create_customer():
    st.markdown("<div class='card'>", unsafe_allow_html=True)

    st.header("👥 Create Customer")

    col1, col2 = st.columns(2)

    with col1:
        name = st.text_input("Name")
        email = st.text_input("Email")

    with col2:
        company = st.text_input("Company")
        age = st.number_input("Age", min_value=1)

    if st.button("Create Customer"):
        if not name or not email:
            st.warning("Name and Email are required")
            return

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
            st.success("✅ Customer created & synced to HubSpot")
        else:
            st.error("❌ Failed to create customer")

    st.markdown("</div>", unsafe_allow_html=True)

@st.cache_data(ttl=300)
def fetch_hubspot_customers():
    res = requests.get(
        f"{BACKEND_PORT}/sync_customers/hubspot/customers",
        headers=api_headers()
    )
    res.raise_for_status()
    return res.json()

def create_ticket():
    st.markdown("<div class='card'>", unsafe_allow_html=True)

    st.header("🎟️ Create Support Ticket")

    try:
        customers = fetch_hubspot_customers()
    except requests.exceptions.RequestException as e:
        st.error(f"Failed to fetch HubSpot customers: {e}")
        st.markdown("</div>", unsafe_allow_html=True)
        st.stop()

    if not customers:
        st.warning("No HubSpot customers found")
        st.markdown("</div>", unsafe_allow_html=True)
        st.stop()

    customer_map = {
        c["email"]: c["id"]
        for c in customers
        if c.get("email") and c.get("id")
    }

    email = st.selectbox(
        "Customer Email",
        options=list(customer_map.keys()),
        index=None,
        placeholder="Select customer"
    )

    title = st.text_input("Ticket Title")
    description = st.text_area("Description")

    priority = st.selectbox(
        "Priority",
        ["HIGH 🔴", "MEDIUM 🟠", "LOW 🟢"]
    )

    if st.button("Create Ticket", type="primary"):
        if not email or not title:
            st.warning("Customer and Title are required")
            st.markdown("</div>", unsafe_allow_html=True)
            return

        try:
            res = requests.post(
                f"{BACKEND_PORT}/sync_tickets/create_ticketdirectly",
                headers=api_headers(),
                json={
                    "email": email,
                    "title": title,
                    "description": description,
                    "priority": priority.split()[0]
                }
            )
            res.raise_for_status()
            st.success("🎉 Ticket created & synced to HubSpot")

        except requests.exceptions.HTTPError as e:
            st.error(f"HubSpot error: {e.response.text}")

        except requests.exceptions.RequestException as e:
            st.error(f"Request failed: {e}")

    st.markdown("</div>", unsafe_allow_html=True)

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
