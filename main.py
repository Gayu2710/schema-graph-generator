from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from graph.neo4j_writer import get_driver, push_schema
from app.db.schema_extractor import extract_schema  # your real extractor

app = FastAPI(title="Graph Map Generator API")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

# --- Endpoint to run schema extraction + push to Neo4j ---
@app.post("/run")
def run_schema():
    """
    Extract schema from database (using env vars internally),
    push to Neo4j, return SLM summary
    """
    tables, foreign_keys = extract_schema()  # must read env internally

    push_schema(tables, foreign_keys)

    summary = f"Schema includes {len(tables)} tables and {len(foreign_keys)} foreign keys."

    return {
        "message": "Schema extracted and pushed to Neo4j",
        "summary": summary
    }

# --- Endpoint to return Neo4j graph data ---
@app.get("/graph_data")
def get_graph_data():
    driver = get_driver()
    nodes, edges = [], []

    with driver.session() as session:
        node_results = session.run("MATCH (n:Table) RETURN n.name AS name")
        for record in node_results:
            nodes.append({"name": record["name"]})

        edge_results = session.run(
            "MATCH (a:Table)-[:FOREIGN_KEY_TO]->(b:Table) RETURN a.name AS source, b.name AS target"
        )
        for record in edge_results:
            edges.append({"source": record["source"], "target": record["target"]})

    driver.close()
    return {"nodes": nodes, "edges": edges}

