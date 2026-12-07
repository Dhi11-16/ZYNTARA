import streamlit as st
import folium
from streamlit_folium import st_folium
from database.db import init_db, create_report, get_reports
from services.nearby_places import search_nearby
from services.notification import notify_official
from services.voice import speak_text
from config import DEFAULT_LAT, DEFAULT_LON, APP_NAME

st.set_page_config(page_title=APP_NAME, page_icon="🏙️", layout="wide")
init_db()

st.markdown("""
<style>
.block-container {padding-top: 1.2rem;}
.hero {padding: 22px; border-radius: 16px; color: white;
background: linear-gradient(115deg,#102a43,#176b87);}
div[data-testid="stMetric"] {background:#f1f5f9;padding:12px;border-radius:12px;}
</style>
""", unsafe_allow_html=True)

if "features" not in st.session_state:
    st.session_state.features = {
        "Vehicle assistance": True, "Emergency services": True,
        "Food and stay": True, "Civic issue reporting": True, "Voice support": True
    }
if "latitude" not in st.session_state:
    st.session_state.latitude = DEFAULT_LAT
    st.session_state.longitude = DEFAULT_LON

st.markdown(f'<div class="hero"><h1>🏙️ {APP_NAME}</h1><p>Smart assistance for safer and better-connected cities.</p></div>', unsafe_allow_html=True)

with st.sidebar:
    st.header("⚙️ Settings")
    st.caption("Turn features on or off whenever you want.")
    for feature, enabled in list(st.session_state.features.items()):
        st.session_state.features[feature] = st.toggle(feature, value=enabled)
    st.divider()
    st.subheader("Location")
    st.session_state.latitude = st.number_input("Latitude", value=float(st.session_state.latitude), format="%.6f")
    st.session_state.longitude = st.number_input("Longitude", value=float(st.session_state.longitude), format="%.6f")
    st.caption("Default map location is Puducherry. Enter your current coordinates to update it.")

lat, lon = st.session_state.latitude, st.session_state.longitude
tabs = st.tabs(["🗺️ Map", "🚗 Vehicle Help", "🚨 Emergency", "🍽️ Food & Stay", "📢 Report Issue", "🛡️ Admin"])

def show_places(places):
    if not places:
        st.info("No places found. Try again later or change your location.")
        return
    for place in places:
        with st.container(border=True):
            st.markdown(f"**{place['name']}** · {place['category'].replace('_',' ').title()}")
            st.write(place.get("address") or "Address not available in map data.")
            st.write("Contact: " + (place.get("phone") or "Not listed"))
            st.link_button("Get directions", f"https://www.google.com/maps/dir/?api=1&destination={place['lat']},{place['lon']}")

with tabs[0]:
    st.subheader("Nearby services map")
    service = st.selectbox("Choose a service", ["All", "Mechanics", "Hospitals", "Police", "Restaurants", "Hotels"])
    service_map = {
        "All": ["mechanic", "hospital", "police", "restaurant", "hotel"],
        "Mechanics": ["mechanic"], "Hospitals": ["hospital"], "Police": ["police"],
        "Restaurants": ["restaurant"], "Hotels": ["hotel"]
    }
    if st.button("Search nearby places"):
        st.session_state.map_places = search_nearby(lat, lon, service_map[service])
    places = st.session_state.get("map_places", [])
    map_view = folium.Map(location=[lat, lon], zoom_start=13)
    folium.Marker([lat, lon], tooltip="Selected location",
                  icon=folium.Icon(color="blue", icon="user", prefix="fa")).add_to(map_view)
    for p in places:
        folium.Marker([p["lat"], p["lon"]], tooltip=p["name"],
                      popup=f"{p['name']}<br>{p['category']}").add_to(map_view)
    st_folium(map_view, height=470, use_container_width=True)
    st.caption("Map data: OpenStreetMap contributors.")
    show_places(places)

with tabs[1]:
    if st.session_state.features["Vehicle assistance"]:
        st.subheader("Vehicle breakdown assistance")
        problem = st.selectbox("Select your vehicle problem", [
            "Engine not starting", "Flat tyre / puncture", "Battery problem",
            "Fuel empty", "Brake problem", "Accident / damage", "Other"
        ])
        description = st.text_area("Explain what happened", placeholder="Describe your problem in your own words…")
        urgency = st.radio("Urgency", ["Normal", "Urgent", "Immediate danger"], horizontal=True)
        if st.button("Find nearby mechanics"):
            st.session_state.mechanics = search_nearby(lat, lon, ["mechanic"])
        show_places(st.session_state.get("mechanics", []))
        if st.button("Submit vehicle assistance request"):
            if not description.strip():
                st.warning("Please describe the vehicle problem.")
            else:
                report_id = create_report("Vehicle assistance", problem, description, urgency, lat, lon)
                st.success(f"Request saved. Reference: SC-{report_id:05d}")
    else:
        st.info("Vehicle assistance is switched off in Settings.")

with tabs[2]:
    if st.session_state.features["Emergency services"]:
        st.subheader("Emergency support")
        st.error("India emergency helpline: 112")
        st.write("For immediate danger, call 112 directly. This app does not replace emergency services.")
        emergency_type = st.radio("Find nearby", ["Hospitals", "Police stations"], horizontal=True)
        if st.button("Find emergency services"):
            categories = ["hospital"] if emergency_type == "Hospitals" else ["police"]
            st.session_state.emergency_places = search_nearby(lat, lon, categories)
        show_places(st.session_state.get("emergency_places", []))
    else:
        st.info("Emergency services is switched off in Settings.")

with tabs[3]:
    if st.session_state.features["Food and stay"]:
        st.subheader("Food and accommodation")
        choice = st.radio("Find", ["Restaurants", "Hotels / stays"], horizontal=True)
        if st.button("Search food and stay"):
            category = ["restaurant"] if choice == "Restaurants" else ["hotel"]
            st.session_state.food_places = search_nearby(lat, lon, category)
        show_places(st.session_state.get("food_places", []))
    else:
        st.info("Food and stay is switched off in Settings.")

with tabs[4]:
    if st.session_state.features["Civic issue reporting"]:
        st.subheader("Report a city problem")
        category = st.selectbox("Issue type", [
            "Road damage", "Street light", "Water / drainage", "Traffic problem",
            "Public safety", "Garbage", "Other"
        ])
        details = st.text_area("Tell us what happened", placeholder="Describe the situation and location…")
        severity = st.select_slider("Severity", options=["Low", "Medium", "High", "Critical"])
        official_email = st.text_input("Verified official email (optional)")
        if st.button("Submit report"):
            if not details.strip():
                st.warning("Please enter the issue details.")
            else:
                report_id = create_report("Civic issue", category, details, severity, lat, lon)
                sent = notify_official(official_email, report_id, category, details, severity, lat, lon) if official_email else False
                st.success(f"Report saved. Reference: SC-{report_id:05d}")
                if sent:
                    st.success("Notification email sent.")
                elif official_email:
                    st.warning("Report saved, but email could not be sent. Check SMTP settings.")
                else:
                    st.info("Report is saved in the app database. No official has been contacted yet.")
    else:
        st.info("Civic issue reporting is switched off in Settings.")

with tabs[5]:
    st.subheader("Admin report dashboard")
    st.caption("Prototype dashboard. Add secure login and role-based access before public deployment.")
    reports = get_reports()
    st.metric("Total reports", len(reports))
    if reports:
        for report in reports:
            with st.container(border=True):
                st.markdown(f"**SC-{report['id']:05d} · {report['report_type']} · {report['category']}**")
                st.write(f"Status: {report['status']} | Severity: {report['severity']}")
                st.write(report["description"])
                st.caption(f"Location: {report['latitude']:.5f}, {report['longitude']:.5f} · {report['created_at']}")
    else:
        st.info("No reports submitted yet.")

if st.session_state.features["Voice support"]:
    with st.expander("🔊 Voice support"):
        voice_text = st.text_input("Enter a message to read aloud")
        if st.button("Speak"):
            if voice_text.strip():
                speak_text(voice_text)
            else:
                st.warning("Enter some text first.")
