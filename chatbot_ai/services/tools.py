import ast
import math
from datetime import datetime
from zoneinfo import ZoneInfo


class SafeEval(ast.NodeVisitor):
    """
    Safe evaluator for basic math expressions.
    Allowed:
      - +, -, *, /, %, **, //, unary +/-
      - numbers
      - parentheses
      - selected math functions/constants
    """

    ALLOWED_FUNCTIONS = {
        "sqrt": math.sqrt,
        "sin": math.sin,
        "cos": math.cos,
        "tan": math.tan,
        "log": math.log,      # log(x[, base])
        "log10": math.log10,
        "exp": math.exp,
        "abs": abs,
        "round": round,
        "floor": math.floor,
        "ceil": math.ceil,
    }

    ALLOWED_NAMES = {
        "pi": math.pi,
        "e": math.e,
    }

    ALLOWED_BINOPS = (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Mod, ast.Pow, ast.FloorDiv)
    ALLOWED_UNARYOPS = (ast.UAdd, ast.USub)

    def visit(self, node):
        if isinstance(node, ast.Expression):
            return self.visit(node.body)

        if isinstance(node, ast.Constant):  # Python 3.8+
            if isinstance(node.value, (int, float)):
                return node.value
            raise ValueError("Only numeric constants are allowed.")

        if isinstance(node, ast.Num):  # backward compatibility
            return node.n

        if isinstance(node, ast.BinOp):
            if not isinstance(node.op, self.ALLOWED_BINOPS):
                raise ValueError("Operator not allowed.")
            left = self.visit(node.left)
            right = self.visit(node.right)
            return self._apply_binop(node.op, left, right)

        if isinstance(node, ast.UnaryOp):
            if not isinstance(node.op, self.ALLOWED_UNARYOPS):
                raise ValueError("Unary operator not allowed.")
            val = self.visit(node.operand)
            return +val if isinstance(node.op, ast.UAdd) else -val

        if isinstance(node, ast.Name):
            if node.id in self.ALLOWED_NAMES:
                return self.ALLOWED_NAMES[node.id]
            raise ValueError(f"Name '{node.id}' is not allowed.")

        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name):
                raise ValueError("Only direct function calls are allowed.")
            func_name = node.func.id
            if func_name not in self.ALLOWED_FUNCTIONS:
                raise ValueError(f"Function '{func_name}' is not allowed.")
            args = [self.visit(arg) for arg in node.args]
            return self.ALLOWED_FUNCTIONS[func_name](*args)

        raise ValueError("Unsupported expression.")

    @staticmethod
    def _apply_binop(op, left, right):
        if isinstance(op, ast.Add):
            return left + right
        if isinstance(op, ast.Sub):
            return left - right
        if isinstance(op, ast.Mult):
            return left * right
        if isinstance(op, ast.Div):
            return left / right
        if isinstance(op, ast.Mod):
            return left % right
        if isinstance(op, ast.Pow):
            return left ** right
        if isinstance(op, ast.FloorDiv):
            return left // right
        raise ValueError("Unsupported binary operation.")


def calculator(expression: str) -> str:
    """
    Evaluate a math expression safely and return a string result.
    """
    try:
        tree = ast.parse(expression, mode="eval")
        result = SafeEval().visit(tree)

        # prettify: avoid long float noise
        if isinstance(result, float):
            result = round(result, 10)
            if result.is_integer():
                result = int(result)

        return str(result)
    except Exception as e:
        return f"Error: Invalid expression. Details: {e}"


def get_current_time(timezone: str = "Asia/Kolkata") -> str:
    """
    Return current date-time in a given timezone.
    """
    try:
        now = datetime.now(ZoneInfo(timezone))
        return now.strftime("%Y-%m-%d %H:%M:%S %Z")
    except Exception:
        now = datetime.now(ZoneInfo("UTC"))
        return f"{now.strftime('%Y-%m-%d %H:%M:%S %Z')} (fallback from invalid timezone)"