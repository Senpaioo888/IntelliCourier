import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import heapq
import time
import random

from sorting import merge_sort
from knapsack import knapsack
from graph import EDGES, create_graph, dijkstra, get_path
from route import nearest_neighbor, calculate_distance

# ==========================================
# INTELLICOURIER - MAIN APPLICATION
# ==========================================

st.set_page_config(
    page_title="IntelliCourier",
    page_icon="📦",
    layout="wide"
)

st.title("📦 IntelliCourier")
st.subheader("Intelligent Courier Planning System")
st.write("Optimize parcel sorting, vehicle packing and delivery routes.")

# ==========================================
# SAMPLE PARCEL DATA
# ==========================================

if "parcels" not in st.session_state:
    st.session_state.parcels = [
        {"ID": "P01", "Destination": "A", "Weight": 3, "Value": 90, "Priority": 1, "Deadline": "10:00"},
        {"ID": "P02", "Destination": "B", "Weight": 5, "Value": 120, "Priority": 2, "Deadline": "11:00"},
        {"ID": "P03", "Destination": "C", "Weight": 2, "Value": 70, "Priority": 1, "Deadline": "09:30"},
        {"ID": "P04", "Destination": "D", "Weight": 4, "Value": 80, "Priority": 3, "Deadline": "12:00"},
        {"ID": "P05", "Destination": "E", "Weight": 6, "Value": 150, "Priority": 2, "Deadline": "13:00"}
    ]

# ==========================================
# ALGORITHM 1: MERGE SORT
# ==========================================

def merge_sort(data):

    if len(data) <= 1:
        return data[:]

    middle = len(data) // 2

    left = merge_sort(data[:middle])
    right = merge_sort(data[middle:])

    result = []
    i = j = 0

    while i < len(left) and j < len(right):

        key1 = (left[i]["Priority"], left[i]["Deadline"])
        key2 = (right[j]["Priority"], right[j]["Deadline"])

        if key1 <= key2:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    result.extend(left[i:])
    result.extend(right[j:])

    return result


# ==========================================
# ALGORITHM 2: 0/1 KNAPSACK DYNAMIC PROGRAMMING
# ==========================================

def knapsack(parcels, capacity):

    n = len(parcels)

    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):

        weight = parcels[i - 1]["Weight"]
        value = parcels[i - 1]["Value"]

        for w in range(capacity + 1):

            dp[i][w] = dp[i - 1][w]

            if weight <= w:

                dp[i][w] = max(
                    dp[i - 1][w],
                    value + dp[i - 1][w - weight]
                )

    selected = []
    w = capacity

    for i in range(n, 0, -1):

        if dp[i][w] != dp[i - 1][w]:

            selected.append(parcels[i - 1])
            w -= parcels[i - 1]["Weight"]

    selected.reverse()

    total_weight = sum(p["Weight"] for p in selected)
    total_value = sum(p["Value"] for p in selected)

    return selected, total_weight, total_value, dp


# ==========================================
# ROAD GRAPH
# ==========================================

EDGES = [
    ("W", "A", 4),
    ("W", "B", 7),
    ("A", "B", 2),
    ("A", "C", 5),
    ("B", "C", 3),
    ("B", "D", 6),
    ("C", "D", 2),
    ("C", "E", 7),
    ("D", "E", 3)
]


def create_graph():

    graph = {}

    for u, v, weight in EDGES:

        graph.setdefault(u, {})
        graph.setdefault(v, {})

        graph[u][v] = weight
        graph[v][u] = weight

    return graph


# ==========================================
# ALGORITHM 3: DIJKSTRA SHORTEST PATH
# ==========================================

def dijkstra(graph, start):

    distances = {node: float("inf") for node in graph}
    previous = {node: None for node in graph}

    distances[start] = 0

    queue = [(0, start)]

    while queue:

        current_distance, current = heapq.heappop(queue)

        if current_distance > distances[current]:
            continue

        for neighbor, weight in graph[current].items():

            new_distance = current_distance + weight

            if new_distance < distances[neighbor]:

                distances[neighbor] = new_distance
                previous[neighbor] = current

                heapq.heappush(
                    queue,
                    (new_distance, neighbor)
                )

    return distances, previous


def get_path(previous, destination):

    path = []
    current = destination

    while current is not None:
        path.append(current)
        current = previous[current]

    return path[::-1]


# ==========================================
# ALGORITHM 4: NEAREST NEIGHBOR TSP
# ==========================================

def nearest_neighbor(graph, start, destinations):

    remaining = list(set(destinations) - {start})

    route = [start]
    current = start

    while remaining:

        distances, _ = dijkstra(graph, current)

        nearest = min(
            remaining,
            key=lambda node: distances.get(node, float("inf"))
        )

        if distances.get(nearest, float("inf")) == float("inf"):
            raise ValueError("A delivery location is unreachable.")

        route.append(nearest)
        remaining.remove(nearest)
        current = nearest

    route.append(start)

    return route


def calculate_distance(graph, route):

    total = 0

    for i in range(len(route) - 1):

        distances, _ = dijkstra(graph, route[i])
        distance = distances.get(route[i + 1], float("inf"))

        if distance == float("inf"):
            raise ValueError("Unreachable route.")

        total += distance

    return total


# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("⚙️ Settings")

capacity = st.sidebar.number_input(
    "Vehicle Capacity (KG)",
    min_value=1,
    max_value=500,
    value=12
)

st.sidebar.info("Warehouse: W\nDelivery points: A, B, C, D, E")


# ==========================================
# DASHBOARD TABS
# ==========================================

tab1, tab2, tab3, tab4 = st.tabs([
    "📦 Parcels",
    "🎒 Packing",
    "🗺️ Route Planner",
    "📊 Performance"
])


# ==========================================
# TAB 1: PARCEL MANAGEMENT
# ==========================================

with tab1:

    st.header("Parcel Management")

    df = pd.DataFrame(st.session_state.parcels)

    c1, c2, c3 = st.columns(3)

    c1.metric("Total Parcels", len(df))
    c2.metric("Total Weight", str(df["Weight"].sum()) + " KG")
    c3.metric("Total Value", df["Value"].sum())

    st.dataframe(df, use_container_width=True, hide_index=True)

    st.subheader("Add New Parcel")

    with st.form("add_parcel"):

        c1, c2 = st.columns(2)

        pid = c1.text_input("Parcel ID")
        destination = c2.selectbox("Destination", ["A", "B", "C", "D", "E"])

        weight = c1.number_input("Weight (KG)", min_value=1, value=2)
        value = c2.number_input("Value", min_value=1, value=50)

        priority = c1.selectbox("Priority (1 = Highest)", [1, 2, 3, 4])
        deadline = c2.text_input("Deadline", "14:00")

        submit = st.form_submit_button("Add Parcel")

        if submit:

            if not pid.strip():
                st.error("Enter a parcel ID.")

            elif any(p["ID"].lower() == pid.strip().lower()
                     for p in st.session_state.parcels):
                st.error("Parcel ID already exists.")

            else:

                st.session_state.parcels.append({
                    "ID": pid.strip(),
                    "Destination": destination,
                    "Weight": int(weight),
                    "Value": int(value),
                    "Priority": priority,
                    "Deadline": deadline
                })

                st.success("Parcel added!")
                st.rerun()

    st.divider()

    st.subheader("Merge Sort - Priority Sorting")

    if st.button("Sort Parcels"):

        st.session_state.sorted = merge_sort(
            st.session_state.parcels
        )

    if "sorted" in st.session_state:

        st.dataframe(
            pd.DataFrame(st.session_state.sorted),
            use_container_width=True,
            hide_index=True
        )


# ==========================================
# TAB 2: PACKING OPTIMIZATION
# ==========================================

with tab2:

    st.header("Dynamic Programming - Knapsack")

    st.write("Select the maximum-value parcel combination within vehicle capacity.")

    if st.button("🚀 Optimize Packing", type="primary"):

        selected, total_weight, total_value, dp = knapsack(
            st.session_state.parcels,
            int(capacity)
        )

        st.session_state.selected = selected
        st.session_state.total_weight = total_weight
        st.session_state.total_value = total_value
        st.session_state.dp = dp

    if "selected" in st.session_state:

        c1, c2, c3 = st.columns(3)

        c1.metric("Selected Parcels", len(st.session_state.selected))
        c2.metric("Loaded Weight", f"{st.session_state.total_weight} KG")
        c3.metric("Total Value", st.session_state.total_value)

        st.subheader("Selected Parcels")

        st.dataframe(
            pd.DataFrame(st.session_state.selected),
            use_container_width=True,
            hide_index=True
        )

        utilization = st.session_state.total_weight / capacity

        st.progress(min(utilization, 1.0))
        st.write(f"Capacity utilization: {utilization * 100:.2f}%")

        with st.expander("View DP Table"):
            st.dataframe(pd.DataFrame(st.session_state.dp))

    st.caption("Time Complexity: O(n × W)")


# ==========================================
# TAB 3: ROUTE PLANNING
# ==========================================

with tab3:

    st.header("Graph Algorithms and Route Planning")

    graph = create_graph()

    st.subheader("Road Network")

    st.dataframe(
        pd.DataFrame(EDGES, columns=["From", "To", "Distance (KM)"]),
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Dijkstra Shortest Path")

    start = st.selectbox("Starting Location", list(graph.keys()))

    if st.button("Calculate Shortest Paths"):

        distances, previous = dijkstra(graph, start)

        results = []

        for node in graph:

            path = get_path(previous, node)

            results.append({
                "Destination": node,
                "Distance (KM)": distances[node],
                "Path": " → ".join(path)
            })

        st.dataframe(pd.DataFrame(results), use_container_width=True)

    st.divider()

    st.subheader("Nearest Neighbor TSP Approximation")

    if st.button("🚚 Generate Delivery Route", type="primary"):

        try:

            if "selected" in st.session_state:
                parcels = st.session_state.selected
            else:
                parcels = st.session_state.parcels

            destinations = [p["Destination"] for p in parcels]

            route = nearest_neighbor(graph, "W", destinations)

            distance = calculate_distance(graph, route)

            st.session_state.route = route
            st.session_state.route_distance = distance

        except ValueError as error:
            st.error(str(error))

    if "route" in st.session_state:

        st.success("Route generated successfully!")

        st.markdown("### " + " → ".join(st.session_state.route))

        st.metric(
            "Total Delivery Distance",
            f"{st.session_state.route_distance} KM"
        )

        st.info("Route generated using Nearest Neighbor approximation and Dijkstra shortest paths.")


# ==========================================
# TAB 4: PERFORMANCE TESTING
# ==========================================

with tab4:

    st.header("Algorithm Performance Testing")

    st.write("Test algorithms with different input dataset sizes.")

    if st.button("▶ Run Performance Test", type="primary"):

        random.seed(42)

        results = []

        for n in [10, 25, 50, 100, 200]:

            parcels = []

            for i in range(n):

                parcels.append({
                    "ID": f"P{i}",
                    "Destination": "A",
                    "Weight": random.randint(1, 8),
                    "Value": random.randint(10, 100),
                    "Priority": random.randint(1, 4),
                    "Deadline": "10:00"
                })

            t1 = time.perf_counter()
            merge_sort(parcels)
            sort_time = (time.perf_counter() - t1) * 1000

            t1 = time.perf_counter()
            knapsack(parcels, 100)
            dp_time = (time.perf_counter() - t1) * 1000

            results.append({
                "Input Size": n,
                "Merge Sort (ms)": round(sort_time, 4),
                "Knapsack DP (ms)": round(dp_time, 4)
            })

        st.session_state.results = results

    if "results" in st.session_state:

        result_df = pd.DataFrame(st.session_state.results)

        st.subheader("Performance Results")

        st.dataframe(result_df, use_container_width=True)

        fig, ax = plt.subplots(figsize=(9, 4))

        ax.plot(
            result_df["Input Size"],
            result_df["Merge Sort (ms)"],
            marker="o",
            label="Merge Sort"
        )

        ax.plot(
            result_df["Input Size"],
            result_df["Knapsack DP (ms)"],
            marker="s",
            label="Knapsack DP"
        )

        ax.set_xlabel("Number of Parcels")
        ax.set_ylabel("Execution Time (ms)")
        ax.set_title("Algorithm Runtime Comparison")
        ax.legend()
        ax.grid(True)

        st.pyplot(fig)

        st.download_button(
            "Download Results CSV",
            result_df.to_csv(index=False),
            "performance_results.csv",
            "text/csv"
        )

    st.divider()

    st.subheader("Algorithm Complexity")

    complexity = pd.DataFrame([
        ["Merge Sort", "O(n log n)"],
        ["0/1 Knapsack DP", "O(n × W)"],
        ["Dijkstra", "O((V+E) log V)"],
        ["Nearest Neighbor", "O(V²) distance operations"]
    ], columns=["Algorithm", "Time Complexity"])

    st.dataframe(complexity, use_container_width=True)


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown(
    "**IntelliCourier | Intelligent Courier Planning System**"
)

st.caption("Python Capstone Project | Sorting, Dynamic Programming, Graphs and Approximation")
