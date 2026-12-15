"""Run the complete certificate from a clean Python 3.10+ interpreter."""
import ast
from pathlib import Path
import platform
import sys
from time import perf_counter_ns

LOCAL = {"verify_c5_layouts", "verify_long_odd_cycles"}
FILES = tuple(f"{name}.py" for name in sorted(LOCAL | {"verify_all"}))


def audit_sources():
    root = Path(__file__).resolve().parent
    imported = set()
    banned = {"float", "complex", "eval", "exec", "__import__"}
    for name in FILES:
        tree = ast.parse(root.joinpath(name).read_text(encoding="utf-8"), filename=name)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                assert node.level == 0 and node.module
                imported.add(node.module.split(".")[0])
            elif isinstance(node, ast.Constant):
                assert type(node.value).__name__ not in {"float", "complex"}
            elif isinstance(node, ast.BinOp):
                assert not isinstance(node.op, ast.Div)
            elif isinstance(node, (ast.Name, ast.Attribute)):
                assert (node.id if isinstance(node, ast.Name) else node.attr) not in banned
    assert imported <= sys.stdlib_module_names | LOCAL
    return ", ".join(sorted(imported - LOCAL))


def seconds(ns):
    return f"{ns // 1_000_000_000}.{ns % 1_000_000_000:09d}"


def main():
    start = perf_counter_ns()
    if sys.version_info < (3, 10) or sys.flags.optimize:
        raise RuntimeError("Use Python 3.10+ without -O or -OO.")
    sys.dont_write_bytecode = True
    imports = audit_sources()
    from verify_c5_layouts import verify as c5
    from verify_long_odd_cycles import verify as long_odd

    print(f"Python {platform.python_version()} ({platform.python_implementation()}, {platform.system()} {platform.machine()})")
    print(f"AST: stdlib only [{imports}]; 2 local modules; no floating-point syntax or calls")
    print("Module / case     States  Check        Result")
    witness = None
    for name, run in (("verify_c5_layouts", c5), ("verify_long_odd_cycles", long_odd)):
        before = perf_counter_ns()
        result = run()
        elapsed = perf_counter_ns() - before
        if name == "verify_long_odd_cycles":
            result, witness = result
        for case, states, check, detail in result:
            print(f"{case:<16} {states:>7}  {check:<12} {detail}")
        print(f"{name}: {seconds(elapsed)} s")
    rows, gale = witness
    print(f"P10/K=7 witness (omission masks): {rows}")
    print(f"P10/K=7 witness (integer Gale rows): {gale}")
    print(f"PASS: both paper certificates verified in {seconds(perf_counter_ns() - start)} s total")


if __name__ == "__main__":
    main()
