import psycopg2

DB_NAME = "task5"
DB_USER = "ruzaliia"
DB_PASSWORD = "MY_PASSWORD"
DB_HOST = "localhost"
DB_PORT = 5432

TABLE_NAME = "notes"
ALLOWED_FIELDS = {"title", "content"}


def get_conn():
    return psycopg2.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT,
    )


def create(**fields):
    data = {k: v for k, v in fields.items() if k in ALLOWED_FIELDS}
    if not data:
        raise ValueError("no fields")

    cols = ", ".join(data.keys())
    placeholders = ", ".join(["%s"] * len(data))
    vals = list(data.values())

    sql = f"INSERT INTO {TABLE_NAME} ({cols}) VALUES ({placeholders}) RETURNING id"

    conn = get_conn()
    cur = conn.cursor()
    cur.execute(sql, vals)
    new_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return new_id


def read_all():
    sql = f"SELECT * FROM {TABLE_NAME} ORDER BY id"

    conn = get_conn()
    cur = conn.cursor()
    cur.execute(sql)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


def update(record_id, fields):
    if not isinstance(fields, dict) or not fields:
        raise ValueError("fields must be dict")

    data = {k: v for k, v in fields.items() if k in ALLOWED_FIELDS}
    if not data:
        raise ValueError("no allowed fields")

    set_sql = ", ".join([f"{k} = %s" for k in data.keys()])
    vals = list(data.values()) + [record_id]

    sql = f"UPDATE {TABLE_NAME} SET {set_sql} WHERE id = %s"

    conn = get_conn()
    cur = conn.cursor()
    cur.execute(sql, vals)
    cnt = cur.rowcount
    conn.commit()
    cur.close()
    conn.close()
    return cnt


def delete(record_id):
    sql = f"DELETE FROM {TABLE_NAME} WHERE id = %s"

    conn = get_conn()
    cur = conn.cursor()
    cur.execute(sql, (record_id,))
    cnt = cur.rowcount
    conn.commit()
    cur.close()
    conn.close()
    return cnt


if __name__ == "__main__":
    new_id = create(title="test", content="hello")
    print("created:", new_id)

    print("all:", read_all())

    print("updated:", update(new_id, {"content": "updated"}))
    print("all:", read_all())

    print("deleted:", delete(new_id))
    print("all:", read_all())
