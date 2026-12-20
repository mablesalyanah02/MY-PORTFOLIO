from flask import Blueprint, render_template, request, session
graph_bp = Blueprint("graph", __name__)

def get_graph():
    if "graph_data" not in session:
        session["graph_data"] = {}

    if "graph_directed" not in session:
        session["graph_directed"] = False

    return session["graph_data"]


@graph_bp.route("/graph", methods=["GET", "POST"])
def graph():
    graph_data = get_graph()
    directed = session.get("graph_directed", False)
    message = "Your Graph is ready."
    error = ""

    if request.method == "POST":
        action = request.form.get("action")

        if action == "add_vertex":
            vertex = request.form.get("vertex", "").strip()

            if not vertex:
                error = "Please enter a vertex."
            elif vertex in graph_data:
                error = "Vertex already exists."
            else:
                graph_data[vertex] = {}
                message = f"Vertex {vertex} added successfully."

        elif action == "remove_vertex":
            vertex = request.form.get("vertex", "").strip()

            if vertex not in graph_data:
                error = "Vertex not found."
            else:
                del graph_data[vertex]

                for connections in graph_data.values():
                    connections.pop(vertex, None)

                message = f"Vertex {vertex} removed successfully."

        elif action == "add_edge":
            source = request.form.get("source", "").strip()
            destination = request.form.get("destination", "").strip()
            weight_input = request.form.get("weight", "1").strip()
            directed = request.form.get("directed") == "true"

            try:
                weight = float(weight_input)

                if weight.is_integer():
                    weight = int(weight)

                if source not in graph_data or destination not in graph_data:
                    error = "Both vertices must exist before adding an edge."
                elif source == destination:
                    error = "A vertex cannot connect to itself."
                else:
                    graph_data[source][destination] = weight

                    if not directed:
                        graph_data[destination][source] = weight

                    session["graph_directed"] = directed
                    message = "Edge added successfully."

            except ValueError:
                error = "Please enter a valid edge weight."

        elif action == "remove_edge":
            source = request.form.get("source", "").strip()
            destination = request.form.get("destination", "").strip()

            if source not in graph_data or destination not in graph_data:
                error = "Vertex not found."
            elif destination not in graph_data[source]:
                error = "Edge does not exist."
            else:
                graph_data[source].pop(destination, None)
                graph_data[destination].pop(source, None)
                message = "Edge removed successfully."

        elif action == "load_example":
            graph_data = {
                "A": {"B": 5, "C": 3},
                "B": {"A": 5, "D": 4},
                "C": {"A": 3, "D": 2, "E": 6},
                "D": {"B": 4, "C": 2, "E": 1},
                "E": {"C": 6, "D": 1}
            }
            session["graph_directed"] = False
            message = "Sample graph loaded successfully."

        elif action == "clear":
            graph_data = {}
            session["graph_directed"] = False
            message = "Graph cleared successfully."

        session["graph_data"] = graph_data

    vertices = list(graph_data.keys())
    edges = []

    for source, connections in graph_data.items():
        for destination, weight in connections.items():
            if session.get("graph_directed", False):
                edges.append({
                    "source": source,
                    "destination": destination,
                    "weight": weight
                })
            elif source < destination:
                edges.append({
                    "source": source,
                    "destination": destination,
                    "weight": weight
                })

    return render_template(
        "graph.html",
        graph_data=graph_data,
        vertices=vertices,
        edges=edges,
        total_vertices=len(vertices),
        total_edges=len(edges),
        directed=session.get("graph_directed", False),
        message=message,
        error=error
    )