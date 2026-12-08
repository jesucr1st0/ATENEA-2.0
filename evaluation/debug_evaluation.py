import json
from pathlib import Path
from evaluate import normalize, matches

BASE_DIR = Path(__file__).resolve().parent

with open(
    BASE_DIR / "test_cases.json",
    encoding="utf-8"
) as file:
    cases = json.load(file)

with open(
    BASE_DIR / "results_v1" / "evaluation_results.json",
    encoding="utf-8"
) as file:
    results = json.load(file)

for case in cases:

    if case["id"] not in ["A01", "A03"]:
        continue

    result = next(
        item for item in results
        if item["id"] == case["id"]
    )

    response = result["final_result"]["response"]

    print("=" * 60)
    print("CASO:", case["id"])
    print("Respuesta:", response)
    print("Respuesta normalizada:", normalize(response))
    print("Criterios:", case["contains"])

    print(
        "Coincidencia directa:",
        matches(response, "no tengo información")
    )

    for expression in case["contains"]:

        print(
            "Coincidencia con el criterio:",
            matches(response, expression)
        )