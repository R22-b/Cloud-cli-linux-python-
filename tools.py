from pathlib import Path

# ==========================================
# Luna AI controlled workspace
# ==========================================

ROOT = Path("/storage/emulated/0/LunaAI").resolve()


# ==========================================
# Security
# ==========================================

def safe_path(path):
    """
    Convert a user/AI path into a path inside LunaAI.
    Reject anything that escapes the workspace.
    """

    requested = Path(path)

    if requested.is_absolute():
        full_path = requested.resolve()
    else:
        full_path = (ROOT / requested).resolve()

    try:
        full_path.relative_to(ROOT)
    except ValueError:
        raise PermissionError(
            "Access denied: path is outside the LunaAI workspace."
        )

    return full_path


# ==========================================
# List files
# ==========================================

def list_files(path="."):
    directory = safe_path(path)

    if not directory.exists():
        raise FileNotFoundError(f"Directory not found: {path}")

    if not directory.is_dir():
        raise NotADirectoryError(f"Not a directory: {path}")

    return [
        {
            "name": item.name,
            "type": "directory" if item.is_dir() else "file"
        }
        for item in sorted(directory.iterdir())
    ]


# ==========================================
# Read file
# ==========================================

def read_file(path):
    file_path = safe_path(path)

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    if not file_path.is_file():
        raise IsADirectoryError(f"Not a file: {path}")

    return file_path.read_text(encoding="utf-8")


# ==========================================
# Create / overwrite file
# ==========================================

def create_file(path, content):
    file_path = safe_path(path)

    file_path.parent.mkdir(parents=True, exist_ok=True)

    file_path.write_text(
        content,
        encoding="utf-8"
    )

    return f"Created file: {file_path.relative_to(ROOT)}"


# ==========================================
# Edit file
# ==========================================

def edit_file(path, content):
    file_path = safe_path(path)

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    if not file_path.is_file():
        raise IsADirectoryError(f"Not a file: {path}")

    file_path.write_text(
        content,
        encoding="utf-8"
    )

    return f"Updated file: {file_path.relative_to(ROOT)}"


# ==========================================
# Create folder
# ==========================================

def create_folder(path):
    directory = safe_path(path)

    directory.mkdir(
        parents=True,
        exist_ok=True
    )

    return f"Created folder: {directory.relative_to(ROOT)}"


# ==========================================
# TEST
# ==========================================

if __name__ == "__main__":

    print("🤖 Luna AI Tools")
    print("----------------------------")

    try:
        create_folder("Projects/test-project")

        create_file(
            "Projects/test-project/index.html",
            """<!DOCTYPE html>
<html>
<head>
    <title>Luna Test</title>
</head>
<body>
    <h1>Hello from Luna AI!</h1>
</body>
</html>
"""
        )

        print()
        print("Files:")
        print(list_files("Projects/test-project"))

        print()
        print("Reading index.html:")
        print(read_file("Projects/test-project/index.html"))

        print()
        print("✅ File system test successful!")

    except Exception as e:
        print(f"❌ Error: {e}")
