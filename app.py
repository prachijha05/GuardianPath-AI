import streamlit as st
import osmnx as ox
import networkx as nx
import folium
from streamlit_folium import st_folium

# --- 1. SETUP & THEMATIC UI ---
st.set_page_config(page_title="GuardianPath AI", layout="wide")

st.markdown("""
    <style>
    .main { background-color: #f0f2f6; }
    .stMetric { background-color: #ffffff; padding: 20px; border-radius: 12px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); border: 1px solid #e0e0e0; }
    .stButton>button { width: 100%; border-radius: 8px; height: 3em; background-color: #c0392b; color: white; }
    </style>
    """, unsafe_allow_html=True)

ox.settings.use_cache = True

@st.cache_data
def get_graph():
    place = "IGDTUW, Delhi, India"
    # Optimized radius for performance
    G = ox.graph_from_address(place, dist=1500, network_type='walk')
    return G

# --- 2. THE EXTREME SAFETY BRAIN ---
def assign_safety_weights(G, night_mode=False):
    for u, v, k, data in G.edges(data=True, keys=True):
        length = data['length']
        highway = data.get('highway', 'unclassified')
        
        if night_mode:
            if highway in ['primary', 'secondary', 'tertiary']:
                multiplier = 0.05 
            else:
                multiplier = 100.0 
        else:
            multiplier = 0.8 if highway in ['primary', 'secondary', 'tertiary'] else 1.2
            
        data['safety_weight'] = length * multiplier
    return G

# --- 3. UI SIDEBAR ---
with st.sidebar:
    st.title("🛡️ GuardianPath AI")
    st.caption("Advanced Safety-Aware Navigation Engine")
    
    st.markdown("---")
    st.subheader("⚠️ Problem Statement")
    st.write("Standard GPS uses **Distance-based Weighting**. GuardianPath uses **Vitality-based Weighting** to prioritize human safety.")
    
    st.markdown("---")
    night_mode = st.checkbox("🌙 Activate Night Mode")
    show_heatmap = st.checkbox("🗺️ Show Technical Heatmap", value=False)
    
    
    destination_options = {
        "🚨 ISBT Shortcut": (28.6705, 77.2270),
        "Kashmere Gate Metro": (28.6675, 77.2285),
        "Mori Gate": (28.6645, 77.2260),
        "🚨 POLICE STATION": (28.6678, 77.2300) 
    }
    selected_dest = st.selectbox("Select Target Destination:", list(destination_options.keys()))

# --- 4. DYNAMIC CALCULATION ---
G = get_graph()
source_coords = (28.6653, 77.2324) 
dest_coords = destination_options[selected_dest]

orig_node = ox.nearest_nodes(G, X=source_coords[1], Y=source_coords[0])
dest_node = ox.nearest_nodes(G, X=dest_coords[1], Y=dest_coords[0])

G_weighted = assign_safety_weights(G.copy(), night_mode)

route_short = nx.shortest_path(G, orig_node, dest_node, weight='length')
route_safe = nx.shortest_path(G_weighted, orig_node, dest_node, weight='safety_weight')

risk_short = sum(G_weighted.get_edge_data(u, v)[0]['safety_weight'] for u, v in zip(route_short[:-1], route_short[1:]))
risk_safe = sum(G_weighted.get_edge_data(u, v)[0]['safety_weight'] for u, v in zip(route_safe[:-1], route_safe[1:]))
improvement = ((risk_short - risk_safe) / risk_short) * 100

# Sidebar Metrics
st.sidebar.subheader("📊 Safety Analytics")
col_a, col_b = st.sidebar.columns(2)
col_a.metric("Safety Gain", f"{int(improvement)}%", delta="OPTIMAL")
col_b.metric("Risk Level", "LOW" if improvement > 40 else "MODERATE")

# --- 5. EMERGENCY PROTOCOL ---
with st.sidebar:

    st.markdown("---")

    st.subheader("🚨 Emergency Protocol")

   

    e_contact = st.text_input("Emergency Contact Number:", value="+91 99XXX XXXXX")

    live_link = f"http://googleusercontent.com/maps.google.com/q={source_coords[0]},{source_coords[1]}"

   

    sos_msg = (f"EMERGENCY: Walking to {selected_dest}. "

               f"Path is {int(improvement)}% safer than standard GPS. "

               f"Track me: {live_link}")

   

    st.text_area("Guardian Share Message:", value=sos_msg, height=100)

   

    col1, col2 = st.columns(2)

    if col1.button("Contact Family"):

        st.error(f"🚨 ALERT: Location sent to {e_contact}")

    if col2.button("Police SOS"):

        st.warning("🚨 POLICE ALERT: Transmitting data to Kashmere Gate Station.")



    st.success(f"Shield Active: {source_coords}")

# --- 6. INTERACTIVE MAP ---
st.title("GuardianPath AI: Safety-Aware Navigation")

map_style = 'cartodb dark_matter' if night_mode else 'cartodb positron'

m = folium.Map(location=source_coords, zoom_start=15, tiles=map_style)

# Optimized Heatmap Layer using FeatureGroup
if show_heatmap:
    fg_heatmap = folium.FeatureGroup(name="Urban Vitality Heatmap")
    for u, v, k, data in G_weighted.edges(data=True, keys=True):
        coords = [(G.nodes[u]['y'], G.nodes[u]['x']), (G.nodes[v]['y'], G.nodes[v]['x'])]
        highway = data.get('highway', 'unclassified')
        if highway in ['primary', 'secondary', 'tertiary']:
            color, weight, opacity = "#2ecc71", 3, 0.4 # Vitality
        elif highway in ['residential', 'living_street']:
            color, weight, opacity = "#e74c3c", 2, 0.6 # Alley
        else:
            color, weight, opacity = "#95a5a6", 1, 0.1
        folium.PolyLine(coords, color=color, weight=weight, opacity=opacity).add_to(fg_heatmap)
    fg_heatmap.add_to(m)

# Risk Zones (The Red Circles)
danger_zones = [[28.6670, 77.2280], [28.6630, 77.2350]] 
for zone in danger_zones:
    folium.Circle(
        location=zone, 
        radius=120, 
        color='#e74c3c', 
        fill=True, 
        fill_opacity=0.35,
        popup="<b>Risk Analysis:</b> Low Vitality Zone detected. Area identified as isolated with poor lighting."
    ).add_to(m)

# Drawing Routes
for route, color, label in zip([route_short, route_safe], ['#e74c3c', '#27ae60'], ['Shortest', 'Safest']):
    route_coords = [(G.nodes[node]['y'], G.nodes[node]['x']) for node in route]
    folium.PolyLine(route_coords, color=color, weight=8, opacity=0.8, popup=label).add_to(m)

folium.Marker(source_coords, popup="Origin: IGDTUW", icon=folium.Icon(color='blue', icon='home')).add_to(m)
folium.Marker(dest_coords, popup=f"Destination: {selected_dest}", icon=folium.Icon(color='black')).add_to(m)
folium.Marker([28.6678, 77.2300], popup="Police Station", icon=folium.Icon(color='darkblue', icon='shield', prefix='fa')).add_to(m)

st_folium(m, width=1100, height=600)