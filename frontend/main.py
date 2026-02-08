# main.py
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from neo4j import GraphDatabase

# ---------------- Environment Variables ----------------
NEO4J_URI = os.getenv("NEO4J_URI")
NEO4J_USERNAME = os.getenv("NEO4J_USERNAME")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")

if not NEO4J_URI or not NEO4J_USERNAME or not NEO4J_PASSWORD:
    raise ValueError("Please set all required Neo4j environment variables!")

# ---------------- Neo4j Driver ----------------
driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USERNAME, NEO4J_PASSWORD))

# ---------------- FastAPI App ----------------
app = FastAPI(title="Graph Map Generator")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # allow all origins (for testing)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------- Endpoints ----------------
@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/graph/export")
def export_graph():
    nodes = []
    edges = []

    with driver.session() as session:
        # Fetch nodes
        result = session.run("MATCH (n) RETURN n")
        for record in result:
            node = record["n"]
            nodes.append({"id": node.id, "labels": list(node.labels), **dict(node)})

        # Fetch relationships
        result = session.run("MATCH (a)-[r]->(b) RETURN a,r,b")
        for record in result:
            rel = record["r"]
            start = record["a"].id
            end = record["b"].id
            edges.append({
                "id": rel.id,
                "type": rel.type,
                "start": start,
                "end": end,
                **dict(rel)
            })

    return {"nodes": nodes, "edges": edges}

# Optional: Root endpoint
@app.get("/")
def root():
    return {"message": "Graph Map Generator API is running!"}

