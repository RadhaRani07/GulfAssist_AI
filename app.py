
import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3
import re
import io
from datetime import datetime, timedelta
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

# =====================================================
# 1. APPLICATION CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="GulfAssist AI | UAE",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

DB_PATH = "data/gulfassist.db"
analyzer = SentimentIntensityAnalyzer()

# =====================================================
# 2. PREMIUM UI DESIGN
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');

.stApp {
    background: #0A1020;
    color: #E8EDF5;
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stSidebar"] {
    background: #111B2D;
    border-right: 1px solid #26364C;
}

[data-testid="stSidebar"] * {
    color: #E8EDF5;
}

h1, h2, h3 {
    font-family: 'Playfair Display', serif !important;
    color: #E9C47A !important;
}

p, label, span {
    color: #D5DDEA;
}

div[data-testid="stMetric"] {
    background: #152238;
    border: 1px solid #293B54;
    padding: 18px;
    border-radius: 12px;
}

div[data-testid="stMetricValue"] {
    color: #F2CA80;
}

.stButton button, .stDownloadButton button {
    background: #C5A467;
    color: #101827;
    border: none;
    border-radius: 8px;
    font-weight: 700;
}

.stButton button:hover, .stDownloadButton button:hover {
    background: #E5C58B;
    color: #101827;
}

div[data-testid="stForm"] {
    background: #111D30;
    border: 1px solid #293B54;
    border-radius: 12px;
    padding: 20px;
}

[data-testid="stDataFrame"] {
    border: 1px solid #293B54;
    border-radius: 10px;
}

hr {
    border-color: #293B54;
}

.small-muted {
    color: #94A5BB;
    font-size: 13px;
}

.brand {
    font-size: 27px;
    font-weight: 700;
    color: #E9C47A;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# 3. DATABASE CONNECTION
# =====================================================

import os
os.makedirs("data", exist_ok=True)


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_database():

    with get_connection() as conn:

        conn.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticket_id TEXT UNIQUE,
            customer TEXT NOT NULL,
            email TEXT,
            location TEXT,
            subject TEXT,
            message TEXT NOT NULL,
            category TEXT,
            sentiment TEXT,
            priority TEXT,
            status TEXT DEFAULT 'Open',
            created_at TEXT,
            updated_at TEXT
        )
        """)

        conn.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE,
            location TEXT,
            created_at TEXT
        )
        """)

        conn.commit()


initialize_database()


# =====================================================
# 4. AI SENTIMENT ANALYSIS
# =====================================================

def analyze_sentiment(message):

    text = str(message).lower()

    positive_arabic = [
        "شكرا", "ممتاز", "رائع", "جيد", "سعيد"
    ]

    negative_arabic = [
        "سيء", "مشكلة", "غاضب", "متأخر",
        "احتيال", "استرداد"
    ]

    negative_keywords = [
        "disappointed", "angry", "frustrated",
        "delayed", "delay", "not received",
        "not working", "poor service", "bad",
        "terrible", "complaint", "unhappy",
        "nobody helped", "no response",
        "not satisfied", "failed", "problem",
        "issue", "urgent", "refund"
    ]

    positive_keywords = [
        "thank you", "thanks", "excellent",
        "great service", "very happy",
        "satisfied", "appreciate",
        "wonderful", "good service"
    ]

    # Arabic sentiment checks
    if any(word in text for word in negative_arabic):
        return "Negative"

    if any(word in text for word in positive_arabic):
        return "Positive"

    # English sentiment checks
    if any(word in text for word in negative_keywords):
        return "Negative"

    if any(word in text for word in positive_keywords):
        return "Positive"

    # VADER sentiment analysis
    score = analyzer.polarity_scores(text)["compound"]

    if score >= 0.05:
        return "Positive"

    if score <= -0.05:
        return "Negative"

    return "Neutral"



# =====================================================
# 5. AUTOMATIC PRIORITY DETECTION
# =====================================================

def detect_priority(message):

    text = str(message).lower()

    critical_words = [
        "urgent", "emergency", "immediately",
        "critical", "fraud", "scam",
        "security breach", "account hacked",
        "not working", "very angry",
        "chargeback", "data leak",
        "عاجل", "احتيال"
    ]

    high_words = [
        "complaint", "disappointed",
        "problem", "delay", "failed",
        "cancel", "refund", "broken",
        "مشكلة", "متأخر"
    ]

    if any(word in text for word in critical_words):
        return "Critical"

    if any(word in text for word in high_words):
        return "High"

    return "Normal"


# =====================================================
# 6. SMART TICKET CLASSIFICATION
# =====================================================

def classify_ticket(message):

    text = str(message).lower()

    categories = {
        "Payment": [
            "payment", "money", "refund",
            "aed", "card", "invoice", "billing",
            "دفع", "استرداد"
        ],

        "Delivery": [
            "delivery", "shipping",
            "package", "order", "late",
            "توصيل"
        ],

        "Technical": [
            "error", "bug", "website",
            "app", "login", "technical",
            "crash", "password"
        ],

        "Booking": [
            "booking", "reservation",
            "appointment", "hotel",
            "حجز"
        ],

        "Customer Service": [
            "support", "service",
            "staff", "help", "agent"
        ],

        "Account": [
            "account", "profile",
            "registration", "verification"
        ]
    }

    for category, keywords in categories.items():

        if any(word in text for word in keywords):
            return category

    return "General"


# =====================================================
# 7. AI REPLY SUGGESTIONS
# =====================================================

import re

def generate_reply(customer, category, sentiment, priority, message):

    customer = str(customer).strip() or "Valued Customer"
    text = str(message).lower()

    greeting = f"Dear {customer},"

    # Extract waiting duration, e.g. "10 days"
    days_match = re.search(
        r"\b(\d+)\s*(?:business\s+)?days?\b",
        text
    )

    waiting_period = (
        f"{days_match.group(1)} days"
        if days_match else None
    )

    # Detect previous contact attempts
    previous_contact = any(
        phrase in text
        for phrase in [
            "contacted support",
            "contacted customer support",
            "contacted our support",
            "contacted the support team",
            "reached out to support",
            "called support",
            "emailed support"
        ]
    )

    repeated_contact = any(
        phrase in text
        for phrase in [
            "twice",
            "two times",
            "multiple times",
            "several times",
            "again"
        ]
    )

    # Contextual refund response
    if category == "Payment" and any(
        word in text
        for word in ["refund", "reimbursement", "money back"]
    ):

        body = "We sincerely apologize for the delay in processing your refund."

        if waiting_period:
            body += (
                f" We understand that you have been waiting for "
                f"{waiting_period}."
            )

        if previous_contact or repeated_contact:
            body += (
                " We also understand that you have already contacted "
                "our support team and have not yet received a resolution."
            )

        body += (
            " Your concern has been marked as "
            f"{priority.lower()} priority and will be escalated "
            "to our billing team for urgent review."
        )

    elif category == "Payment":

        body = (
            "We apologize for the inconvenience caused by your payment issue. "
            "Our billing team will review the transaction and assist you "
            "with the next steps."
        )

    elif category == "Delivery":

        body = (
            "We apologize for the inconvenience with your delivery. "
            "Our team will review the delivery status and work towards "
            "resolving the issue as soon as possible."
        )

    elif category == "Technical":

        body = (
            "We are sorry for the technical issue you experienced. "
            "Our technical support team will investigate the problem "
            "and work towards a resolution."
        )

    elif category == "Booking":

        body = (
            "We apologize for the inconvenience regarding your booking. "
            "Our reservations team will review your request and assist you."
        )

    elif priority == "Critical":

        body = (
            "We sincerely apologize for the inconvenience. "
            "Your concern has been marked as critical and will be "
            "escalated to our support team for immediate attention."
        )

    elif sentiment == "Negative":

        body = (
            "We are sorry that your experience did not meet your expectations. "
            "We take your feedback seriously and will work towards "
            "resolving your concern."
        )

    else:

        body = (
            "Thank you for contacting our team. "
            "We appreciate your message and are happy to assist you."
        )

    return (
        f"{greeting}\n\n"
        f"{body}\n\n"
        "Thank you for your patience and for choosing our services.\n"
        "Customer Experience Team\n"
        "GulfAssist AI | UAE"
    )


# =====================================================
# 8. DATABASE OPERATIONS
# =====================================================

def get_tickets():

    with get_connection() as conn:

        return pd.read_sql_query(
            "SELECT * FROM tickets ORDER BY id DESC",
            conn
        )


def add_ticket(customer, email, location, subject, message):

    now = datetime.now().isoformat(timespec="seconds")

    category = classify_ticket(message)
    sentiment = analyze_sentiment(message)
    priority = detect_priority(message)

    with get_connection() as conn:

        cursor = conn.execute("""
        INSERT INTO tickets (
            ticket_id, customer, email, location,
            subject, message, category, sentiment,
            priority, status, created_at, updated_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            "TEMP",
            customer,
            email,
            location,
            subject,
            message,
            category,
            sentiment,
            priority,
            "Open",
            now,
            now
        ))

        ticket_id = f"GA-{cursor.lastrowid:04d}"

        conn.execute(
            "UPDATE tickets SET ticket_id=? WHERE id=?",
            (ticket_id, cursor.lastrowid)
        )

        if email:

            conn.execute("""
            INSERT OR IGNORE INTO customers
            (name, email, location, created_at)
            VALUES (?, ?, ?, ?)
            """, (customer, email, location, now))

        conn.commit()


def update_ticket_status(ticket_id, status):

    with get_connection() as conn:

        conn.execute("""
        UPDATE tickets
        SET status=?, updated_at=?
        WHERE ticket_id=?
        """, (
            status,
            datetime.now().isoformat(timespec="seconds"),
            ticket_id
        ))

        conn.commit()


def delete_ticket(ticket_id):

    with get_connection() as conn:

        conn.execute(
            "DELETE FROM tickets WHERE ticket_id=?",
            (ticket_id,)
        )

        conn.commit()


# =====================================================
# 9. DEMO DATA
# =====================================================

def insert_demo_data():

    with get_connection() as conn:

        count = conn.execute(
            "SELECT COUNT(*) FROM tickets"
        ).fetchone()[0]

        if count > 0:
            return

        demo = [
            (
                "Ali Hassan", "ali@example.com", "Dubai",
                "Payment Refund",
                "My payment failed and money was deducted. Please refund immediately."
            ),
            (
                "Sarah Khan", "sarah@example.com", "Abu Dhabi",
                "Excellent Service",
                "Excellent service. The team was very helpful."
            ),
            (
                "Ahmed Omar", "ahmed@example.com", "Sharjah",
                "Delivery Delay",
                "My delivery is delayed and I am very disappointed."
            ),
            (
                "Fatima Noor", "fatima@example.com", "Dubai",
                "Application Error",
                "The mobile application is showing a technical error."
            ),
            (
                "John Smith", "john@example.com", "Ajman",
                "Hotel Booking",
                "I need help with my hotel booking."
            ),
            (
                "Mariam Ali", "mariam@example.com", "Dubai",
                "Customer Feedback",
                "شكرا، الخدمة ممتازة"
            ),
            (
                "Omar Khalid", "omar@example.com", "Abu Dhabi",
                "Account Issue",
                "This is urgent. My account is not working."
            ),
            (
                "Aisha Rahman", "aisha@example.com", "Sharjah",
                "Customer Support",
                "The customer support was good."
            )
        ]

        now = datetime.now()

        for i, item in enumerate(demo):

            customer, email, location, subject, message = item

            category = classify_ticket(message)
            sentiment = analyze_sentiment(message)
            priority = detect_priority(message)

            created = (
                now - timedelta(hours=(i + 1) * 3)
            ).isoformat(timespec="seconds")

            cursor = conn.execute("""
            INSERT INTO tickets (
                ticket_id, customer, email, location,
                subject, message, category, sentiment,
                priority, status, created_at, updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                "TEMP", customer, email, location,
                subject, message, category, sentiment,
                priority,
                ["Open", "Resolved", "In Progress"][i % 3],
                created, created
            ))

            conn.execute(
                "UPDATE tickets SET ticket_id=? WHERE id=?",
                (f"GA-{cursor.lastrowid:04d}", cursor.lastrowid)
            )

            conn.execute("""
            INSERT OR IGNORE INTO customers
            (name, email, location, created_at)
            VALUES (?, ?, ?, ?)
            """, (customer, email, location, created))

        conn.commit()


insert_demo_data()


# =====================================================
# 10. SLA MONITORING
# =====================================================


def calculate_sla(row):

    if row["status"] == "Resolved":
        return "Resolved"

    try:
        created = pd.to_datetime(row["created_at"])
        hours = (
            datetime.now() - created.to_pydatetime()
        ).total_seconds() / 3600

        if row["priority"] == "Critical":
            limit = 1
        elif row["priority"] == "High":
            limit = 4
        else:
            limit = 24

        if hours > limit:
            return "Breached"

        return "Within SLA"

    except (ValueError, TypeError):
        return "Unknown"

# =====================================================
# 11. SIDEBAR NAVIGATION
# =====================================================

st.sidebar.markdown(
    "<div class='brand'>🌍 GulfAssist AI</div>",
    unsafe_allow_html=True
)

st.sidebar.markdown(
    "<p class='small-muted'>CUSTOMER EXPERIENCE PLATFORM</p>",
    unsafe_allow_html=True
)

st.sidebar.divider()

page = st.sidebar.radio(
    "MAIN MENU",
    [
        "Executive Dashboard",
        "Customer Tickets",
        "Create New Ticket",
        "AI Message Analyzer",
        "Customer Directory",
        "SLA Monitoring",
        "Reports & Analytics",
        "Settings"
    ]
)

st.sidebar.divider()

st.sidebar.markdown("**UAE EDITION**")
st.sidebar.caption("Dubai | Abu Dhabi | Sharjah | Ajman")
st.sidebar.caption("Powered by Python & NLP")


# =====================================================
# 12. LOAD DATA
# =====================================================

df = get_tickets()

if not df.empty:

    df["SLA"] = df.apply(calculate_sla, axis=1)

    df["created_at"] = pd.to_datetime(
        df["created_at"], errors="coerce"
    )


# =====================================================
# 13. COMMON CHART SETTINGS
# =====================================================

def style_chart(fig):

    fig.update_layout(
        paper_bgcolor="#111B2D",
        plot_bgcolor="#111B2D",
        font_color="#E8EDF5",
        margin=dict(l=20, r=20, t=50, b=20),
        legend_title_text=""
    )

    return fig


# =====================================================
# 14. EXECUTIVE DASHBOARD
# =====================================================

if page == "Executive Dashboard":

    st.title("Executive Dashboard")

    st.caption(
        "Customer Experience Intelligence | UAE Business Overview"
    )

    total = len(df)

    open_count = (
        len(df[df["status"] == "Open"])
        if total else 0
    )

    critical_count = (
        len(df[df["priority"] == "Critical"])
        if total else 0
    )

    resolved_count = (
        len(df[df["status"] == "Resolved"])
        if total else 0
    )

    negative_count = (
        len(df[df["sentiment"] == "Negative"])
        if total else 0
    )

    c1, c2, c3, c4, c5 = st.columns(5)

    c1.metric("Total Tickets", total)
    c2.metric("Open Tickets", open_count)
    c3.metric("Critical", critical_count)
    c4.metric("Resolved", resolved_count)
    c5.metric("Negative Feedback", negative_count)

    st.divider()

    if total:

        left, right = st.columns(2)

        with left:

            st.subheader("Customer Sentiment")

            sentiment = df["sentiment"].value_counts()

            fig = px.pie(
                values=sentiment.values,
                names=sentiment.index,
                hole=0.6
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )

        with right:

            st.subheader("Ticket Priority")

            priority = (
                df["priority"]
                .value_counts()
                .reindex(
                    ["Critical", "High", "Normal"],
                    fill_value=0
                )
            )

            fig = px.bar(
                x=priority.index,
                y=priority.values,
                labels={"x": "Priority", "y": "Tickets"}
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )

        left, right = st.columns(2)

        with left:

            st.subheader("UAE Customer Locations")

            locations = df["location"].value_counts()

            fig = px.bar(
                x=locations.index,
                y=locations.values,
                labels={"x": "Location", "y": "Customers"}
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )

        with right:

            st.subheader("Ticket Categories")

            categories = df["category"].value_counts()

            fig = px.pie(
                values=categories.values,
                names=categories.index,
                hole=0.4
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )

        st.subheader("Recent Customer Tickets")

        st.dataframe(
            df[
                [
                    "ticket_id", "customer", "location",
                    "category", "priority", "sentiment", "status"
                ]
            ].head(8),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No tickets available. Create your first ticket.")



# =====================================================
# 15. CUSTOMER TICKET MANAGEMENT
# =====================================================

elif page == "Customer Tickets":

    st.title("Customer Ticket Management")

    # Persistent success notification
    if st.session_state.get("ticket_status_success"):

        st.success(
            st.session_state["ticket_status_success"],
            icon="✅"
        )

        if st.button(
            "Dismiss Notification",
            key="dismiss_ticket_status"
        ):
            del st.session_state["ticket_status_success"]
            st.rerun()

    if not df.empty:

        search = st.text_input(
            "🔍 Search tickets, customers or messages"
        )

        f1, f2, f3, f4 = st.columns(4)

        status_filter = f1.selectbox(
            "Status",
            ["All", "Open", "In Progress", "Resolved"]
        )

        priority_filter = f2.selectbox(
            "Priority",
            ["All", "Critical", "High", "Normal"]
        )

        sentiment_filter = f3.selectbox(
            "Sentiment",
            ["All", "Positive", "Negative", "Neutral"]
        )

        category_filter = f4.selectbox(
            "Category",
            ["All"] + sorted(df["category"].unique().tolist())
        )

        filtered = df.copy()

        if status_filter != "All":
            filtered = filtered[
                filtered["status"] == status_filter
            ]

        if priority_filter != "All":
            filtered = filtered[
                filtered["priority"] == priority_filter
            ]

        if sentiment_filter != "All":
            filtered = filtered[
                filtered["sentiment"] == sentiment_filter
            ]

        if category_filter != "All":
            filtered = filtered[
                filtered["category"] == category_filter
            ]

        if search.strip():
            filtered = filtered[
                filtered.astype(str).apply(
                    lambda column: column.str.contains(
                        search,
                        case=False,
                        na=False
                    )
                ).any(axis=1)
            ]

        st.caption(f"{len(filtered)} tickets found")

        st.dataframe(
            filtered[
                [
                    "ticket_id", "customer", "email",
                    "location", "category", "priority",
                    "sentiment", "status", "SLA"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        st.subheader("Update or Delete Ticket")

        ticket_ids = df["ticket_id"].tolist()

        selected = st.selectbox(
            "Select Ticket",
            ticket_ids
        )

        ticket = df[df["ticket_id"] == selected].iloc[0]

        st.info(
            f"Customer: {ticket['customer']} | "
            f"Message: {ticket['message']}"
        )

        u1, u2 = st.columns(2)

        with u1:

            new_status = st.selectbox(
                "Update Status",
                ["Open", "In Progress", "Resolved"],
                index=[
                    "Open", "In Progress", "Resolved"
                ].index(ticket["status"])
            )

            if st.button(
                "Save Status",
                use_container_width=True
            ):

                update_ticket_status(selected, new_status)

                st.session_state["ticket_status_success"] = (
                    f"Ticket {selected} successfully updated "
                    f"to {new_status}."
                )

                st.rerun()

        with u2:

            st.write("Delete this ticket")

            if st.button(
                "Delete Selected Ticket",
                use_container_width=True
            ):

                delete_ticket(selected)

                st.session_state.pop(
                    "ticket_status_success",
                    None
                )

                st.success("Ticket deleted successfully.")
                st.rerun()

    else:

        st.info("No tickets available.")



# =====================================================
# 16. CREATE NEW TICKET
# =====================================================

elif page == "Create New Ticket":

    st.title("Create Customer Ticket")

    st.caption(
        "Add customer details and automatically analyze their message."
    )

    # Persistent success notification
    if st.session_state.get("ticket_create_success"):

        st.success(
            st.session_state["ticket_create_success"],
            icon="✅"
        )

        if st.button(
            "Dismiss Notification",
            key="dismiss_ticket_create"
        ):
            del st.session_state["ticket_create_success"]
            st.rerun()

    with st.form("create_ticket_form"):

        c1, c2 = st.columns(2)

        with c1:

            customer = st.text_input("Customer Name *")

            email = st.text_input("Email Address")

            location = st.selectbox(
                "UAE Location",
                [
                    "Dubai", "Abu Dhabi", "Sharjah",
                    "Ajman", "Ras Al Khaimah",
                    "Fujairah", "Umm Al Quwain", "Other"
                ]
            )

        with c2:

            subject = st.text_input("Ticket Subject *")

            st.markdown(
                "**Supported message languages:** "
                "English and selected Arabic keywords"
            )

        message = st.text_area(
            "Customer Message *",
            height=150,
            placeholder="Enter the customer's complaint or message..."
        )

        submit = st.form_submit_button(
            "Create & Analyze Ticket",
            use_container_width=True
        )

        if submit:

            if customer.strip() and subject.strip() and message.strip():

                add_ticket(
                    customer.strip(),
                    email.strip(),
                    location,
                    subject.strip(),
                    message.strip()
                )

                st.session_state["ticket_create_success"] = (
                    "Ticket created successfully! "
                    "AI analysis has been completed."
                )

                st.rerun()

            else:

                st.error(
                    "Please fill all required fields."
                )



# =====================================================
# 17. AI MESSAGE ANALYZER
# =====================================================

elif page == "AI Message Analyzer":

    st.title("AI Customer Message Analyzer")

    st.caption(
        "Analyze sentiment, urgency, category and generate a suggested response."
    )

    customer_name = st.text_input(
        "Customer Name",
        value="Valued Customer"
    )

    message = st.text_area(
        "Enter Customer Message",
        height=180,
        placeholder="Example: My payment failed and I need an urgent refund."
    )

    if st.button(
        "Analyze with AI",
        use_container_width=True
    ):

        if message.strip():

            sentiment = analyze_sentiment(message)
            priority = detect_priority(message)
            category = classify_ticket(message)

            st.session_state.analysis = {
                "customer": customer_name,
                "message": message,
                "sentiment": sentiment,
                "priority": priority,
                "category": category
            }

        else:

            st.warning("Please enter a customer message.")

    if "analysis" in st.session_state:

        result = st.session_state.analysis

        st.divider()

        st.subheader("Analysis Results")

        a, b, c = st.columns(3)

        a.metric("Sentiment", result["sentiment"])
        b.metric("Priority", result["priority"])
        c.metric("Category", result["category"])

        if result["priority"] == "Critical":
            st.error("Critical issue: Immediate attention recommended.")

        elif result["priority"] == "High":
            st.warning("High priority: Review this ticket soon.")

        else:
            st.success("Normal priority.")

        st.subheader("Customer Message")
        st.info(result["message"])

        reply = generate_reply(
            result["customer"],
            result["category"],
            result["sentiment"],
            result["priority"],
            result["message"]
        )

        st.subheader("Suggested Customer Reply")
        
        st.text_area(
            "AI-generated reply suggestion",
            value=reply,
            height=250
        )
        
        st.caption(
            "Review and personalize the suggested response before sending."
        )


# =====================================================
# 18. CUSTOMER DIRECTORY
# =====================================================

elif page == "Customer Directory":

    st.title("Customer Directory")

    with get_connection() as conn:

        customers = pd.read_sql_query(
            "SELECT * FROM customers ORDER BY id DESC",
            conn
        )

    if not customers.empty:

        a, b, c = st.columns(3)

        a.metric("Total Customers", len(customers))

        b.metric(
            "UAE Locations",
            customers["location"].nunique()
        )

        c.metric(
            "Unique Emails",
            customers["email"].nunique()
        )

        search_customer = st.text_input(
            "Search Customer"
        )

        if search_customer.strip():

            customers = customers[
                customers.astype(str).apply(
                    lambda col: col.str.contains(
                        search_customer,
                        case=False,
                        na=False
                    )
                ).any(axis=1)
            ]

        st.dataframe(
            customers,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No customer records available.")


# =====================================================
# 19. SLA MONITORING
# =====================================================

elif page == "SLA Monitoring":

    st.title("SLA Monitoring Center")

    st.caption(
        "Internal demonstration targets: Critical 1h, High 4h, Normal 24h."
    )

    if not df.empty:

        breached = len(df[df["SLA"] == "Breached"])
        within = len(df[df["SLA"] == "Within SLA"])
        resolved = len(df[df["SLA"] == "Resolved"])

        a, b, c = st.columns(3)

        a.metric("Within SLA", within)
        b.metric("SLA Breached", breached)
        c.metric("Resolved", resolved)

        st.divider()

        st.subheader("SLA Ticket Overview")

        st.dataframe(
            df[
                [
                    "ticket_id", "customer", "priority",
                    "status", "created_at", "SLA"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No tickets available for SLA monitoring.")


# =====================================================
# 20. REPORTS & ANALYTICS
# =====================================================

elif page == "Reports & Analytics":

    st.title("Reports & Business Analytics")

    if not df.empty:

        st.subheader("Complete Ticket Dataset")

        export_df = df.copy()

        export_df["created_at"] = (
            export_df["created_at"].astype(str)
        )

        st.dataframe(
            export_df,
            use_container_width=True,
            hide_index=True
        )

        csv_data = export_df.to_csv(
            index=False
        ).encode("utf-8-sig")

        st.download_button(
            "📥 Download Complete CSV Report",
            data=csv_data,
            file_name="GulfAssist_UAE_Report.csv",
            mime="text/csv",
            use_container_width=True
        )

        st.divider()

        st.subheader("Upload External Customer Data")

        uploaded = st.file_uploader(
            "Upload CSV file",
            type=["csv"]
        )

        if uploaded:

            try:

                external_df = pd.read_csv(uploaded)

                st.write("Uploaded Dataset Preview")

                st.dataframe(
                    external_df.head(10),
                    use_container_width=True
                )

                if st.button("Analyze Uploaded Messages"):

                    message_column = next(
                        (
                            col for col in external_df.columns
                            if col.lower() in [
                                "message", "complaint",
                                "feedback", "customer_message"
                            ]
                        ),
                        None
                    )

                    if message_column:

                        external_df["AI Sentiment"] = (
                            external_df[message_column]
                            .fillna("")
                            .apply(analyze_sentiment)
                        )

                        external_df["AI Priority"] = (
                            external_df[message_column]
                            .fillna("")
                            .apply(detect_priority)
                        )

                        external_df["AI Category"] = (
                            external_df[message_column]
                            .fillna("")
                            .apply(classify_ticket)
                        )

                        st.success(
                            "External dataset analyzed successfully."
                        )

                        st.dataframe(
                            external_df,
                            use_container_width=True
                        )

                        st.download_button(
                            "Download Analyzed Dataset",
                            data=external_df.to_csv(
                                index=False
                            ).encode("utf-8-sig"),
                            file_name="GulfAssist_AI_Analysis.csv",
                            mime="text/csv"
                        )

                    else:

                        st.error(
                            "CSV must contain a message, complaint, "
                            "feedback or customer_message column."
                        )

            except Exception as error:

                st.error(f"Unable to process CSV: {error}")

    else:

        st.info("No data available.")


# =====================================================
# 21. SETTINGS
# =====================================================

elif page == "Settings":

    st.title("Application Settings")

    st.subheader("Platform Information")

    a, b = st.columns(2)

    with a:

        st.markdown("### GulfAssist AI")

        st.write("Version: 1.0.0")

        st.write("Region: United Arab Emirates")

        st.write("Currency: AED")

        st.write("Database: SQLite")

    with b:

        st.markdown("### AI Modules")

        st.write("Sentiment Analysis: VADER + Arabic keywords")

        st.write("Priority Detection: Keyword-based")

        st.write("Classification: Keyword-based")

        st.write("Reply Suggestions: Template-based")

    st.divider()

    st.subheader("Database Management")

    if st.button("Refresh Application Data"):

        st.cache_data.clear()
        st.success("Application data refreshed.")
        st.rerun()

    st.caption(
        "Demo SLA targets are configurable in the application code. "
        "This application is an MVP and does not send emails automatically."
    )


# =====================================================
# 22. FOOTER
# =====================================================

st.divider()

st.markdown(
    """
    <div style="text-align:center; padding:12px;">
        <span style="color:#E9C47A; font-weight:700;">
            🌍 GulfAssist AI
        </span>
        <br>
        <span style="color:#94A5BB; font-size:12px;">
            Intelligent Customer Experience Platform |
            Built for UAE Business Workflows
        </span>
    </div>
    """,
    unsafe_allow_html=True
)
