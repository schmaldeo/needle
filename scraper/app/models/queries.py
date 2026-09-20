def INSERT_TEMPLATE(table: str, fields: list[str]):
    return f"""
INSERT INTO 
{table}
    ({','.join(fields)})
VALUES 
    ({','.join(['%s'] * len(fields))})
ON CONFLICT DO NOTHING
"""
