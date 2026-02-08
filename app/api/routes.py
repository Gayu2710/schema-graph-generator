from fastapi import APIRouter, HTTPException

from app.core.config import DatabaseConfig, Neo4jConfig
from app.db.schema_extractor import extract_schema
from app.graph.neo4j_client import Neo4jClient
from app.slm.query_engine import SimpleQueryEngine

router = APIRouter()


@router.get("/health")
def health_check():
    return {
        "status": "UP",
        "service": "schema-graph-generator"
    }


@router.post("/schema/extract")
def extract_db_schema(config: DatabaseConfig):

    try:
        schema = extract_schema(config)
        return schema

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/graph/create")
def create_graph(config: DatabaseConfig):

    try:
        schema = extract_schema(config)

        neo4j = Neo4jClient(
            Neo4jConfig.uri,
            Neo4jConfig.username,
            Neo4jConfig.password
        )

        neo4j.create_schema_graph(schema)
        neo4j.close()

        return {"status": "Graph created successfully"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/graph/summary")
def graph_summary():

    try:
        neo4j = Neo4jClient(
            Neo4jConfig.uri,
            Neo4jConfig.username,
            Neo4jConfig.password
        )

        result = neo4j.get_graph_summary()
        neo4j.close()

        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/graph/export")
def export_graph():

    try:
        neo4j = Neo4jClient(
            Neo4jConfig.uri,
            Neo4jConfig.username,
            Neo4jConfig.password
        )

        data = neo4j.export_graph()
        neo4j.close()

        return data

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
#@router.post("/graph/query")

#def query_graph(payload: dict):

    try:
        question = payload.get("question")

        if not question:
            raise HTTPException(status_code=400, detail="Missing question")

        neo4j = Neo4jClient(
            Neo4jConfig.uri,
            Neo4jConfig.username,
            Neo4jConfig.password
        )

        graph_json = neo4j.export_graph()
        neo4j.close()

        engine = SimpleQueryEngine()
        result = engine.answer(graph_json, question)

        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
