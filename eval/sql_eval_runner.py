from app.services.sql_analyzer import analyze_error, infer_concepts
from app.services.sql_executor import execute_in_sandbox


def run_eval() -> None:
    schema = "CREATE TABLE t(id INTEGER, v INTEGER);"
    seed = "INSERT INTO t(id, v) VALUES (1, 10), (2, 20), (3, 30);"

    tests = [
        ("SELECT COUNT(*) AS c FROM t;", True),
        ("SELECT id, COUNT(*) FROM t;", False),
        ("SELECT * FROM missing_table;", False),
    ]

    passed = 0
    for sql, expected_ok in tests:
        try:
            execute_in_sandbox(schema, seed, sql)
            ok = True
            err = None
        except Exception as ex:
            ok = False
            err = str(ex)

        _ = infer_concepts(sql)
        _ = analyze_error(err)
        if ok == expected_ok:
            passed += 1

    print(f"Evaluation complete: {passed}/{len(tests)} checks passed")


if __name__ == "__main__":
    run_eval()
