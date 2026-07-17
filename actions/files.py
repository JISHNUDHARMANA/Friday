import os
import subprocess

BASE_DIR = os.path.expanduser("~\\Desktop")

def create_file(filename, content=""):
    path = os.path.join(BASE_DIR, filename)
    with open(path, "w", encoding='utf-8') as f:
        f.write(content)
    return f"Created {filename} on Desktop, Boss."

def read_file(filename):
    path = os.path.join(BASE_DIR, filename)
    if not os.path.exists(path):
        return f"File {filename} was not found on your Desktop."
    with open(path, "r", encoding='utf-8') as f:
        return f.read()

def delete_file(filename):
    path = os.path.join(BASE_DIR, filename)
    if not os.path.exists(path):
        return f"File {filename} was not found on your Desktop."
    os.remove(path)
    return f"Deleted {filename} from your Desktop."

def list_files():
    files = os.listdir(BASE_DIR)
    return ", ".join(files) if files else "Your Desktop is empty."

def open_file(filename):
    path = os.path.join(BASE_DIR, filename)
    if not os.path.exists(path):
        return f"File {filename} was not found on your Desktop."
    os.startfile(path)
    return f"Opening {filename}."

def create_folder(foldername):
    path = os.path.join(BASE_DIR, foldername)
    os.makedirs(path, exist_ok=True)
    return f"Created folder {foldername} on Desktop."

def write_code(filename, code):
    if not filename.endswith(".py"):
        filename += ".py"
    path = os.path.join(BASE_DIR, filename)
    with open(path, "w", encoding='utf-8') as f:
        f.write(code)
    return f"Saved code to {filename} on your Desktop."

def run_python_file(filename):
    if not filename.endswith(".py"):
        filename += ".py"
    path = os.path.join(BASE_DIR, filename)
    if not os.path.exists(path):
        return f"File {filename} was not found on your Desktop."
    subprocess.Popen(["python", path])
    return f"Running {filename} now."
