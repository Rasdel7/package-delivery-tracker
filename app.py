import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import json
import os
from datetime import datetime, timedelta
import random
import warnings
warnings.filterwarnings('ignore')

st.set_page_config(
    page_title="Package Delivery Tracker",
    page_icon="📦",
    layout="wide"
)

st.title("📦 Package Delivery Tracker")
st.markdown("Track shipments, visualize routes "
            "and manage deliveries in real time.")
st.markdown("---")

DATA_FILE = "packages.json"

def load_packages():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    return []

def save_packages(data):
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=2, default=str)

STATUS_FLOW = [
    "Order Placed",
    "Processing",
    "Picked Up",
    "In Transit",
    "Out for Delivery",
    "Delivered"
]

STATUS_ICONS = {
    "Order Placed":      "🛒",
    "Processing":        "⚙️",
    "Picked Up":         "📤",
    "In Transit":        "🚚",
    "Out for Delivery":  "🛵",
    "Delivered":         "✅"
}

STATUS_COLORS = {
    "Order Placed":      "#3498db",
    "Processing":        "#f39c12",
    "Picked Up":         "#9b59b6",
    "In Transit":        "#e67e22",
    "Out for Delivery":  "#1abc9c",
    "Delivered":         "#2ecc71"
}

INDIAN_CITIES = [
    "Mumbai", "Delhi", "Bangalore", "Chennai",
    "Kolkata", "Hyderabad", "Pune", "Ahmedabad",
    "Bhubaneswar", "Jaipur", "Lucknow", "Surat",
    "Kochi", "Chandigarh", "Nagpur", "Patna"
]

CITY_COORDS = {
    "Mumbai":       (19.0760, 72.8777),
    "Delhi":        (28.6139, 77.2090),
    "Bangalore":    (12.9716, 77.5946),
    "Chennai":      (13.0827, 80.2707),
    "Kolkata":      (22.5726, 88.3639),
    "Hyderabad":    (17.3850, 78.4867),
    "Pune":         (18.5204, 73.8567),
    "Ahmedabad":    (23.0225, 72.5714),
    "Bhubaneswar":  (20.2961, 85.8245),
    "Jaipur":       (26.9124, 75.7873),
    "Lucknow":      (26.8467, 80.9462),
    "Surat":        (21.1702, 72.8311),
    "Kochi":        (9.9312,  76.2673),
    "Chandigarh":   (30.7333, 76.7794),
    "Nagpur":       (21.1458, 79.0882),
    "Patna":        (25.5941, 85.1376)
}

def generate_tracking_id():
    return "IND" + "".join(
        [str(random.randint(0, 9)) for _ in range(10)])

def estimate_delivery(origin, dest, status):
    # Rough distance in degrees
    o_lat, o_lon = CITY_COORDS.get(
        origin, (20, 80))
    d_lat, d_lon = CITY_COORDS.get(
        dest, (20, 80))
    dist = ((o_lat-d_lat)**2 +
            (o_lon-d_lon)**2) ** 0.5
    days = max(1, int(dist / 5))
    if status == "Delivered":
        return "Delivered"
    elif status == "Out for Delivery":
        return "Today"
    return f"{days} day(s)"

def get_route_progress(status):
    idx = STATUS_FLOW.index(status)
    return (idx / (len(STATUS_FLOW) - 1)) * 100

if 'packages' not in st.session_state:
    st.session_state.packages = load_packages()

# Seed demo data
if not st.session_state.packages:
    demo = [
        {
            'tracking_id': 'IND4892741056',
            'sender': 'Rasdel Electronics',
            'receiver': 'Jyotiraditya Biswal',
            'origin': 'Mumbai',
            'destination': 'Bhubaneswar',
            'weight': 2.5,
            'category': 'Electronics',
            'status': 'In Transit',
            'priority': 'Express',
            'created': str(datetime.now() -
                          timedelta(days=2)),
            'updates': [
                {'time': str(datetime.now() -
                            timedelta(days=2)),
                 'status': 'Order Placed',
                 'location': 'Mumbai'},
                {'time': str(datetime.now() -
                            timedelta(days=1, hours=5)),
                 'status': 'Processing',
                 'location': 'Mumbai Hub'},
                {'time': str(datetime.now() -
                            timedelta(days=1)),
                 'status': 'Picked Up',
                 'location': 'Mumbai'},
                {'time': str(datetime.now() -
                            timedelta(hours=8)),
                 'status': 'In Transit',
                 'location': 'Nagpur (Midway)'}
            ]
        },
        {
            'tracking_id': 'IND7751239084',
            'sender': 'Fashion Hub',
            'receiver': 'Priya Sharma',
            'origin': 'Delhi',
            'destination': 'Bangalore',
            'weight': 1.2,
            'category': 'Clothing',
            'status': 'Out for Delivery',
            'priority': 'Standard',
            'created': str(datetime.now() -
                          timedelta(days=5)),
            'updates': [
                {'time': str(datetime.now() -
                            timedelta(days=5)),
                 'status': 'Order Placed',
                 'location': 'Delhi'},
                {'time': str(datetime.now() -
                            timedelta(days=4)),
                 'status': 'Processing',
                 'location': 'Delhi Hub'},
                {'time': str(datetime.now() -
                            timedelta(days=3)),
                 'status': 'Picked Up',
                 'location': 'Delhi'},
                {'time': str(datetime.now() -
                            timedelta(days=2)),
                 'status': 'In Transit',
                 'location': 'Hyderabad'},
                {'time': str(datetime.now() -
                            timedelta(hours=6)),
                 'status': 'Out for Delivery',
                 'location': 'Bangalore'}
            ]
        },
        {
            'tracking_id': 'IND3310987654',
            'sender': 'BookWorld',
            'receiver': 'Amit Kumar',
            'origin': 'Chennai',
            'destination': 'Kolkata',
            'weight': 0.8,
            'category': 'Books',
            'status': 'Delivered',
            'priority': 'Standard',
            'created': str(datetime.now() -
                          timedelta(days=7)),
            'updates': [
                {'time': str(datetime.now() -
                            timedelta(days=7)),
                 'status': 'Order Placed',
                 'location': 'Chennai'},
                {'time': str(datetime.now() -
                            timedelta(days=3)),
                 'status': 'In Transit',
                 'location': 'Hyderabad'},
                {'time': str(datetime.now() -
                            timedelta(days=1)),
                 'status': 'Out for Delivery',
                 'location': 'Kolkata'},
                {'time': str(datetime.now() -
                            timedelta(hours=3)),
                 'status': 'Delivered',
                 'location': 'Kolkata'}
            ]
        }
    ]
    st.session_state.packages = demo
    save_packages(demo)

# Tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🔍 Track Package",
    "➕ New Shipment",
    "📊 Dashboard",
    "🗺️ Route Map",
    "📋 All Packages"
])

# Tab 1 — Track
with tab1:
    st.markdown("### 🔍 Track Your Package")

    col1, col2 = st.columns([2, 1])
    with col1:
        track_id = st.text_input(
            "Enter Tracking ID:",
            placeholder="e.g. IND4892741056"
        )
    with col2:
        quick_select = st.selectbox(
            "Or pick a demo package:",
            ["Select..."] + [
                p['tracking_id'] for p in
                st.session_state.packages
            ]
        )
        if quick_select != "Select...":
            track_id = quick_select

    if track_id:
        pkg = next(
            (p for p in st.session_state.packages
             if p['tracking_id'] == track_id),
            None)

        if pkg:
            status = pkg['status']
            color  = STATUS_COLORS[status]
            icon   = STATUS_ICONS[status]

            st.markdown("---")
            st.markdown(
                f"<h2 style='color:{color}'>"
                f"{icon} {status}</h2>",
                unsafe_allow_html=True)

            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Tracking ID",
                      pkg['tracking_id'])
            c2.metric("From → To",
                      f"{pkg['origin']} → "
                      f"{pkg['destination']}")
            c3.metric("Est. Delivery",
                      estimate_delivery(
                          pkg['origin'],
                          pkg['destination'],
                          status))
            c4.metric("Priority",
                      pkg['priority'])

            # Progress bar
            progress = get_route_progress(status)
            st.markdown("#### 📍 Delivery Progress")
            st.progress(progress / 100)

            # Status timeline
            st.markdown("#### 🕐 Status Timeline")
            cols = st.columns(len(STATUS_FLOW))
            for i, (s, col) in enumerate(
                zip(STATUS_FLOW, cols)
            ):
                completed = STATUS_FLOW.index(status) >= i
                col.markdown(
                    f"<div style='text-align:center;"
                    f"color:{'#2ecc71' if completed else '#555'}'>"
                    f"{STATUS_ICONS[s]}<br>"
                    f"<small>{s}</small></div>",
                    unsafe_allow_html=True)

            # Update history
            st.markdown("#### 📜 Update History")
            for update in reversed(pkg['updates']):
                u_status = update['status']
                u_color  = STATUS_COLORS[u_status]
                u_icon   = STATUS_ICONS[u_status]
                st.markdown(
                    f"<div style='border-left:3px solid "
                    f"{u_color};padding-left:12px;"
                    f"margin:8px 0'>"
                    f"<b>{u_icon} {u_status}</b> — "
                    f"{update['location']}<br>"
                    f"<small style='color:gray'>"
                    f"{update['time'][:16]}"
                    f"</small></div>",
                    unsafe_allow_html=True)

            # Package details
            st.markdown("---")
            st.markdown("#### 📦 Package Details")
            col_a, col_b = st.columns(2)
            with col_a:
                st.markdown(
                    f"**Sender:** {pkg['sender']}")
                st.markdown(
                    f"**Receiver:** {pkg['receiver']}")
                st.markdown(
                    f"**Category:** {pkg['category']}")
            with col_b:
                st.markdown(
                    f"**Weight:** {pkg['weight']} kg")
                st.markdown(
                    f"**Created:** "
                    f"{pkg['created'][:10]}")

            # Update status button
            st.markdown("---")
            st.markdown("#### ⚙️ Update Status")
            current_idx = STATUS_FLOW.index(status)
            if current_idx < len(STATUS_FLOW) - 1:
                next_status = STATUS_FLOW[
                    current_idx + 1]
                next_location = st.text_input(
                    "Current location:",
                    placeholder="e.g. Nagpur Hub")
                if st.button(
                    f"✅ Mark as '{next_status}'",
                    type="primary"
                ):
                    pkg['status'] = next_status
                    pkg['updates'].append({
                        'time': str(datetime.now()),
                        'status': next_status,
                        'location': next_location or
                                    pkg['destination']
                    })
                    save_packages(
                        st.session_state.packages)
                    st.success(
                        f"Status updated to "
                        f"{next_status}!")
                    st.rerun()
            else:
                st.success("✅ Package delivered!")
        else:
            st.error(
                "Tracking ID not found. "
                "Check the ID and try again.")

# Tab 2 — New Shipment
with tab2:
    st.markdown("### ➕ Create New Shipment")

    with st.form("new_shipment"):
        col1, col2 = st.columns(2)
        with col1:
            sender   = st.text_input("Sender Name:")
            origin   = st.selectbox(
                "Origin City:", INDIAN_CITIES)
            weight   = st.number_input(
                "Weight (kg):", 0.1, 100.0, 1.0)
            category = st.selectbox(
                "Category:",
                ["Electronics", "Clothing",
                 "Books", "Food", "Documents",
                 "Fragile", "Medicine", "Other"])
        with col2:
            receiver    = st.text_input("Receiver Name:")
            destination = st.selectbox(
                "Destination City:", INDIAN_CITIES,
                index=4)
            priority = st.selectbox(
                "Priority:",
                ["Standard", "Express",
                 "Same Day", "Economy"])
            notes = st.text_area(
                "Notes:", height=80,
                placeholder="Handle with care...")

        submitted = st.form_submit_button(
            "📦 Create Shipment", type="primary")

        if submitted:
            if sender and receiver and \
                    origin != destination:
                new_pkg = {
                    'tracking_id': generate_tracking_id(),
                    'sender':      sender,
                    'receiver':    receiver,
                    'origin':      origin,
                    'destination': destination,
                    'weight':      weight,
                    'category':    category,
                    'status':      'Order Placed',
                    'priority':    priority,
                    'notes':       notes,
                    'created':     str(datetime.now()),
                    'updates': [{
                        'time':     str(datetime.now()),
                        'status':   'Order Placed',
                        'location': origin
                    }]
                }
                st.session_state.packages.append(
                    new_pkg)
                save_packages(
                    st.session_state.packages)
                st.success(
                    f"✅ Shipment created! "
                    f"Tracking ID: "
                    f"**{new_pkg['tracking_id']}**")
            elif origin == destination:
                st.error(
                    "Origin and destination "
                    "cannot be the same!")
            else:
                st.warning("Fill in sender and receiver!")

# Tab 3 — Dashboard
with tab3:
    st.markdown("### 📊 Delivery Dashboard")

    pkgs = st.session_state.packages
    total    = len(pkgs)
    delivered = sum(1 for p in pkgs
                    if p['status'] == 'Delivered')
    in_transit = sum(1 for p in pkgs
                     if p['status'] == 'In Transit')
    pending   = total - delivered

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Packages", total)
    c2.metric("✅ Delivered", delivered)
    c3.metric("🚚 In Transit", in_transit)
    c4.metric("⏳ Pending", pending)

    col1, col2 = st.columns(2)

    with col1:
        status_counts = pd.Series(
            [p['status'] for p in pkgs]
        ).value_counts()
        fig = px.pie(
            values=status_counts.values,
            names=status_counts.index,
            title='Packages by Status',
            color_discrete_sequence=px.colors
            .qualitative.Set2
        )
        fig.update_layout(height=350)
        st.plotly_chart(fig,
                        use_container_width=True)

    with col2:
        cat_counts = pd.Series(
            [p['category'] for p in pkgs]
        ).value_counts()
        fig2 = px.bar(
            x=cat_counts.index,
            y=cat_counts.values,
            title='Packages by Category',
            color=cat_counts.values,
            color_continuous_scale='Blues'
        )
        fig2.update_layout(
            height=350, template='plotly_white')
        st.plotly_chart(fig2,
                        use_container_width=True)

    # Origin/destination flow
    st.markdown("#### 🔄 Shipment Flow")
    flow_data = pd.DataFrame([
        {'City': p['origin'], 'Type': 'Origin'}
        for p in pkgs
    ] + [
        {'City': p['destination'],
         'Type': 'Destination'}
        for p in pkgs
    ])
    city_counts = flow_data.groupby(
        ['City', 'Type']).size().reset_index(
        name='Count')
    fig3 = px.bar(
        city_counts, x='City', y='Count',
        color='Type', barmode='group',
        title='Origins vs Destinations by City',
        color_discrete_map={
            'Origin': '#3498db',
            'Destination': '#2ecc71'
        }
    )
    fig3.update_layout(
        height=350, template='plotly_white')
    st.plotly_chart(fig3, use_container_width=True)

# Tab 4 — Route Map
with tab4:
    st.markdown("### 🗺️ Package Route Visualization")

    pkg_options = {
        f"{p['tracking_id']} — "
        f"{p['origin']} → {p['destination']}": p
        for p in st.session_state.packages
    }
    selected_pkg_label = st.selectbox(
        "Select package to visualize:",
        list(pkg_options.keys()))
    selected_pkg = pkg_options[selected_pkg_label]

    origin = selected_pkg['origin']
    dest   = selected_pkg['destination']

    o_lat, o_lon = CITY_COORDS.get(
        origin, (20, 80))
    d_lat, d_lon = CITY_COORDS.get(
        dest, (20, 80))

    # Midpoint cities (simple interpolation)
    mid_lat = (o_lat + d_lat) / 2
    mid_lon = (o_lon + d_lon) / 2

    fig_map = go.Figure()

    # Route line
    fig_map.add_trace(go.Scattergeo(
        lon=[o_lon, mid_lon, d_lon],
        lat=[o_lat, mid_lat, d_lat],
        mode='lines',
        line=dict(width=3, color='#3498db'),
        name='Route'
    ))

    # Origin marker
    fig_map.add_trace(go.Scattergeo(
        lon=[o_lon], lat=[o_lat],
        mode='markers+text',
        marker=dict(size=15, color='#2ecc71',
                    symbol='circle'),
        text=[f"📤 {origin}"],
        textposition='top center',
        name='Origin'
    ))

    # Destination marker
    fig_map.add_trace(go.Scattergeo(
        lon=[d_lon], lat=[d_lat],
        mode='markers+text',
        marker=dict(size=15, color='#e74c3c',
                    symbol='circle'),
        text=[f"📍 {dest}"],
        textposition='top center',
        name='Destination'
    ))

    # Current location
    progress = get_route_progress(
        selected_pkg['status']) / 100
    curr_lat = o_lat + (d_lat - o_lat) * progress
    curr_lon = o_lon + (d_lon - o_lon) * progress

    fig_map.add_trace(go.Scattergeo(
        lon=[curr_lon], lat=[curr_lat],
        mode='markers+text',
        marker=dict(size=20, color='#f39c12',
                    symbol='star'),
        text=["🚚 Package"],
        textposition='top center',
        name='Current Location'
    ))

    fig_map.update_layout(
        title=f"Route: {origin} → {dest} "
              f"({selected_pkg['status']})",
        geo=dict(
            scope='asia',
            showland=True,
            landcolor='#1a1a2e',
            countrycolor='#30363d',
            showocean=True,
            oceancolor='#0d1117',
            showcountries=True,
            center=dict(
                lat=(o_lat+d_lat)/2,
                lon=(o_lon+d_lon)/2),
            projection_scale=4
        ),
        height=500,
        paper_bgcolor='#0d1117',
        plot_bgcolor='#0d1117',
        font_color='white',
        legend=dict(
            bgcolor='rgba(0,0,0,0.3)')
    )
    st.plotly_chart(fig_map,
                    use_container_width=True)

    st.markdown(f"""
    **📦 Package:** {selected_pkg['tracking_id']}
    **📤 Origin:** {origin}
    **📍 Destination:** {dest}
    **⚡ Status:** {selected_pkg['status']}
    **📊 Progress:** {get_route_progress(selected_pkg['status']):.0f}%
    """)

# Tab 5 — All Packages
with tab5:
    st.markdown("### 📋 All Shipments")

    filter_status = st.multiselect(
        "Filter by status:",
        STATUS_FLOW,
        default=STATUS_FLOW)

    filtered_pkgs = [
        p for p in st.session_state.packages
        if p['status'] in filter_status
    ]

    rows = []
    for p in filtered_pkgs:
        rows.append({
            'Tracking ID':   p['tracking_id'],
            'Sender':        p['sender'],
            'Receiver':      p['receiver'],
            'Route':         f"{p['origin']} → "
                             f"{p['destination']}",
            'Status':        f"{STATUS_ICONS[p['status']]} "
                             f"{p['status']}",
            'Priority':      p['priority'],
            'Weight (kg)':   p['weight'],
            'Category':      p['category']
        })

    if rows:
        pkg_df = pd.DataFrame(rows)
        st.dataframe(
            pkg_df,
            use_container_width=True,
            hide_index=True)

        csv = pkg_df.to_csv(index=False)
        st.download_button(
            "⬇️ Download CSV", csv,
            "packages.csv", "text/csv")

st.markdown("---")
st.markdown(
    "Built by **Jyotiraditya** | "
    "Package Delivery Tracker | "
    "Logistics simulation with route mapping"
)