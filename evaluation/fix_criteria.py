import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PATH = BASE_DIR / "test_cases.json"

with open(PATH, encoding="utf-8") as file:
    cases = json.load(file)

for case in cases:

    if case["id"] in ["A01", "A03"]:

        case["contains"] = [
            "no especifica|"
            "no se especifica|"
            "no encontré|"
            "no dispongo|"
            "no indica|"
            "no proporciona|"
            "no se menciona|"
            "no está especificado|"
            "no hay información|"
            "no se encuentra|"
            "no tengo información|"
            "no menciona|"
            "información insuficiente|"
            "no cuento con información|"
            "no está disponible"
        ]

        print(f"Criterio actualizado: {case['id']}")

    if case["id"] == "A03":

        case["forbidden_sources"] = ["D02", "D03"]

with open(PATH, "w", encoding="utf-8") as file:

    json.dump(
        cases,
        file,
        ensure_ascii=False,
        indent=2
    )

print("Archivo actualizado correctamente.")