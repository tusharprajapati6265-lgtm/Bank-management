import html
import json
from datetime import datetime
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
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;800&display=swap');
    html, body, .stApp, button, input { font-family: 'Plus Jakarta Sans', system-ui, sans-serif !important; }
    #MainMenu, footer, header[data-testid="stHeader"] { visibility: hidden; height: 0; }
    .block-container { padding-top: 2rem; max-width: 760px; }
    .stApp {
        background:
            radial-gradient(900px 400px at 85% -10%, rgba(45,212,167,0.14), transparent 60%),
            radial-gradient(700px 400px at -10% 110%, rgba(56,189,248,0.10), transparent 60%),
            #0B1115;
    }
    h1, h2, h3 { letter-spacing: -0.02em; }

    /* hero */
    .hero { text-align: center; padding: 1.2rem 0 1.4rem; }
    .hero .logo { font-size: 2.6rem; }
    .hero h1 {
        font-size: 2.8rem; font-weight: 800; margin: 0.2rem 0 0.4rem;
        background: linear-gradient(90deg, #2DD4A7, #7DD3FC);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    }
    .hero p { color: #93A7A3; font-size: 1.05rem; margin: 0; }
    .pills { display: flex; gap: .5rem; justify-content: center; flex-wrap: wrap; margin-top: 1rem; }
    .pill {
        padding: .3rem .8rem; border-radius: 999px; font-size: .82rem;
        background: rgba(45,212,167,.10); border: 1px solid rgba(45,212,167,.30); color: #7FE8C8;
    }
    .demo-note {
        text-align: center; font-size: .82rem; color: #8AA19C; margin: .2rem 0 1rem;
    }

    /* forms as cards */
    [data-testid="stForm"] {
        background: #121C22; border: 1px solid #1F2E36; border-radius: 16px;
        padding: 1.4rem 1.4rem 1rem; box-shadow: 0 10px 30px rgba(0,0,0,.25);
    }
    .stTextInput input, .stNumberInput input {
        border-radius: 10px !important; background: #0D161B !important;
    }
    .stButton > button, [data-testid="stFormSubmitButton"] > button {
        border-radius: 10px; font-weight: 600; padding: .55rem 1.2rem;
        transition: transform .12s ease, box-shadow .12s ease;
    }
    .stButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover {
        transform: translateY(-1px); box-shadow: 0 6px 18px rgba(45,212,167,.25);
    }
    button[kind="primary"], button[kind="primaryFormSubmit"] {
        background: linear-gradient(90deg, #2DD4A7, #22B8CF) !important;
        color: #06201A !important; border: none !important;
    }
    [data-baseweb="tab-list"] { gap: .4rem; }
    [data-baseweb="tab"] { border-radius: 10px 10px 0 0; padding: .6rem 1.2rem; }

    /* sidebar */
    [data-testid="stSidebar"] { background: #0E161B; border-right: 1px solid #1F2E36; }
    .side-user { display:flex; align-items:center; gap:.7rem; margin-bottom:.6rem; }
    .avatar {
        width: 44px; height: 44px; border-radius: 50%; display:flex; align-items:center;
        justify-content:center; font-weight:700; color:#06201A;
        background: linear-gradient(135deg, #2DD4A7, #7DD3FC);
    }
    .side-user .n { font-weight: 600; line-height: 1.1; }
    .side-user .s { font-size: .78rem; color: #8AA19C; }

    /* bank card */
    .bank-card {
        position: relative; overflow: hidden; border-radius: 20px; padding: 1.5rem 1.7rem;
        color: #ECFFF9; margin-bottom: 1.2rem; min-height: 190px;
        background: linear-gradient(135deg, #0F766E 0%, #0B4F55 55%, #123A5A 100%);
        box-shadow: 0 18px 40px rgba(15,118,110,.35);
    }
    .bank-card::after {
        content: ""; position: absolute; right: -60px; top: -60px; width: 220px; height: 220px;
        border-radius: 50%; background: rgba(255,255,255,.08);
    }
    .bank-card .top { display:flex; justify-content:space-between; align-items:center; }
    .bank-card .brand { font-weight: 700; letter-spacing: .08em; font-size: .9rem; opacity: .9; }
    .chip {
        width: 42px; height: 30px; border-radius: 6px;
        background: linear-gradient(135deg, #F7D774, #C99A2E);
    }
    .bank-card .label { margin-top: 1.1rem; font-size: .8rem; opacity: .75; }
    .bank-card .amount { font-size: 2.6rem; font-weight: 800; line-height: 1.1; }
    .bank-card .bottom { display:flex; justify-content:space-between; margin-top: 1.1rem; font-size: .85rem; }
    .bank-card .mono { font-family: ui-monospace, Menlo, Consolas, monospace; letter-spacing: .12em; }
    .bank-card .small { opacity: .7; font-size: .7rem; display:block; }

    /* stat tiles + detail rows */
    .tiles { display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: .8rem; margin-bottom: 1rem; }
    .tile { background: #121C22; border: 1px solid #1F2E36; border-radius: 14px; padding: 1rem 1.1rem; }
    .tile .k { color: #8AA19C; font-size: .78rem; text-transform: uppercase; letter-spacing: .06em; }
    .tile .v { font-size: 1.15rem; font-weight: 600; margin-top: .2rem; word-break: break-word; }
    .rows { background: #121C22; border: 1px solid #1F2E36; border-radius: 14px; overflow: hidden; }
    .row { display:flex; justify-content:space-between; padding: .85rem 1.1rem; border-bottom: 1px solid #1B2830; }
    .row:last-child { border-bottom: none; }
    .row .k { color: #8AA19C; }
    .row .v { font-weight: 600; }

    /* ---- v3: motion + glass ---- */
    @keyframes aurora { 0% {background-position: 0 0, 0 0, 0% 50%;} 50% {background-position: 0 0, 0 0, 100% 50%;} 100% {background-position: 0 0, 0 0, 0% 50%;} }
    @keyframes floaty { 0%,100% { transform: translateY(0) rotate(-2deg); } 50% { transform: translateY(-10px) rotate(-2deg); } }
    @keyframes sweep { 0% { transform: translateX(-120%); } 60%,100% { transform: translateX(220%); } }
    @keyframes fadeup { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: none; } }
    .stApp {
        background:
            radial-gradient(900px 420px at 85% -10%, rgba(45,212,167,0.20), transparent 60%),
            radial-gradient(700px 420px at -10% 110%, rgba(125,211,252,0.16), transparent 60%),
            linear-gradient(120deg, #0B1115, #0D2128, #0B1A2E, #0B1115) !important;
        background-size: auto, auto, 300% 300% !important;
        animation: aurora 20s ease infinite;
    }
    .block-container > div { animation: fadeup .55s ease both; }
    [data-testid="stForm"], .tile, .rows {
        background: rgba(255,255,255,.045) !important;
        backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px);
        border: 1px solid rgba(255,255,255,.09) !important;
    }
    .tile { transition: transform .15s ease; } .tile:hover { transform: translateY(-3px); }
    .hero h1 { font-size: 3.2rem; }
    .bank-card { transition: transform .25s ease, box-shadow .25s ease; }
    .bank-card:hover { transform: translateY(-4px) scale(1.012); box-shadow: 0 26px 60px rgba(45,212,167,.35); }
    .bank-card::before {
        content: ""; position: absolute; top: 0; left: 0; width: 40%; height: 100%;
        background: linear-gradient(100deg, transparent, rgba(255,255,255,.18), transparent);
        animation: sweep 5s ease-in-out infinite;
    }
    .bank-card.float { animation: floaty 5s ease-in-out infinite; max-width: 420px; margin: 0 auto 1.6rem; }
    .act { display:flex; align-items:center; gap:.9rem; padding:.8rem 1rem; border-bottom:1px solid rgba(255,255,255,.06); }
    .act:last-child { border-bottom: none; }
    .act .ic { width:38px; height:38px; border-radius:50%; display:flex; align-items:center; justify-content:center; font-weight:800; }
    .act .ic.plus { background: rgba(45,212,167,.15); color:#2DD4A7; }
    .act .ic.minus { background: rgba(251,113,133,.15); color:#FB7185; }
    .act .t { flex:1; } .act .t b { display:block; } .act .t span { color:#8AA19C; font-size:.78rem; }
    .act .amt { font-weight:800; } .amt.plus { color:#2DD4A7; } .amt.minus { color:#FB7185; }
    .empty { text-align:center; color:#8AA19C; padding:1.4rem; }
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


def log_tx(user, kind, amount):
    tx = user.setdefault("transactions", [])
    tx.append({"type": kind, "amount": amount, "time": datetime.now().strftime("%d %b, %I:%M %p")})
    del tx[:-20]


def deposit(accountno, amount):
    if amount <= 0 or amount > MAX_DEPOSIT:
        return False, f"Deposit must be between {CURRENCY}1 and {CURRENCY}{MAX_DEPOSIT:,}."
    data = load_data()
    user = find_user(data, accountno)
    if user is None:
        return False, "Account not found."
    user["balance"] += amount
    log_tx(user, "Deposit", amount)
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
    log_tx(user, "Withdrawal", amount)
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
    name = html.escape(user["name"]).upper()
    acc = html.escape(user["accountNo."])
    st.markdown(
        f"""
        <div class="bank-card">
            <div class="top"><span class="brand">SIMPLE BANK</span><div class="chip"></div></div>
            <div class="label">Available balance</div>
            <div class="amount">{CURRENCY}{user['balance']:,}</div>
            <div class="bottom">
                <div><span class="small">ACCOUNT NO.</span><span class="mono">{acc}</span></div>
                <div style="text-align:right"><span class="small">HOLDER</span>{name}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def tiles(items):
    cells = "".join(
        f'<div class="tile"><div class="k">{html.escape(k)}</div>'
        f'<div class="v">{html.escape(str(v))}</div></div>'
        for k, v in items
    )
    st.markdown(f'<div class="tiles">{cells}</div>', unsafe_allow_html=True)


def detail_rows(items):
    rows = "".join(
        f'<div class="row"><span class="k">{html.escape(k)}</span>'
        f'<span class="v">{html.escape(str(v))}</span></div>'
        for k, v in items
    )
    st.markdown(f'<div class="rows">{rows}</div>', unsafe_allow_html=True)


def activity(user):
    tx = user.get("transactions", [])[::-1][:6]
    if not tx:
        body = '<div class="empty">Abhi koi transaction nahi. Pehla deposit karke dekho! 💸</div>'
    else:
        body = "".join(
            f'<div class="act"><div class="ic {"plus" if t["type"] == "Deposit" else "minus"}">'
            f'{"↓" if t["type"] == "Deposit" else "↑"}</div>'
            f'<div class="t"><b>{html.escape(t["type"])}</b><span>{html.escape(t["time"])}</span></div>'
            f'<div class="amt {"plus" if t["type"] == "Deposit" else "minus"}">'
            f'{"+" if t["type"] == "Deposit" else "-"}{CURRENCY}{t["amount"]:,}</div></div>'
            for t in tx
        )
    st.markdown(f'<div class="rows">{body}</div>', unsafe_allow_html=True)


# ----------------------------------------------------------------------------
# Signed-out view
# ----------------------------------------------------------------------------
def signed_out_view():
    st.markdown(
        """
        <div class="hero">
            <div class="logo">🏦</div>
            <h1>Simple Bank</h1>
            <p>Account kholo, paise jama karo, nikalo. Sab kuch ek jagah.</p>
            <div class="pills">
                <span class="pill">⚡ Instant account</span>
                <span class="pill">💸 Deposit &amp; withdraw</span>
                <span class="pill">🔒 PIN protected</span>
            </div>
        </div>
        <div class="demo-note">Demo app: real details mat daalna, koi bhi fake PIN use karo.</div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div class="bank-card float">
            <div class="top"><span class="brand">SIMPLE BANK</span><div class="chip"></div></div>
            <div class="label">Available balance</div>
            <div class="amount">₹12,345</div>
            <div class="bottom">
                <div><span class="small">ACCOUNT NO.</span><span class="mono">482aB#</span></div>
                <div style="text-align:right"><span class="small">HOLDER</span>YOUR NAME</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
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
        initial = html.escape(user["name"][:1].upper())
        first = html.escape(user["name"].split()[0])
        st.markdown(
            f'<div class="side-user"><div class="avatar">{initial}</div>'
            f'<div><div class="n">Hi, {first} 👋</div><div class="s">Welcome back</div></div></div>',
            unsafe_allow_html=True,
        )
        icons = {
            "Overview": "🏠 Overview", "Deposit": "➕ Deposit", "Withdraw": "➖ Withdraw",
            "My details": "👤 My details", "Update details": "✏️ Update details",
            "Close account": "🗑️ Close account",
        }
        page = st.radio("Menu", list(icons), format_func=icons.get, label_visibility="collapsed")
        st.divider()
        if st.button("Log out"):
            st.session_state.pop("account", None)
            st.rerun()

    acc = user["accountNo."]

    if page == "Overview":
        st.title("Overview")
        balance_card(user)
        tiles([("Name", user["name"]), ("Email", user["email"] or "-"), ("Contact", user["phone"])])
        st.markdown("#### Recent activity")
        activity(user)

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
        detail_rows([
            ("Name", user["name"]), ("Age", user["age"]), ("Contact number", user["phone"]),
            ("Email", user["email"]), ("Account number", user["accountNo."]),
            ("Balance", f"{CURRENCY}{user['balance']:,}"),
        ])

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