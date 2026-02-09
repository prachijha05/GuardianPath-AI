# 🛡️ GuardianPath AI: Safety-Aware Navigation Engine

**GuardianPath AI** is a specialized navigation tool designed to prioritize personal safety over travel distance. Unlike standard GPS which focuses on the shortest path, GuardianPath uses **Vitality-based Weighting** to guide users through well-lit, high-activity urban areas, specifically tailored for the IGDTUW campus and surrounding Delhi regions.

## 🚀 Key Features

* **Vitality-based Routing:** Algorithmic prioritization of primary and secondary roads over isolated alleys.
* **🌙 Night Mode:** Dynamically re-weights the entire city graph after dark to strictly avoid low-vitality zones.
* **Safety Analytics:** Real-time calculation of "Safety Gain" compared to standard shortest-path algorithms.
* **🚨 Emergency Protocol:** Integrated SOS messaging with live location tracking and one-click alerts for family and police.
* **Risk Zone Detection:** Interactive map overlays highlighting areas with historically low lighting or vitality.

## 🛠️ Tech Stack

* **Frontend:** [Streamlit](https://streamlit.io/) (Interactive Web UI)
* **Geospatial Logic:** [OSMnx](https://osmnx.readthedocs.io/) (OpenStreetMap data retrieval)
* **Graph Theory:** [NetworkX](https://networkx.org/) (Shortest path and custom weight calculations)
* **Mapping:** [Folium](https://python-visualization.github.io/folium/) & `streamlit-folium`

## 🧠 The "Extreme Safety" Brain

The core of the project lies in the `assign_safety_weights` function. It modifies the weight of every street segment based on its "Highway" classification:
- **Major Roads (Primary/Secondary):** Reweighted to appear "shorter" to the algorithm, encouraging their use.
- **Minor Alleys:** In **Night Mode**, these are penalized with a **100.0x multiplier**, making the algorithm treat them as virtually impassable.

