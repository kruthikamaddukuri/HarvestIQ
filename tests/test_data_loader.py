import duckdb


def test_duckdb_connection():
    connection = duckdb.connect(":memory:")
    result = connection.execute("SELECT 1").fetchone()

    assert result == (1,)

    connection.close()