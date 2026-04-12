import streamlit as st
from datetime import datetime
from calendar_tools.calendar_api import create_event, get_calendar_service
from calendar_tools.conflict_detector import detect_conflict
from reminders.reminder_service import send_email_reminder
from calendar_tools.calendar_api import delete_event

st.title("📅 Smart Timetable Assistant AI (Track A)")

# 🔥 FORMAT FUNCTION
def format_datetime(dt_str):
    if "+" in dt_str:
        dt_str = dt_str.split("+")[0]
    dt = datetime.fromisoformat(dt_str)
    return dt.strftime("%d %b %Y | %I:%M %p")


# 🔥 GET EVENTS
def get_events():
    service = get_calendar_service()
    events_result = service.events().list(
        calendarId='primary',
        maxResults=10,
        singleEvents=True,
        orderBy='startTime'
    ).execute()

    return events_result.get('items', [])


# =========================
# 📌 CREATE EVENT SECTION
# =========================
st.header("Create Event")

title = st.text_input("Event Title")
start = st.text_input("Start Time (YYYY-MM-DDTHH:MM:SS)").strip()
end = st.text_input("End Time (YYYY-MM-DDTHH:MM:SS)").strip()

if st.button("Schedule Event", key="schedule_btn"):

    if title and start and end:

        try:
            events = get_events()

            conflict = detect_conflict(events, start, end)

            if conflict:
                st.error("⚠️ Conflict detected! Choose another time.")
            else:
                result = create_event(title, start, end)
                st.success(result)

        except Exception as e:
            st.error(f"❌ Error: {e}")

    else:
        st.warning("Please fill all fields")


# =========================
# 📅 SHOW EVENTS (ONLY 1 BUTTON)
# =========================
# =========================
# 📅 SHOW EVENTS (ONLY 1 BUTTON)
# =========================
st.header("📅 Upcoming Events")

if st.button("Show Events", key="show_events_btn"):

    events = get_events()

    if not events:
        st.write("No upcoming events found.")

    seen = set()

    for event in events:

        title = event.get('summary', 'No Title')

        start = event['start'].get('dateTime', event['start'].get('date'))
        end = event['end'].get('dateTime', event['end'].get('date'))

        key = (title, start)

        if key in seen:
            continue
        seen.add(key)

        start_fmt = format_datetime(start)
        end_fmt = format_datetime(end)

        st.markdown(f"""
        ### 📅 {title}
        🕒 {start_fmt} – {end_fmt}
        ---
        """)

        # ✅ DELETE BUTTON YAHI ANDAR HOGA
        event_id = event.get('id')

        if st.button(f"🗑️ Delete {title}", key=f"del_{event_id}"):
            try:
                result = delete_event(event_id)
                st.success(result)
                st.rerun()
            except Exception as e:
                st.error(f"Error: {e}")
# 📚 ASSIGNMENT TRACKER
# =========================
st.header("📚 Assignment Tracker")

# Session state to store assignments
if "assignments" not in st.session_state:
    st.session_state.assignments = []

# Input fields
task = st.text_input("Assignment Name")
deadline = st.text_input("Deadline (YYYY-MM-DDTHH:MM:SS)")

# Add button
if st.button("Add Assignment", key="add_assignment_btn"):

    if task and deadline:
        st.session_state.assignments.append({
            "task": task,
            "deadline": deadline
        })
        st.success("✅ Assignment Added")
    else:
        st.warning("Please enter all fields")


# Show assignments
st.subheader("📌 Your Assignments")

if not st.session_state.assignments:
    st.write("No assignments added yet.")

for a in st.session_state.assignments:
    st.write(f"📘 {a['task']}")
    st.write(f"🕒 {a['deadline']}")
    st.write("------")
    # =========================
# ⏰ REMINDER SYSTEM
# =========================

st.header("⏰ Reminders")

events = get_events()
assignments = st.session_state.assignments

now = datetime.now()

reminder_found = False

# 🔔 Event reminders
for event in events:
    title = event.get('summary', 'No Title')
    start = event['start'].get('dateTime', event['start'].get('date'))

    if "+" in start:
        start = start.split("+")[0]

    event_time = datetime.fromisoformat(start)

    if event_time.date() == now.date():
        st.warning(f"📅 Today: {title} at {event_time.strftime('%I:%M %p')}")
        reminder_found = True

# 🔔 Assignment reminders
for a in assignments:
    deadline = a['deadline']
    deadline_time = datetime.fromisoformat(deadline)

    if deadline_time.date() == now.date():
        st.warning(f"📚 Due Today: {a['task']}")
        reminder_found = True

if not reminder_found:
    st.success("✅ No urgent reminders")


# =========================
# 📧 EMAIL REMINDER
# =========================

# =========================
# 📧 EMAIL REMINDER
# =========================

st.header("📧 Send Email Reminder")

user_email = st.text_input("Enter Email to Send Reminder")

if st.button("Send Reminder", key="reminder_btn"):

    if user_email:

        # 🔥 Smart Dynamic Message
        message = f"""
Reminder 📅

Here are your upcoming tasks:
"""

        # 🔹 Get latest events
        events = get_events()

        # 🔹 Add events (max 3)
        for event in events[:3]:
            title = event.get('summary', 'No Title')

            start = event['start'].get('dateTime', event['start'].get('date'))

            if "+" in start:
                start = start.split("+")[0]

            dt = datetime.fromisoformat(start)
            formatted_time = dt.strftime("%d %b %Y | %I:%M %p")

            message += f"\n📌 {title} at {formatted_time}"

        # 🔹 Add assignments
        assignments = st.session_state.assignments

        for a in assignments:
            deadline = a['deadline']

            dt = datetime.fromisoformat(deadline)
            formatted_deadline = dt.strftime("%d %b %Y | %I:%M %p")

            message += f"\n📚 {a['task']} - {formatted_deadline}"

        # 🔹 Send email
        result = send_email_reminder(
            user_email,
            "Smart Timetable Reminder",
            message
        )

        st.success(result)

    else:
        st.warning("Please enter email")
# =========================
# 🤖 AI ASSISTANT
# =========================
st.header("AI Assistant")

query = st.text_input("Ask about your schedule")

if st.button("Ask", key="ask_btn"):

    events = get_events()

    if not events:
        st.write("No events found.")
    else:
        query_lower = query.lower()

        if "next event" in query_lower:
            next_event = events[0]
            st.write(f"📌 Next Event: {next_event.get('summary', 'No Title')}")

        elif "events" in query_lower:
            for event in events:
                st.write(f"📌 {event.get('summary', 'No Title')}")

        elif "free" in query_lower:
            st.write("🟢 You have free time after your scheduled events.")

        elif "past" in query_lower:
            st.write("⚠️ Past event filtering can be added in next version.")

        else:
            st.write("🤖 I can answer about next event, events, or free time.")