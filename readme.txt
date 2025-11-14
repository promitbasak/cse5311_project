Walk@UTA — UTA Shortest Path Visualizer & Algorithm Benchmark
=============================================================

Project Overview
----------------
Walk@UTA is a Streamlit-based web application for visualizing shortest paths across the UTA campus.  
It allows users to:
1. Explore shortest paths between landmarks using multiple algorithms (BFS, Dijkstra, Bellman-Ford).
2. Compare algorithm runtime performance on randomly generated graphs of varying sizes and densities.
3. Visualize generated graphs with highlighted start and end nodes.

Project Structure
-----------------
- Home.py           : Homepage 
- 1_Map.py          : Streamlit page for campus map and path visualization.
- 2_Compare.py      : Streamlit page for algorithm runtime benchmarking and graph visualization.
- graph.py          : Graph generation and utility functions.
- algorithms.py     : BFS, Dijkstra, Bellman-Ford implementations.
- structures.py     : implementations of Min Heap and Deque
- data/             : Folder containing CSV files for nodes, edges, and landmarks.
    - extract_graph_from_osm.py
    - nodes.csv
    - edges.csv
    - landmarks.csv
    - uta_map.osm
- requirements.txt  : The required packages for running
- readme.txt        : Readme file

Key Features
------------
1. **Interactive Campus Map**
   - Select source and target landmarks.
   - Choose algorithms to compute shortest paths.
   - Show/hide graph nodes, landmarks, and algorithm paths.
   - View path details, distance, and elapsed computation time.
   - Export computed path as CSV.

2. **Algorithm Benchmark**
   - Generate random graphs with configurable node counts, density, and seed.
   - Compare BFS, Dijkstra, and Bellman-Ford runtimes.
   - Visualize runtime trends vs. number of nodes, edges, and normalized ratios.
   - Quick analysis and recommendations for the best-performing algorithm.
   - Interactive graph visualization: select which graph to display (start and end highlighted).
   - Benchmark plot selection: choose which runtime plot to display.

Installation
------------
1. Clone the repository: `git clone <repository_url>`
2. `cd <repository_name>`
3. Create a Python virtual environment and activate it:
```
python3 -m venv venv
source ./venv/bin/activate # Linux/macOS
./venv/Scripts/activate # Windows
```
4. Install dependencies: `pip install -r requirements.txt`


Running the App
---------------
1. Run the main Streamlit app: `streamlit run Home.py`


Usage
-----
- **Home Page**
- Use the navigation bar.
- **Map Page**
- Use the sidebar to select source and target landmarks.
- Choose layers and algorithms to visualize.
- Click "Compute" to calculate paths.
- Results appear with distance, elapsed time, and copy-to-clipboard functionality.
- Export paths via the "Export CSV" button.

- **Algorithm Comparison Page**
- Configure algorithm selection, node size range, step size, density, and seed in the sidebar.
- Click "Run Comparison" to generate graphs and plots.
- Use dropdowns to select which graph or benchmark plot to visualize.

Dependencies
------------
- Python 3.10+
- Streamlit
- NetworkX
- NumPy
- Pandas
- Matplotlib
- Folium
- Streamlit-folium

Data Requirements
-----------------
- Ensure `data/nodes.csv`, `data/edges.csv`, and `data/landmarks.csv` are present.
- If missing, generate them using: `cd data && python extract_graph_from_osm.py`
