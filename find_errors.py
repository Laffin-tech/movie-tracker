from pathlib import Path

Path("Docs").mkdir(exist_ok=True)
Path("Log").mkdir(parents=True, exist_ok=True)
Path("logs/app.log").touch(exist_ok=True)

log_path = Path("logs/practice.log")
count = 0
try:
    with log_path.open(encoding="utf-8") as log_file:
        for line_number, line in enumerate(log_file, start=1):
            if "ERROR" in line:
                print(f"{line_number}:{line.rstrip()}")
                count += 1

except OSError:
    print("The practice log could not be read.")
    raise SystemExit(1)
else:
    print(f"Matching lines: {count}")
    