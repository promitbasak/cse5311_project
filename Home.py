import streamlit as st

st.set_page_config(page_title="Walk@UTA", layout="wide")
st.title("Walk@UTA – Shortest Path Visualizer")

st.write("""
Welcome to **Walk@UTA**.  
Use the sidebar to select one of the application modules:

### 📍 Map  
Visual interactive shortest-path computation on the UTA campus.

### ⚖️ Algorithm Comparison  
Run large-scale benchmarks comparing BFS, Dijkstra, and Bellman–Ford.

---
""")
