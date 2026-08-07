"""Phase 4: Google Calendar integration page."""

from datetime import date, timedelta
import streamlit as st

from src.calendar_service import CalendarService

st.title("📅 Calendar")
st.caption("Sync your FocusPath schedule with Google Calendar.")

calendar = CalendarService()

# Connection status
st.subheader("🔗 Google Calendar Connection", divider="blue")

col1, col2 = st.columns([2, 1])

with col1:
    if calendar.is_connected:
        st.success("✅ Connected to Google Calendar", icon=":material/check_circle:")
    else:
        st.warning("⚠️ Not connected to Google Calendar", icon=":material/warning:")

with col2:
    if st.button("Connect", use_container_width=True, disabled=calendar.is_connected, icon=":material/login:"):
        if calendar.authenticate():
            st.success("✅ Connected! Refresh the page.")
            st.rerun()
        else:
            st.error("Connection failed. Check credentials.json exists.", icon=":material/error:")

# Calendar selection
if calendar.is_connected:
    st.divider()
    st.subheader("📍 Your Calendars", divider="blue")

    calendars = calendar.list_calendars()

    if not calendars:
        st.info("No calendars found.", icon=":material/info:")
    else:
        for cal in calendars[:5]:
            with st.container(border=True):
                st.markdown(f"**{cal.get('summary', 'Untitled')}**")
                st.caption(cal.get('description', 'No description'))

                # Sync button
                if st.button(
                    "Sync upcoming tasks",
                    key=f"sync_{cal.get('id')}",
                    use_container_width=True,
                    icon=":material/sync:"
                ):
                    st.info("Task sync coming in next update", icon=":material/info:")

    # Upcoming events
    st.divider()
    st.subheader("📋 Upcoming Events", divider="blue")

    start = date.today()
    end = start + timedelta(days=14)

    if calendars:
        try:
            events = calendar.list_events(start, end)

            if not events:
                st.info("No events in the next 2 weeks.", icon=":material/event_busy:")
            else:
                for event in events[:10]:
                    with st.container(border=True):
                        st.markdown(f"### {event.get('summary', 'Untitled event')}")

                        start_time = event.get('start', {}).get('dateTime', '')
                        if start_time:
                            st.caption(f"📅 {start_time[:10]} at {start_time[11:16]}")

                        if event.get('description'):
                            st.markdown(event['description'])

        except Exception as e:
            st.error(f"Could not load events: {str(e)}", icon=":material/error:")

else:
    st.info(
        "Connect to Google Calendar to sync your FocusPath tasks and view upcoming events.",
        icon=":material/info:"
    )

st.divider()
st.caption("💡 **Setup Instructions:** Create a Google Cloud project, enable the Calendar API, "
           "download OAuth 2.0 credentials as credentials.json, and place it in the app root folder.")
