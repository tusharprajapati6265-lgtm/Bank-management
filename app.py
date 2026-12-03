import json
import os
import random
import string

import streamlit as st

# ----------------------------------------------------------------------------
# Config
# ----------------------------------------------------------------------------
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json")
MAX_DEPOSIT = 10000
CURRENCY = "₹"

st.set_page_config(page_title="Simple Bank", page_icon="🏦", layout="centered")

st.markdown(
    """
    <style>
    .balance-card {
        background: #0F5C4D;
        color: #F4F7F5;
        padding: 1.4rem 1.6rem;
        border-radius: 10px;
        margin-bottom: 1rem;
    }
    .balance-card .label { font-size: 0.95rem; opacity: 0.8; }
    .balance-card .amount { font-size: 2.4rem; font-weight: 700; line-height: 1.2; }
    .balance-card .acc { font-size: 0.9rem; opacity: 0.8; margin-top: 0.4rem; }
    </style>
    """,
    unsafe_allow_html=True,
)


# ----------------------------------------------------------------------------
# Data layer (same data.json format as the original script)
# ----------------------------------------------------------------------------
def load_data():
    """Load accounts safely: missing/empty/corrupt file -> empty list."""
    if not os.path.exists(DB_PATH):
        return []
    try:
        with open(DB_PATH, "r") as fs:
            loaded = json.load(fs)
            return loaded if isinstance(loaded, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def save_data(data):
    with open(DB_PATH, "w") as fs:
        json.dump(data, fs, indent=4)


def generate_account(data):
    """3 digits + 2 letters + 1 special char, shuffled, guaranteed unique."""
    while True:
        chars = (
            random.choices(string.digits, k=3)
            + random.choices(string.ascii_letters, k=2)
            + random.choices("!@#$%&*", k=1)
        )
        random.shuffle(chars)
        account = "".join(chars)
        if not any(u.get("accountNo.") == account for u in data):
            return account


def find_user(data, accountno, pin=None):
    for u in data:
        if u.get("accountNo.") == accountno and (pin is None or u.get("pin") == pin):
            return u
    return None


# ----------------------------------------------------------------------------
# Actions (each returns (ok, message))
# ----------------------------------------------------------------------------
def create_account(name, age, phone, email, pin):
    if not name.strip():
        return False, "Enter your name.", None
    if age < 18:
        return False, "You must be 18 or older to open an account.", None
    if not (phone.isdigit() and len(phone) >= 7):
        return False, "Enter a valid contact number (digits only).", None
    if not pin.isdigit() or len(pin) != 4:
        return False, "PIN must be exactly 4 digits.", None

    data = load_data()
    info = {
        "name": name.strip(),
        "age": int(age),
        "phone": int(phone),
        "email": email.strip(),
        "pin": int(pin),
        "accountNo.": generate_account(data),
        "balance": 0,
    }
    data.append(info)
    save_data(data)
    return True, "Account created.", info


def login(accountno, pin):
    if not pin.isdigit():
        return None
    return find_user(load_data(), accountno.strip(), int(pin))


def deposit(accountno, amount):
    if amount <= 0 or amount > MAX_DEPOSIT:
        return False, f"Deposit must be between {CURRENCY}1 and {CURRENCY}{MAX_DEPOSIT:,}."
    data = load_data()
    user = find_user(data, accountno)
    if user is None:
        return False, "Account not found."
    user["balance"] += amount
    save_data(data)
    return True, f"Deposited {CURRENCY}{amount:,}."


def withdraw(accountno, amount):
    if amount <= 0:
        return False, "Enter an amount greater than zero."
    data = load_data()
    user = find_user(data, accountno)
    if user is None:
        return False, "Account not found."
    if user["balance"] < amount:
        return False, "Insufficient balance."
    user["balance"] -= amount
    save_data(data)
    return True, f"Withdrew {CURRENCY}{amount:,}."


def update_details(accountno, name, age, email, pin, phone):
    data = load_data()
    user = find_user(data, accountno)
    if user is None:
        return False, "Account not found."
    if age and age < 18:
        return False, "Age must be 18 or older."
    if phone and not (phone.isdigit() and len(phone) >= 7):
        return False, "Contact number must be digits only."
    if pin and (not pin.isdigit() or len(pin) != 4):
        return False, "PIN must be exactly 4 digits. Nothing was changed."

    if name.strip():
        user["name"] = name.strip()
    if age:
        user["age"] = int(age)
    if email.strip():
        user["email"] = email.strip()
    if pin:
        user["pin"] = int(pin)
    if phone:
        user["phone"] = int(phone)
    save_data(data)
    return True, "Details saved."


def delete_account(accountno):
    data = load_data()
    user = find_user(data, accountno)
    if user is None:
        return False
    data.remove(user)
    save_data(data)
    return True


# ----------------------------------------------------------------------------
# UI helpers
# ----------------------------------------------------------------------------
def current_user():
    acc = st.session_state.get("account")
    return find_user(load_data(), acc) if acc else None


def show_result(ok, message):
    (st.success if ok else st.error)(message)


def balance_card(user):
    st.markdown(
        f"""
        <div class="balance-card">
            <div class="label">Available balance</div>
            <div class="amount">{CURRENCY}{user['balance']:,}</div>
            <div class="acc">Account {user['accountNo.']}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ----------------------------------------------------------------------------
# Signed-out view
# ----------------------------------------------------------------------------
def signed_out_view():
    st.title("🏦 Simple Bank")
    st.caption("Open an account, move money around and manage your details.")
    st.info(
        "This is a demo. Please don't enter real personal details, "
        "and use a made-up PIN.",
        icon="ℹ️",
    )

    tab_login, tab_create = st.tabs(["Log in", "Open an account"])

    with tab_login:
        with st.form("login_form"):
            acc = st.text_input("Account number")
            pin = st.text_input("PIN", type="password", max_chars=4)
            submitted = st.form_submit_button("Log in", type="primary")
        if submitted:
            user = login(acc, pin)
            if user is None:
                st.error("Account number or PIN is wrong. Check both and try again.")
            else:
                st.session_state["account"] = user["accountNo."]
                st.rerun()

    with tab_create:
        with st.form("create_form"):
            name = st.text_input("Full name")
            age = st.number_input("Age", min_value=0, max_value=120, value=18, step=1)
            phone = st.text_input("Contact number")
            email = st.text_input("Email")
            pin = st.text_input("Choose a 4-digit PIN", type="password", max_chars=4)
            submitted = st.form_submit_button("Open account", type="primary")
        if submitted:
            ok, msg, info = create_account(name, int(age), phone, email, pin)
            if ok:
                st.success(f"{msg} Save your account number. You need it to log in.")
                st.code(info["accountNo."], language=None)
                st.balloons()
            else:
                st.error(msg)


# ----------------------------------------------------------------------------
# Signed-in view
# ----------------------------------------------------------------------------
def signed_in_view(user):
    with st.sidebar:
        st.markdown(f"### Hi, {user['name'].split()[0]} 👋")
        page = st.radio(
            "Menu",
            ["Overview", "Deposit", "Withdraw", "My details", "Update details", "Close account"],
            label_visibility="collapsed",
        )
        st.divider()
        if st.button("Log out", use_container_width=True):
            st.session_state.pop("account", None)
            st.rerun()

    acc = user["accountNo."]

    if page == "Overview":
        st.title("Overview")
        balance_card(user)
        c1, c2 = st.columns(2)
        c1.metric("Name", user["name"])
        c2.metric("Email", user["email"] or "-")

    elif page == "Deposit":
        st.title("Deposit")
        balance_card(user)
        with st.form("deposit_form", clear_on_submit=True):
            amount = st.number_input(
                f"Amount ({CURRENCY})", min_value=0, max_value=MAX_DEPOSIT, step=100,
                help=f"Up to {CURRENCY}{MAX_DEPOSIT:,} per deposit.",
            )
            if st.form_submit_button("Deposit", type="primary"):
                ok, msg = deposit(acc, int(amount))
                if ok:
                    st.toast(msg, icon="✅")
                    st.rerun()
                else:
                    st.error(msg)

    elif page == "Withdraw":
        st.title("Withdraw")
        balance_card(user)
        with st.form("withdraw_form", clear_on_submit=True):
            amount = st.number_input(f"Amount ({CURRENCY})", min_value=0, step=100)
            if st.form_submit_button("Withdraw", type="primary"):
                ok, msg = withdraw(acc, int(amount))
                if ok:
                    st.toast(msg, icon="✅")
                    st.rerun()
                else:
                    st.error(msg)

    elif page == "My details":
        st.title("My details")
        st.table(
            {
                "Name": [user["name"]],
                "Age": [user["age"]],
                "Contact number": [user["phone"]],
                "Email": [user["email"]],
                "Account number": [user["accountNo."]],
                "Balance": [f"{CURRENCY}{user['balance']:,}"],
            }
        )

    elif page == "Update details":
        st.title("Update details")
        st.caption("Fill in only what you want to change. Account number and balance can't be edited.")
        with st.form("update_form"):
            name = st.text_input("New name")
            age = st.number_input("New age (0 = no change)", min_value=0, max_value=120, value=0, step=1)
            email = st.text_input("New email")
            pin = st.text_input("New 4-digit PIN", type="password", max_chars=4)
            phone = st.text_input("New contact number")
            if st.form_submit_button("Save changes", type="primary"):
                ok, msg = update_details(acc, name, int(age), email, pin, phone)
                if ok:
                    st.toast(msg, icon="✅")
                    st.rerun()
                else:
                    st.error(msg)

    elif page == "Close account":
        st.title("Close account")
        st.warning("Closing your account deletes it permanently. This can't be undone.")
        confirm = st.checkbox("I understand and want to close my account")
        if st.button("Close my account", type="primary", disabled=not confirm):
            if delete_account(acc):
                st.session_state.pop("account", None)
                st.session_state["flash"] = "Your account was closed."
                st.rerun()


# ----------------------------------------------------------------------------
# Entry point
# ----------------------------------------------------------------------------
flash = st.session_state.pop("flash", None)
user = current_user()

if user is None:
    st.session_state.pop("account", None)
    if flash:
        st.success(flash)
    signed_out_view()
else:
    signed_in_view(user)