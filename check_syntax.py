import ast
from pathlib import Path

root = Path(__file__).resolve().parent
python_files = [root / "app.py"] + list((root / "config").glob("*.py")) + list((root / "src").glob("*.py"))
for path in python_files:
    ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
print(f"Syntax check passed for {len(python_files)} Python files.")
