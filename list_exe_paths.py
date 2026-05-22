import os

# Common Windows install directories
common_dirs = [
    r"C:\Program Files",
    r"C:\Program Files (x86)",
    rf"C:\Users\{os.getlogin()}\AppData\Local\Programs"
]

exe_paths = []

for base in common_dirs:
    for root, dirs, files in os.walk(base):
        for file in files:
            if file.endswith(".exe"):
                full_path = os.path.join(root, file)
                exe_paths.append(full_path)

# Output all exe paths to a text file
with open("all_exes.txt", "w", encoding="utf-8") as f:
    for path in exe_paths:
        f.write(path + "\n")

print(f"Found {len(exe_paths)} executables. Check 'all_exes.txt' to select the apps you want.")