def INSERT_TEMPLATE(table: str, fields: list[str]):
    return """
INSERT INTO 
LISTINGS 
    ()
VALUES 
    :1
ON CONFLICT DO NOTHING
"""
