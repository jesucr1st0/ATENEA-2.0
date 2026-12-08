import ast
import math
import operator
import re

from pydantic import BaseModel, Field, ConfigDict


class CalculatorArgs(BaseModel):

    model_config = ConfigDict(extra="forbid")

    expression: str = Field(
        min_length=1,
        max_length=150
    )


OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow
}


def normalize_expression(expression: str) -> str:

    expression = expression.replace("×", "*")
    expression = expression.replace("÷", "/")
    expression = expression.replace("−", "-")

    return expression.strip()


def validate_number(value):

    if type(value) not in (int, float):
        raise ValueError("Tipo numérico no permitido.")

    if abs(value) > 1e12:
        raise ValueError("Valor fuera del límite permitido.")

    if not math.isfinite(value):
        raise ValueError("Resultado no finito.")

    return value


def evaluate_node(node):

    if isinstance(node, ast.Constant):

        return validate_number(node.value)

    if isinstance(node, ast.UnaryOp):

        value = evaluate_node(node.operand)

        if isinstance(node.op, ast.UAdd):
            return value

        if isinstance(node.op, ast.USub):
            return -value

        raise ValueError("Operador unario no permitido.")

    if isinstance(node, ast.BinOp):

        left = evaluate_node(node.left)
        right = evaluate_node(node.right)

        operation = type(node.op)

        if operation not in OPERATORS:
            raise ValueError("Operación no permitida.")

        if operation == ast.Pow:

            if abs(right) > 10 or abs(left) > 1e6:
                raise ValueError("Potencia fuera de los límites.")

        result = OPERATORS[operation](left, right)

        return validate_number(result)

    raise ValueError("Expresión no permitida.")


def calculate(expression: str) -> dict:

    try:

        args = CalculatorArgs(expression=expression)

        normalized = normalize_expression(
            args.expression
        )

        tree = ast.parse(normalized, mode="eval")

        if len(list(ast.walk(tree))) > 50:
            raise ValueError("Expresión demasiado compleja.")

        result = evaluate_node(tree.body)

        return {
            "success": True,
            "tool": "calculator",
            "expression": normalized,
            "result": result
        }

    except ZeroDivisionError:

        return {
            "success": False,
            "tool": "calculator",
            "error": "No es posible dividir entre cero."
        }

    except (
        ValueError,
        SyntaxError,
        TypeError,
        OverflowError
    ) as error:

        return {
            "success": False,
            "tool": "calculator",
            "error": str(error)
        }