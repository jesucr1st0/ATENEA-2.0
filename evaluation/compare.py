import json
from pathlib import Path
from evaluate import evaluate_case

BASE_DIR = Path(__file__).resolve().parent


def load_json(path):

    with open(path, encoding="utf-8") as file:
        return json.load(file)


cases = load_json(BASE_DIR / "test_cases.json")

cases_by_id = {
    case["id"]: case
    for case in cases
}

original = load_json(
    BASE_DIR / "results_v1" / "evaluation_results.json"
)

revised = load_json(
    BASE_DIR / "results_v2" / "evaluation_results.json"
)


def rescore(results):

    rescored = []

    for item in results:

        case = cases_by_id[item["id"]]

        duplicate_status = (
            409
            if item["checks"].get("duplicate_blocked") is True
            else None
        )

        checks = evaluate_case(
            case,
            item["final_result"],
            item["initial_result"],
            duplicate_status
        )

        if item.get("error"):
            checks["request_success"] = False

        if item["checks"].get("unexpected_approval") is False:
            checks["unexpected_approval"] = False

        rescored.append({
            "id": item["id"],
            "passed": all(checks.values()),
            "checks": checks,
            "failed_checks": [
                key for key, value in checks.items()
                if not value
            ]
        })

    return rescored


def show(label, items):

    total = len(items)
    passed = sum(item["passed"] for item in items)

    print(
        f"{label}: "
        f"{passed}/{total} "
        f"({passed / total:.2%})"
    )


def save_json(path, data):

    with open(path, "w", encoding="utf-8") as file:

        json.dump(
            data,
            file,
            ensure_ascii=False,
            indent=2
        )


rescored_v1 = rescore(original)
rescored_v2 = rescore(revised)

print("=" * 65)
print("COMPARACIÓN CONTROLADA - ATENEA 2.0")
print("=" * 65)

show("V1 con evaluador original", original)
show("V1 con evaluador corregido", rescored_v1)
show("V2 con evaluador corregido", rescored_v2)

for version, results in [
    ("V1", rescored_v1),
    ("V2", rescored_v2)
]:

    print(f"\nFallos de {version}:")

    failures = [
        item for item in results
        if not item["passed"]
    ]

    if not failures:
        print("Ninguno")

    for item in failures:
        print(item["id"], item["failed_checks"])


save_json(
    BASE_DIR / "results_v1" / "rescored.json",
    rescored_v1
)

save_json(
    BASE_DIR / "results_v2" / "rescored.json",
    rescored_v2
)