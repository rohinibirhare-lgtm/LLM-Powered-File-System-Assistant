import sys
from pathlib import Path

from fs_tools import (
    read_file,
    list_files,
    write_file,
    search_in_file
)

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

FILES_DIRECTORY = Path(__file__).resolve().parent / "files"

print("\n--- LIST FILES ---")

files = list_files(str(FILES_DIRECTORY))

for file in files:
    print(file)


print("\n--- READ FILE ---")

if files:
    filepath = files[0]["path"]

    result = read_file(filepath)

    print(result)


print("\n--- SEARCH ---")

if files:
    result = search_in_file(
        files[0]["path"],
        "React"
    )

    print(result)


print("\n--- WRITE ---")

result = write_file(
    "output/test.txt",
    "This is a test file."
)

print(result)
