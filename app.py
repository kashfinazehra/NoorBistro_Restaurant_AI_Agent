
import os

import pandas as pd
import streamlit as st

from agent import RestaurantAgent, _read_csv
try:
    for key in ["GOOGLE_API_KEY", "GEMINI_MODEL", "STAFF_DASHBOARD_PASSWORD"]:
        if key in st.secrets:
            os.environ[key] = str(st.secrets[key])
except Exception:
    pass

st.set_page_config(
    page_title="Noor Bistro | Restaurant AI",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded",
)

agent = RestaurantAgent()
kb = agent.kb
brand = kb["restaurant"]

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');
html, body, [class*="css"] {font-family:'DM Sans',sans-serif;}
.stApp {background:#faf8f4;}
.hero {background:linear-gradient(120deg,#142b25,#244b3d);padding:34px 38px;border-radius:18px;color:#fff;margin-bottom:22px;}
.hero h1 {font-family:'Playfair Display',serif;font-size:42px;margin:0;color:#fff;}
.hero p {color:#e8eee9;font-size:16px;margin:8px 0 0;}
.eyebrow {color:#d7b77a;text-transform:uppercase;letter-spacing:3px;font-size:11px;font-weight:700;}
.card {background:white;border:1px solid #e9e4da;border-radius:14px;padding:18px 20px;margin-bottom:12px;}
.price {color:#946c2f;font-weight:700;}
div[data-testid="stMetric"] {background:white;border:1px solid #e9e4da;padding:14px;border-radius:12px;}
.stButton>button[kind="primary"] {background:#1e4437;border-color:#1e4437;}
.small-muted {color:#777;font-size:13px;}
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown(f"## 🍃 {brand['name']}")
    st.caption("YOUR TABLE. YOUR TASTE. OUR CARE.")
    page = st.radio(
        "NAVIGATION",
        [
            "Home & Menu",
            "AI Concierge",
            "Place Order",
            "Book a Table",
            "Track Order",
            "Register Complaint",
            "Staff Dashboard",
        ],
    )
    st.divider()
    st.caption(f"📍 {brand['address']}")
    st.caption(f"☎ {brand['phone']}")
    st.caption(
        f"🕒 {kb['opening_hours']['open']} – {kb['opening_hours']['close']}"
    )


if page == "Home & Menu":
    st.markdown(
        f"""<div class="hero">
        <div class="eyebrow">FRESH • LOCAL • MADE WITH CARE</div>
        <h1>{brand['name']}</h1>
        <p>{brand['tagline']}</p></div>""",
        unsafe_allow_html=True,
    )

    c1, c2, c3 = st.columns(3)
    c1.metric(
        "Opening Hours",
        f"{kb['opening_hours']['open']}–{kb['opening_hours']['close']}",
    )
    c2.metric("Delivery Areas", len(kb["delivery_areas"]))
    c3.metric("Table Options", len(kb["tables"]))

    st.subheader("A little something for every craving")
    categories = ["All"] + sorted(set(x["category"] for x in kb["menu"]))
    chosen = st.selectbox("Explore menu", categories)
    menu = [
        x for x in kb["menu"]
        if chosen == "All" or x["category"] == chosen
    ]

    cols = st.columns(2)
    for i, item in enumerate(menu):
        with cols[i % 2]:
            st.markdown(
                f"""<div class="card">
                <div style="display:flex;justify-content:space-between;gap:10px">
                <b>{item['name']}</b>
                <span class="price">PKR {item['price']:,}</span></div>
                <p class="small-muted">{item['description']}</p>
                <span class="small-muted">{item['category']} · {item['dietary']}</span>
                </div>""",
                unsafe_allow_html=True,
            )

    st.subheader("Visit or order")
    st.write(
        f"**Address:** {brand['address']}  \n"
        f"**Delivery areas:** {', '.join(kb['delivery_areas'])}  \n"
        f"**Days:** {kb['opening_hours']['days']}"
    )


elif page == "AI Concierge":
    st.markdown("## 💬 Noor — your restaurant concierge")
    st.caption(
        "Ask about menu, prices, opening hours, delivery areas, "
        "tables, orders or complaints."
    )

    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": (
                    f"Assalam-o-Alaikum! Welcome to {brand['name']}. "
                    "How can I help you today?"
                ),
            }
        ]

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    prompt = st.chat_input("Ask Noor anything…")
    if prompt:
        st.session_state.messages.append(
            {"role": "user", "content": prompt}
        )
        with st.spinner("Noor is thinking..."):
            answer = agent.chat(prompt)
        st.session_state.messages.append(
            {"role": "assistant", "content": answer}
        )
        st.rerun()


elif page == "Place Order":
    st.markdown("## 🛍️ Place your order")
    st.write("Choose your favourites and enter your delivery details.")

    with st.form("order_form"):
        name = st.text_input("Full name")
        email = st.text_input("Email address")
        address = st.text_input("Delivery address (include your area)")
        st.markdown("**Your items**")

        selections = []
        for item in kb["menu"]:
            a, b = st.columns([4, 1])
            a.write(f"{item['name']} — PKR {item['price']:,}")
            qty = b.number_input(
                f"Qty: {item['name']}",
                min_value=0,
                max_value=30,
                value=0,
                key=f"qty_{item['name']}",
                label_visibility="collapsed",
            )
            if qty:
                selections.append(
                    {"name": item["name"], "quantity": qty}
                )

        submitted = st.form_submit_button(
            "Confirm Order",
            type="primary",
            use_container_width=True,
        )

    if submitted:
        try:
            result = agent.create_order(name, email, address, selections)
            st.success("Your order has been received!")
            st.markdown(f"### Order ID: `{result['order_id']}`")
            st.write(
                f"**Total:** PKR {result['total']:,} · "
                f"**Status:** {result['status']}"
            )
            st.info(
                "Save your Order ID and use the same email address "
                "to track your order or register a complaint."
            )
        except Exception as e:
            st.error(str(e))


elif page == "Book a Table":
    st.markdown("## 🪑 Reserve your table")
    st.write("We assign a suitable table and prevent overlapping reservations.")

    with st.form("reservation_form"):
        name = st.text_input("Full name")
        email = st.text_input("Email address")
        booking_date = st.date_input(
            "Reservation date",
            min_value=pd.Timestamp.today().date(),
        )
        time_options = [
            f"{h:02d}:{m:02d}"
            for h in range(11, 23)
            for m in (0, 30)
        ]
        start_time = st.selectbox("Start time", time_options)
        party_size = st.number_input(
            "Number of guests",
            min_value=1,
            max_value=12,
            value=2,
        )
        submitted = st.form_submit_button(
            "Confirm Reservation",
            type="primary",
            use_container_width=True,
        )

    if submitted:
        try:
            result = agent.create_reservation(
                name, email, str(booking_date), start_time, party_size
            )
            st.success("Your table is confirmed!")
            st.markdown(
                f"### Reservation ID: `{result['reservation_id']}`"
            )
            st.write(
                f"**Date:** {result['date']} · "
                f"**Time:** {result['start_time']} · "
                f"**Table:** {result['table_no']} · "
                f"**Guests:** {result['party_size']}"
            )
        except Exception as e:
            st.error(str(e))


elif page == "Track Order":
    st.markdown("## 📦 Track your order")
    st.caption("For privacy, both your Order ID and order email are required.")

    with st.form("track_order_form"):
        oid = st.text_input("Order ID")
        email = st.text_input("Email address used for the order")
        submitted = st.form_submit_button("Find Order", type="primary")

    if submitted:
        try:
            order = agent.order_status(oid, email)
            st.success("Order found")
            st.write(f"**Order ID:** {order['order_id']}")
            st.write(f"**Status:** {order['status']}")
            st.write(f"**Total:** PKR {int(order['total']):,}")
            st.write(f"**Created:** {order['created_at']}")
        except Exception as e:
            st.error(str(e))


elif page == "Register Complaint":
    st.markdown("## 📝 We are listening")
    st.write("Enter the Order ID and the email used when placing the order.")

    with st.form("complaint_form"):
        oid = st.text_input("Order ID")
        email = st.text_input("Order email address")
        description = st.text_area("Tell us what went wrong")
        submitted = st.form_submit_button(
            "Submit Complaint",
            type="primary",
        )

    if submitted:
        try:
            result = agent.create_complaint(oid, email, description)
            st.success(
                f"Complaint registered. Your Complaint ID is "
                f"{result['complaint_id']}."
            )
        except Exception as e:
            st.error(str(e))


elif page == "Staff Dashboard":
    st.markdown("## 🔐 Staff dashboard")

    staff_password = os.getenv("STAFF_DASHBOARD_PASSWORD", "").strip()

    if not staff_password:
        st.warning(
            "Staff dashboard is locked. Set STAFF_DASHBOARD_PASSWORD "
            "in your .env file first."
        )

    else:
        if "staff_authenticated" not in st.session_state:
            st.session_state.staff_authenticated = False

        if not st.session_state.staff_authenticated:
            with st.form("staff_login_form"):
                entered_password = st.text_input(
                    "Staff password",
                    type="password",
                )
                login = st.form_submit_button(
                    "Login",
                    type="primary",
                )

            if login:
                if entered_password == staff_password:
                    st.session_state.staff_authenticated = True
                    st.rerun()
                else:
                    st.error("Incorrect password.")

        else:
            if st.button("Logout"):
                st.session_state.staff_authenticated = False
                st.rerun()

            st.caption("Authenticated staff view.")

            try:
                orders = pd.DataFrame(_read_csv("orders.csv"))
                reservations = pd.DataFrame(
                    _read_csv("reservations.csv")
                )
                complaints = pd.DataFrame(
                    _read_csv("complaints.csv")
                )

                a, b, c = st.columns(3)
                a.metric("Orders", len(orders))
                b.metric("Reservations", len(reservations))

                open_count = (
                    len(complaints[complaints["status"] == "Open"])
                    if not complaints.empty and "status" in complaints.columns
                    else 0
                )
                c.metric("Open complaints", open_count)

                t1, t2, t3 = st.tabs(
                    ["Orders", "Reservations", "Complaints"]
                )

                with t1:
                    st.dataframe(
                        orders,
                        use_container_width=True,
                        hide_index=True,
                    )
                    if not orders.empty:
                        st.download_button(
                            "Download orders CSV",
                            orders.to_csv(index=False),
                            "orders_export.csv",
                            "text/csv",
                        )

                with t2:
                    st.dataframe(
                        reservations,
                        use_container_width=True,
                        hide_index=True,
                    )

                with t3:
                    st.dataframe(
                        complaints,
                        use_container_width=True,
                        hide_index=True,
                    )

            except Exception as e:
                st.error(f"Could not load records: {e}")


st.divider()
st.caption(
    f"© {brand['name']} · Restaurant AI Agent · "
    "Built with Streamlit, Pydantic AI and Gemini"
)
