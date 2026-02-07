from neo4j import GraphDatabase
from loguru import logger


class Neo4jClient:

    def __init__(self, uri, user, password):
        self.driver = GraphDatabase.driver(uri, auth=(user, password))

    def close(self):
        self.driver.close()

    # -----------------------------------------
    # Create schema graph (tables, columns, FK)
    # -----------------------------------------
    def create_schema_graph(self, schema):

        with self.driver.session() as session:

            # Create Table nodes
            for table in schema["tables"]:
                session.run(
                    """
                    MERGE (t:Table {name: $table_name})
                    """,
                    table_name=table["table_name"]
                )

            # Create Column nodes and HAS_COLUMN relationships
            for table in schema["tables"]:
                for col in table["columns"]:
                    session.run(
                        """
                        MATCH (t:Table {name: $table_name})
                        MERGE (c:Column {name: $column_name, table: $table_name})
                        MERGE (t)-[:HAS_COLUMN]->(c)
                        """,
                        table_name=table["table_name"],
                        column_name=col["name"]
                    )

            # Create FK_TO relationships between columns
            for table in schema["tables"]:
                for fk in table["foreign_keys"]:

                    from_columns = fk["column"]
                    to_columns = fk["references_column"]

                    if not from_columns or not to_columns:
                        continue

                    for i in range(min(len(from_columns), len(to_columns))):
                        session.run(
                            """
                            MATCH (src:Column {name: $from_col, table: $from_table})
                            MATCH (dst:Column {name: $to_col, table: $to_table})
                            MERGE (src)-[:FK_TO]->(dst)
                            """,
                            from_col=from_columns[i],
                            from_table=table["table_name"],
                            to_col=to_columns[i],
                            to_table=fk["references_table"]
                        )

        logger.info("Schema graph created in Neo4j")

    # -----------------------------------------
    # Graph summary
    # -----------------------------------------
    def get_graph_summary(self):

        with self.driver.session() as session:

            table_count = session.run(
                "MATCH (t:Table) RETURN count(t) AS c"
            ).single()["c"]

            column_count = session.run(
                "MATCH (c:Column) RETURN count(c) AS c"
            ).single()["c"]

            fk_count = session.run(
                "MATCH ()-[r:FK_TO]->() RETURN count(r) AS c"
            ).single()["c"]

            return {
                "tables": table_count,
                "columns": column_count,
                "foreign_keys": fk_count
            }

    # -----------------------------------------
    # Export graph as JSON
    # -----------------------------------------
    def export_graph(self):

        with self.driver.session() as session:

            tables = []

            result = session.run(
                """
                MATCH (t:Table)
                OPTIONAL MATCH (t)-[:HAS_COLUMN]->(c:Column)
                WITH t, collect(c.name) AS columns
                RETURN t.name AS table, columns
                """
            )

            for record in result:
                tables.append({
                    "table": record["table"],
                    "columns": record["columns"]
                })

            fks = []

            fk_result = session.run(
                """
                MATCH (c1:Column)-[:FK_TO]->(c2:Column)
                RETURN
                    c1.table AS from_table,
                    c1.name AS from_column,
                    c2.table AS to_table,
                    c2.name AS to_column
                """
            )

            for record in fk_result:
                fks.append({
                    "from_table": record["from_table"],
                    "from_column": record["from_column"],
                    "to_table": record["to_table"],
                    "to_column": record["to_column"]
                })

            return {
                "tables": tables,
                "foreign_keys": fks
            }
