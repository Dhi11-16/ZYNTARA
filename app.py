import streamlit as st
import pandas as pd
import requests

# Your GitHub repository currently has db.py in the root folder.
# Therefore, import from db directly (not from database.db).
from db import init_db, create_report, get_reports


# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="ZYNTARA | Smart City AI",
    page_icon="🏙️",
    layout="wide"
)

# ---------------- STYLING ----------------

st.markdown(
    """
    <style>
    .stApp {
        background-color: #f7f8fc;
    }
    .stButton > button {
        width: 100%;
        border-radius: 10px;
        min-height: 42px;
        font-weight: 600;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# ---------------- DATABASE ----------------

try:
    init_db()
    database_ready = True
except Exception as error:
    database_ready = False
    st.error(f"Database initialization failed: {error}")


# ---------------- HEADER ----------------

st.title("🏙️ ZYNTARA")
st.subheader("Intelligence Beyond Boundaries")
st.write(
    "A citizen-focused platform that connects people with essential "
    "city services, location-based assistance and public issue reporting."
)

# ---------------- SIDEBAR ----------------

st.sidebar.title("ZYNTARA")
page = st.sidebar.radio(
    "Choose a service",
    [
        "Dashboard",
        "Live City Map",
        "Vehicle Assistance",
        "Emergency Support",
        "Nearby Services",
        "Report Public Issue",
        "AI Citizen Assistant",
        "Report History",
    ],
)

st.sidebar.divider()
st.sidebar.subheader("Location")

latitude = st.sidebar.number_input(
    "Latitude",
    value=11.7480,
    format="%.6f",
)
longitude = st.sidebar.number_input(
    "Longitude",
    value=79.7714,
    format="%.6f",
)

st.sidebar.caption(
    "Enter your coordinates manually. Automatic GPS tracking is not "
    "enabled in this prototype."
)


# ---------------- DATABASE HELPER ----------------

def save_report(report_type, category, description, severity):
    if not database_ready:
        st.error("Database is unavailable. Please check the app logs.")
        return

    try:
        create_report(
            report_type,
            category,
            description,
            severity,
            float(latitude),
            float(longitude),
        )
        st.success("Your report has been saved.")
    except Exception as error:
        st.error(f"Could not save report: {error}")


# ---------------- NEARBY PLACES ----------------

OVERPASS_TAGS = {
    "Mechanic": '"shop"="car_repair"',
    "Hospital": '"amenity"="hospital"',
    "Police Station": '"amenity"="police"',
    "Restaurant": '"amenity"="restaurant"',
    "Hotel": '"tourism"="hotel"',
}


def find_nearby_places(lat, lon, category):
    tag = OVERPASS_TAGS.get(category)
    if not tag:
        return []

    query = f"""
    [out:json][timeout:20];
    (
      node(around:5000,{lat},{lon})[{tag}];
      way(around:5000,{lat},{lon})[{tag}];
      relation(around:5000,{lat},{lon})[{tag}];
    );
    out center tags;
    """

    try:
        response = requests.post(
            "https://overpass-api.de/api/interpreter",
            data=query,
            timeout=25,
        )
        response.raise_for_status()
        elements = response.json().get("elements", [])

        places = []
        for item in elements:
            tags = item.get("tags", {})
            place_lat = item.get("lat")
            place_lon = item.get("lon")

            if place_lat is None or place_lon is None:
                center = item.get("center", {})
                place_lat = center.get("lat")
                place_lon = center.get("lon")

            if place_lat is None or place_lon is None:
                continue

            places.append(
                {
                    "Name": tags.get("name", "Name unavailable"),
                    "Phone": tags.get(
                        "phone",
                        tags.get("contact:phone", "Not listed"),
                    ),
                    "Address": tags.get(
                        "addr:full",
                        tags.get("addr:street", "Address unavailable"),
                    ),
                    "Latitude": float(place_lat),
                    "Longitude": float(place_lon),
                }
            )

        return places

    except requests.RequestException as error:
        st.error(f"Nearby search is temporarily unavailable: {error}")
        return []
    except (ValueError, KeyError) as error:
        st.error(f"Could not read nearby search results: {error}")
        return []


# ---------------- DASHBOARD ----------------

if page == "Dashboard":
    st.header("Welcome to ZYNTARA")

    col1, col2, col3 = st.columns(3)
    col1.metric("Platform", "Prototype")
    col2.metric("City services", "5 categories")
    col3.metric("Emergency number (India)", "112")

    st.markdown("### Services")
    cards = [
        ("🚗", "Vehicle breakdown assistance"),
        ("🏥", "Hospital locator"),
        ("👮", "Police station locator"),
        ("🍽️", "Restaurants and food"),
        ("🏨", "Hotels and accommodation"),
        ("📢", "Public issue reporting"),
    ]

    columns = st.columns(3)
    for index, (emoji, label) in enumerate(cards):
        with columns[index % 3]:
            st.info(f"{emoji} **{label}**")

    st.caption(
        "Nearby place information depends on OpenStreetMap data and may "
        "be incomplete or out of date."
    )


# ---------------- LIVE MAP ----------------

elif page == "Live City Map":
    st.header("📍 Live City Map")
    st.write("Map centred on the coordinates entered in the sidebar.")

    st.map(
        pd.DataFrame({"lat": [latitude], "lon": [longitude]}),
        zoom=13,
    )
    st.write(f"Selected coordinates: {latitude}, {longitude}")


# ---------------- VEHICLE ASSISTANCE ----------------

elif page == "Vehicle Assistance":
    st.header("🚗 Vehicle Breakdown Assistance")

    vehicle_type = st.selectbox(
        "Vehicle type",
        ["Bike", "Car", "Auto", "Van", "Other"],
    )
    problem = st.selectbox(
        "What is the problem?",
        [
            "Engine problem",
            "Battery problem",
            "Tyre puncture",
            "Fuel problem",
            "Brake problem",
            "Other",
        ],
    )
    details = st.text_area("Describe your situation")

    if st.button("Find Nearby Mechanics"):
        places = find_nearby_places(latitude, longitude, "Mechanic")
        if places:
            st.success(f"{len(places)} mechanic locations found.")
            st.dataframe(pd.DataFrame(places), use_container_width=True)
            st.map(
                pd.DataFrame(
                    {
                        "lat": [p["Latitude"] for p in places],
                        "lon": [p["Longitude"] for p in places],
                    }
                ),
                zoom=12,
            )
        else:
            st.warning("No mechanic listings were found for this location.")

    if st.button("Save Breakdown Report"):
        if details.strip():
            save_report(
                "Vehicle Assistance",
                problem,
                f"Vehicle: {vehicle_type}. Details: {details}",
                "Medium",
            )
        else:
            st.warning("Please describe the vehicle problem first.")


# ---------------- EMERGENCY SUPPORT ----------------

elif page == "Emergency Support":
    st.header("🚨 Emergency Support")
    st.error(
        "If you are in immediate danger in India, call 112 directly. "
        "This prototype does not dispatch emergency services."
    )
    st.markdown("**India emergency response number: 112**")

    emergency_type = st.selectbox(
        "Emergency type",
        [
            "Medical emergency",
            "Accident",
            "Personal safety",
            "Fire",
            "Vehicle breakdown",
            "Other",
        ],
    )
    details = st.text_area("Explain your situation")
    allow_notification = st.checkbox(
        "I want to enable the official-notification option for this report."
    )

    if st.button("Save Emergency Report"):
        if details.strip():
            save_report(
                "Emergency",
                emergency_type,
                details,
                "High",
            )
            if allow_notification:
                st.warning(
                    "The report was saved in this app only. No message was "
                    "sent to police or another official. Call 112 for urgent help."
                )
            else:
                st.info("Official-notification option was not enabled.")
        else:
            st.warning("Please describe the emergency.")


# ---------------- NEARBY SERVICES ----------------

elif page == "Nearby Services":
    st.header("📌 Nearby City Services")

    category = st.selectbox(
        "Choose a service",
        ["Mechanic", "Hospital", "Police Station", "Restaurant", "Hotel"],
    )

    if st.button("Search Nearby"):
        with st.spinner("Searching OpenStreetMap..."):
            places = find_nearby_places(latitude, longitude, category)

        if places:
            st.success(f"{len(places)} listings found.")
            place_df = pd.DataFrame(places)
            st.dataframe(place_df, use_container_width=True)
            st.map(
                pd.DataFrame(
                    {
                        "lat": [p["Latitude"] for p in places],
                        "lon": [p["Longitude"] for p in places],
                    }
                ),
                zoom=12,
            )
        else:
            st.warning(
                "No listings found. Try another category or check the "
                "coordinates and internet connection."
            )


# ---------------- PUBLIC ISSUE REPORTING ----------------

elif page == "Report Public Issue":
    st.header("📢 Report a Public Issue")

    category = st.selectbox(
        "Issue category",
        [
            "Road damage",
            "Garbage",
            "Water problem",
            "Street light",
            "Traffic problem",
            "Public safety",
            "Other",
        ],
    )
    description = st.text_area("Describe the issue")
    severity = st.select_slider(
        "Priority",
        options=["Low", "Medium", "High", "Critical"],
        value="Medium",
    )

    if st.button("Submit Public Issue"):
        if description.strip():
            save_report(
                "Public Issue",
                category,
                description,
                severity,
            )
        else:
            st.warning("Please enter the issue details.")


# ---------------- CITIZEN ASSISTANT ----------------

elif page == "AI Citizen Assistant":
    st.header("🤖 Citizen Assistant")
    st.write(
        "This is a basic keyword-based demo assistant, not a trained AI model."
    )

    message = st.text_area("Tell us what help you need")

    if st.button("Get Assistance"):
        text = message.lower()

        if any(word in text for word in ["accident", "danger", "emergency", "help"]):
            st.error(
                "This may be urgent. In India, call 112 directly if you are "
                "in immediate danger."
            )
        elif any(word in text for word in ["vehicle", "bike", "car", "repair", "breakdown"]):
            st.info("Open Vehicle Assistance to search for nearby mechanics.")
        elif any(word in text for word in ["hospital", "doctor", "medical"]):
            st.info("Open Nearby Services and select Hospital.")
        elif any(word in text for word in ["food", "restaurant", "hotel", "stay", "room"]):
            st.info("Open Nearby Services and select Restaurant or Hotel.")
        elif any(word in text for word in ["police", "theft", "crime"]):
            st.info(
                "Open Nearby Services and select Police Station. "
                "For immediate danger in India, call 112."
            )
        else:
            st.info(
                "Please add a little more detail or choose a service "
                "from the navigation menu."
            )


# ---------------- REPORT HISTORY ----------------

elif page == "Report History":
    st.header("📋 Report History")

    if not database_ready:
        st.error("Database is unavailable. Check the app logs.")
    else:
        try:
            reports = get_reports()
            if reports:
                st.dataframe(
                    pd.DataFrame(reports),
                    use_container_width=True,
                )
            else:
                st.info("No reports have been submitted yet.")
        except Exception as error:
            st.error(f"Could not load report history: {error}")


# ---------------- FOOTER ----------------

st.divider()
st.caption(
    "ZYNTARA is a demonstration prototype. Nearby listings are supplied "
    "by OpenStreetMap and may be incomplete. Reports are stored in the "
    "configured database; this app does not automatically contact public "
    "officials or emergency responders."
)
