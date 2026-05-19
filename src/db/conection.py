import oracledb

def connect(user, password, dsn):
    try:
        conn = oracledb.connect(
            user=user,
            password=password,
            dsn=dsn
        )
        return conn
    except Exception as e:
        print(f"Error connecting to database: {e}")
        return None

def get_cursor(connection):
    return connection.cursor()

def execute_query(connection, cursor, query, params=None):
    try:
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        connection.commit()
        return cursor
    except Exception as e:
        print(f"Error executing query: {e}")
        connection.rollback()
        return None

def print_results(cursor, limit=10):
    if cursor:
        for row in cursor.fetchmany(limit):
            print(row)
        cursor.close()


