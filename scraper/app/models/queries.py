from datetime import datetime

def INSERT_TEMPLATE(table: str, fields: list[str]):
    return f"""
INSERT INTO 
{table}
    ({','.join(fields)})
VALUES 
    ({','.join(['%s'] * len(fields))})
ON CONFLICT DO NOTHING
"""

def SELECT_WITH_CUTOFF(table: str, fields: list[str], cutoff_col: str):
    return f"""
SELECT
    {','.join(fields)}
FROM
    {table}
WHERE
    {cutoff_col} > %s
"""
