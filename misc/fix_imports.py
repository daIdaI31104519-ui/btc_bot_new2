import ast
import os
from pathlib import Path
import shutil

ROOT = Path(__file__).parent

print("=" * 60)
print(" BTC Import Fixer Ver2 ")
print("=" * 60)

# --------------------------
# backup
# --------------------------
backup = ROOT / "_backup_before_import_fix"

if not backup.exists():
    shutil.copytree(ROOT, backup, dirs_exist_ok=True)
    print("Backup:", backup)

# --------------------------
# python files
# --------------------------
py_files = list(ROOT.rglob("*.py"))

# --------------------------
# filename index
# --------------------------
file_index = {}

for f in py_files:

    if "_backup_before_import_fix" in str(f):
        continue

    file_index[f.stem] = f

print("Python Files:", len(file_index))

# --------------------------
# fix
# --------------------------
fixed = 0

for file in py_files:

    if "_backup_before_import_fix" in str(file):
        continue

    text = file.read_text(
        encoding="utf-8",
        errors="ignore"
    )

    lines = text.splitlines()

    changed = False

    for i, line in enumerate(lines):

        s = line.strip()

        if not s.startswith("from "):
            continue

        try:

            module = s.split()[1]

        except:

            continue

        # --------------------------
        # self import
        # --------------------------

        if module == file.stem:

            print("SELF:", file.name)

            lines[i] = ""

            changed = True

            continue

        # --------------------------
        # already package
        # --------------------------

        if "." in module:

            continue

        # --------------------------
        # search
        # --------------------------

        if module in file_index:

            target = file_index[module]

            rel = target.parent.relative_to(ROOT)

            package = str(rel).replace("\\", ".")

            newline = line.replace(
                f"from {module}",
                f"from {package}.{module}"
            )

            if newline != line:

                print()

                print(file.name)

                print(" OLD:", line)

                print(" NEW:", newline)

                lines[i] = newline

                changed = True

        else:

            print()

            print("NOT FOUND:", module)

        # --------------------------

    if changed:

        file.write_text(
            "\n".join(lines),
            encoding="utf-8"
        )

        fixed += 1

print()

print("=" * 60)

print("Fixed Files :", fixed)

print("Done")