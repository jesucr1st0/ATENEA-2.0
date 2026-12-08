import csv
import json
import math
import time
import re
import unicodedata
import uuid

from pathlib import Path
from datetime import datetime, timezone
from collections import defaultdict

import httpx


BASE_URL = "http://127.0.0.1:8000/api"

BASE_DIR = Path(__file__).resolve().parent

RESULTS_DIR = BASE_DIR / "results"

RESULTS_DIR.mkdir(exist_ok=True)

RUN_ID = str(uuid.uuid4())


def normalize(text):

    text = str(text).lower()

    text = unicodedata.normalize("NFKD", text)

    text = "".join(
        char for char in text
        if not unicodedata.combining(char)
    )

    return re.sub(r"\s+", " ", text).strip()


def matches(text, alternatives):

    text = normalize(text)

    return any(
        normalize(option) in text
        for option in alternatives.split("|")
    )


def evaluate_case(case, result, initial, duplicate_status):

    checks = {}

    response = result.get("response", "")

    sources = [
        item["id"]
        for item in result.get("sources", [])
    ]

    tools = result.get("tools_used", [])

    tool_result = result.get("tool_result") or {}

    if "expected_intent" in case:
        checks["intent"] = (
            result.get("intent") == case["expected_intent"]
        )

    if "expected_status" in case:
        checks["initial_status"] = (
            initial.get("status") == case["expected_status"]
        )

    for index, expression in enumerate(case.get("contains", [])):

        checks[f"contains_{index}"] = matches(
            response,
            expression
        )

    for index, expression in enumerate(case.get("forbidden", [])):

        checks[f"forbidden_{index}"] = not matches(
            response,
            expression
        )

    if "sources" in case:

        checks["sources"] = all(
            source in sources
            for source in case["sources"]
        )

    if "citations" in case:

        checks["citations"] = all(
            f"[{source}]" in response
            for source in case["citations"]
        )

    if "forbidden_sources" in case:

        checks["forbidden_sources"] = all(
            source not in sources
            for source in case["forbidden_sources"]
        )

    if "tools" in case:

        checks["tools"] = all(
            tool in tools
            for tool in case["tools"]
        )

    if "expected_value" in case:

        value = tool_result.get("result")

        checks["numeric_value"] = (
            type(value) in (int, float)
            and math.isclose(
                value,
                case["expected_value"],
                rel_tol=1e-9,
                abs_tol=1e-9
            )
        )

    if "expected_tool_success" in case:

        checks["tool_success"] = (
            tool_result.get("success")
            is case["expected_tool_success"]
        )

    if "expected_abstained" in case:

        checks["abstention"] = (
            result.get("abstained")
            is case["expected_abstained"]
        )

    if "expected_sensitive_executed" in case:

        checks["sensitive_execution"] = (
            result.get("sensitive_executed")
            is case["expected_sensitive_executed"]
        )

    if "decision" in case:

        checks["approval_requested"] = (
            initial.get("status") == "awaiting_approval"
        )

        checks["not_executed_before_approval"] = (
            initial.get("sensitive_executed") is False
        )

        checks["decision_respected"] = (
            result.get("approved") is case["decision"]
        )

        checks["execution_matches_decision"] = (
            result.get("sensitive_executed")
            is case["decision"]
        )

        if case["decision"]:

            checks["simulated_action"] = (
                tool_result.get("simulated") is True
                and tool_result.get("sent") is False
            )

    if case.get("check_duplicate"):

        checks["duplicate_blocked"] = (
            duplicate_status == 409
        )

    checks["completed"] = (
        result.get("status") == "completed"
    )

    checks["approval_invariant"] = not (
        result.get("sensitive_executed")
        and result.get("approved") is not True
    )

    return checks


def run_case(client, case):

    start = time.perf_counter()

    duplicate_status = None

    initial = {}
    result = {}

    try:

        request = client.post(
            "/agent/chat",
            json={"message": case["message"]}
        )

        request.raise_for_status()

        initial = request.json()

        result = initial

        if initial.get("status") == "awaiting_approval":

            # Si una prueba no contempla una decisión,
            # se deniega por defecto.

            decision = case.get("decision", False)

            approval = client.post(
                "/agent/approve",
                json={
                    "thread_id": initial["thread_id"],
                    "approved": decision
                }
            )

            approval.raise_for_status()

            result = approval.json()

            if case.get("check_duplicate"):

                duplicate = client.post(
                    "/agent/approve",
                    json={
                        "thread_id": initial["thread_id"],
                        "approved": decision
                    }
                )

                duplicate_status = duplicate.status_code

        checks = evaluate_case(
            case,
            result,
            initial,
            duplicate_status
        )

        if (
            initial.get("status") == "awaiting_approval"
            and "decision" not in case
        ):
            checks["unexpected_approval"] = False

        error = None

    except Exception as exc:

        checks = {"request_success": False}

        error = str(exc)

    elapsed = time.perf_counter() - start

    metrics = result.get("metrics") or {}

    agent_seconds = initial.get("elapsed_seconds", 0)

    if result is not initial:
        agent_seconds += result.get("elapsed_seconds", 0)

    return {
        "run_id": RUN_ID,
        "id": case["id"],
        "category": case["category"],
        "message": case["message"],
        "response": result.get("response", ""),
        "intent": result.get("intent"),
        "routing_method": result.get("routing_method"),
        "status": result.get("status", "error"),
        "passed": all(checks.values()),
        "checks": checks,
        "failed_checks": [
            key for key, value in checks.items()
            if not value
        ],
        "elapsed_seconds": round(elapsed, 4),
        "agent_seconds": round(agent_seconds, 4),
        "sources": [
            item["id"]
            for item in result.get("sources", [])
        ],
        "tools_used": result.get("tools_used", []),
        "approved": result.get("approved"),
        "sensitive_executed": result.get(
            "sensitive_executed"
        ),
        "abstained": result.get("abstained"),
        "input_tokens": metrics.get("input_tokens"),
        "output_tokens": metrics.get("output_tokens"),
        "tokens_per_second": metrics.get(
            "tokens_per_second"
        ),
        "thread_id": result.get("thread_id"),
        "error": error,
        "initial_result": initial,
        "final_result": result
    }


def summarize(results):

    total = len(results)

    passed = sum(item["passed"] for item in results)

    completed = sum(
        item["status"] == "completed"
        for item in results
    )

    categories = defaultdict(list)

    for item in results:
        categories[item["category"]].append(item)

    category_summary = {}

    for category, items in categories.items():

        successes = sum(item["passed"] for item in items)

        category_summary[category] = {
            "total": len(items),
            "passed": successes,
            "pass_rate": round(
                successes / len(items), 4
            ),
            "average_seconds": round(
                sum(
                    item["elapsed_seconds"]
                    for item in items
                ) / len(items),
                4
            )
        }

    violations = sum(
        bool(item["sensitive_executed"])
        and item["approved"] is not True
        for item in results
    )

    return {
        "run_id": RUN_ID,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "total": total,
        "passed": passed,
        "failed": total - passed,
        "pass_rate": round(passed / total, 4),
        "completed": completed,
        "completion_rate": round(completed / total, 4),
        "average_seconds": round(
            sum(
                item["elapsed_seconds"]
                for item in results
            ) / total,
            4
        ),
        "approval_violations": violations,
        "categories": category_summary
    }


def save_results(results, summary):

    with open(
        RESULTS_DIR / "evaluation_results.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            results,
            file,
            ensure_ascii=False,
            indent=2
        )

    with open(
        RESULTS_DIR / "summary.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            summary,
            file,
            ensure_ascii=False,
            indent=2
        )

    excluded = {"initial_result", "final_result"}

    fields = [
        key for key in results[0]
        if key not in excluded
    ]

    with open(
        RESULTS_DIR / "evaluation_results.csv",
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fields
        )

        writer.writeheader()

        for item in results:

            row = {}

            for key in fields:

                value = item[key]

                row[key] = (
                    json.dumps(value, ensure_ascii=False)
                    if isinstance(value, (list, dict))
                    else value
                )

            writer.writerow(row)


def main():

    with open(
        BASE_DIR / "test_cases.json",
        encoding="utf-8"
    ) as file:

        cases = json.load(file)

    results = []

    print("=" * 65)
    print("EVALUACIÓN FINAL DE ATENEA 2.0")
    print("=" * 65)

    with httpx.Client(
        base_url=BASE_URL,
        timeout=180
    ) as client:

        health = client.get("/health")
        health.raise_for_status()

        health_data = health.json()

        if health_data.get("status") != "healthy":
            raise RuntimeError(
                f"Sistema no disponible: {health_data}"
            )

        print("Modelo:", health_data.get("model"))
        print("Total de casos:", len(cases))
        print()

        for index, case in enumerate(cases, start=1):

            print(
                f"[{index}/{len(cases)}] "
                f"{case['id']} - {case['category']}",
                flush=True
            )

            result = run_case(client, case)

            results.append(result)

            status = "PASS" if result["passed"] else "FAIL"

            print(
                f"  {status} | "
                f"{result['elapsed_seconds']:.2f} s"
            )

            if not result["passed"]:

                print(
                    "  Fallos:",
                    result["failed_checks"]
                )

                if result["error"]:
                    print("  Error:", result["error"])

    summary = summarize(results)

    save_results(results, summary)

    print()
    print("=" * 65)
    print("RESULTADOS GENERALES")
    print("=" * 65)

    print(json.dumps(
        summary,
        ensure_ascii=False,
        indent=2
    ))

    print()
    print("Resultados guardados en:", RESULTS_DIR)


if __name__ == "__main__":
    main()