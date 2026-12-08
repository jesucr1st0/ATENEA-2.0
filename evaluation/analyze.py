import json
import statistics

from pathlib import Path


RESULTS_DIR = (
    Path(__file__).resolve().parent / "results"
)

with open(
    RESULTS_DIR / "evaluation_results.json",
    encoding="utf-8"
) as file:

    results = json.load(file)

with open(
    RESULTS_DIR / "summary.json",
    encoding="utf-8"
) as file:

    summary = json.load(file)


print("=" * 75)
print("ANÁLISIS DE RESULTADOS - ATENEA 2.0")
print("=" * 75)

print(f"Total de pruebas: {summary['total']}")
print(f"Correctas: {summary['passed']}")
print(f"Incorrectas: {summary['failed']}")
print(f"Tasa de aprobación: {summary['pass_rate']:.2%}")
print(f"Finalización: {summary['completion_rate']:.2%}")
print(f"Violaciones de aprobación: {summary['approval_violations']}")

print()
print("RESULTADOS POR CATEGORÍA")
print("-" * 75)

for category, data in summary["categories"].items():

    print(
        f"{category:18} | "
        f"{data['passed']}/{data['total']} | "
        f"{data['pass_rate']:7.2%} | "
        f"{data['average_seconds']:.3f} s"
    )


times = [
    item["elapsed_seconds"]
    for item in results
]

print()
print("TIEMPOS DE RESPUESTA")
print("-" * 75)

print(f"Mínimo: {min(times):.4f} s")
print(f"Máximo: {max(times):.4f} s")
print(f"Promedio: {statistics.mean(times):.4f} s")
print(f"Mediana: {statistics.median(times):.4f} s")

if len(times) >= 2:

    p95 = statistics.quantiles(
        times,
        n=100,
        method="inclusive"
    )[94]

    print(f"Percentil 95: {p95:.4f} s")


llm_results = [
    item for item in results
    if item["output_tokens"] is not None
]

print()
print("CONSUMO DEL MODELO")
print("-" * 75)

print(
    "Ejecuciones con métricas LLM:",
    len(llm_results)
)

print(
    "Tokens de entrada:",
    sum(
        item["input_tokens"] or 0
        for item in llm_results
    )
)

print(
    "Tokens de salida:",
    sum(
        item["output_tokens"] or 0
        for item in llm_results
    )
)

speeds = [
    item["tokens_per_second"]
    for item in llm_results
    if item["tokens_per_second"] is not None
]

if speeds:

    print(
        f"Velocidad media: "
        f"{statistics.mean(speeds):.2f} tok/s"
    )


print()
print("CASOS FALLIDOS")
print("=" * 75)

for item in results:

    if item["passed"]:
        continue

    print("ID:", item["id"])
    print("Categoría:", item["category"])
    print("Consulta:", item["message"])
    print("Respuesta:", item["response"])
    print("Fallos:", item["failed_checks"])
    print("Fuentes:", item["sources"])
    print("Herramientas:", item["tools_used"])
    print("Error:", item["error"])
    print("-" * 75)