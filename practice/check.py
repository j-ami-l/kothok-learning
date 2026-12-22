"""Check your exercises.

python3 practice/check.py              all labs, short
python3 practice/check.py auth         one lab, with details
python3 practice/check.py auth --solution   run the checks on the solution
"""

import importlib.util
import inspect
import sys
import warnings
from pathlib import Path

HERE = Path(__file__).parent
LEVELS = ["🟢", "🟡", "🔴"]
# An unfinished async exercise leaves unused coroutines behind
warnings.filterwarnings("ignore", message="coroutine")


def load(path: Path):
    spec = importlib.util.spec_from_file_location(f"{path.parent.name}_{path.stem}", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def run_lab(lab: Path, use_solution: bool) -> list[tuple[str, str, str]]:
    checks = load(lab / "checks.py")
    module = load(lab / ("solution.py" if use_solution else "exercise.py"))
    results = []
    for name, check in inspect.getmembers(checks, inspect.isfunction):
        if not name.startswith("check_"):
            continue
        line = check.__code__.co_firstlineno
        try:
            check(module)
            results.append((line, name[6:], "✓", ""))
        except NotImplementedError:
            results.append((line, name[6:], "·", "not started"))
        except AssertionError as error:
            results.append((line, name[6:], "✗", str(error) or "wrong answer"))
        except Exception as error:
            results.append((line, name[6:], "✗", f"{type(error).__name__}: {error}"))
    return [r[1:] for r in sorted(results)]


def main() -> int:
    names = [a for a in sys.argv[1:] if not a.startswith("--")]
    use_solution = "--solution" in sys.argv
    labs = [HERE / n for n in names] or sorted(p.parent for p in HERE.glob("*/checks.py"))
    failed = False
    for lab in labs:
        if not (lab / "checks.py").exists():
            print(f"No lab called {lab.name}. Run without a name to see them all.")
            return 2
        results = run_lab(lab, use_solution)
        failed |= any(mark == "✗" for _, mark, _ in results)
        if names:
            print(f"\n{lab.name}: edit practice/{lab.name}/exercise.py")
            for level, (name, mark, why) in zip(LEVELS, results):
                print(f"  {mark} {level} {name}" + (f"\n      {why}" if why else ""))
        else:
            print(f"  {' '.join(mark for _, mark, _ in results)}   {lab.name}")
    if not names:
        print("\n  ✓ done   ✗ wrong   · not started      Details: python3 practice/check.py <lab>")
    return 1 if failed else 0


sys.exit(main())
