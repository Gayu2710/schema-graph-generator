from sqlalchemy import create_engine, inspect
from sqlalchemy.exc import SQLAlchemyError


def extract_schema(db_config):
    """
    Extract tables, columns, PKs, and FKs from PostgreSQL
    """
    try:
        engine = create_engine(
            f"postgresql://{db_config.username}:"
            f"{db_config.password}@"
            f"{db_config.host}:"
            f"{db_config.port}/"
            f"{db_config.database}"
        )

        inspector = inspect(engine)
        schema_data = {"tables": []}

        for table_name in inspector.get_table_names():
            columns = inspector.get_columns(table_name)
            pk = inspector.get_pk_constraint(table_name)
            fks = inspector.get_foreign_keys(table_name)

            table_info = {
                "table_name": table_name,
                "columns": [
                    {
                        "name": col["name"],
                        "type": str(col["type"])
                    } for col in columns
                ],
                "primary_key": pk.get("constrained_columns", []),
                "foreign_keys": [
                    {
                        "column": fk["constrained_columns"],
                        "references_table": fk["referred_table"],
                        "references_column": fk["referred_columns"]
                    } for fk in fks
                ]
            }

            schema_data["tables"].append(table_info)

        return schema_data

    except SQLAlchemyError as e:
        raise RuntimeError(f"Database error: {str(e)}")
