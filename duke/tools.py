"""Built-in tools for Duke.

A tool is any function registered with @tool. Tools are called by name
with a single string argument and must return a string.
"""

import ast
import operator
from datetime import datetime, timezone

TOOLS = {}


def tool(name):
    """Register a function as a Duke tool."""
    def decorator(fn):
        TOOLS[name] = fn
        return fn
    return decorator


@tool("waktu")
def waktu(_arg: str) -> str:
    """Current time in WIB (Asia/Jakarta) and UTC."""
    now_utc = datetime.now(timezone.utc)
    wib = now_utc.astimezone(timezone.utc).timestamp() + 7 * 3600
    wib_dt = datetime.fromtimestamp(wib, tz=timezone.utc)
    return (
        f"Sekarang pukul {wib_dt.strftime('%H:%M:%S')} WIB "
        f"({now_utc.strftime('%H:%M:%S')} UTC), "
        f"{wib_dt.strftime('%A, %d %B %Y')}."
    )


@tool("hitung")
def hitung(expr: str) -> str:
    """Safely evaluate a simple arithmetic expression, e.g. hitung 12*8+5."""
    ops = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,
    }

    def _eval(node):
        if isinstance(node, ast.Expression):
            return _eval(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in ops:
            return ops[type(node.op)](_eval(node.left), _eval(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in ops:
            return ops[type(node.op)](_eval(node.operand))
        raise ValueError("ekspresi tidak didukung")

    try:
        result = _eval(ast.parse(expr.strip(), mode="eval"))
        return f"{expr.strip()} = {result}"
    except Exception as exc:  # noqa: BLE001 — report any bad input plainly
        return f"Tidak bisa menghitung {expr!r}: {exc}"


@tool("sapa")
def sapa(nama: str) -> str:
    """Greet someone by name."""
    nama = nama.strip() or "teman"
    return f"Halo {nama}! Duke di sini — ada yang bisa dibantu?"
