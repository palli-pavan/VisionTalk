from flask import Flask, render_template, jsonify
import subprocess
import os
import threading

app = Flask(__name__, template_folder="website", static_folder="website")

# Store the running process to prevent multiple launches
current_process = None

def run_project(module_name):
    global current_process
    # Run the main.py script from the parent directory
    # cwd is set to the project root to ensure dataset and models load correctly
    project_root = os.path.dirname(os.path.abspath(__file__))
    current_process = subprocess.Popen(["python", "main.py", "--module", module_name], cwd=project_root)
    current_process.wait()
    current_process = None

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/launch/<module_name>", methods=["POST"])
def launch(module_name):
    global current_process
    if module_name not in ["keyboard", "exam"]:
        return jsonify({"status": "error", "message": "Unknown module."}), 400
        
    if current_process is None or current_process.poll() is not None:
        # Launch module in a background thread so the web request doesn't hang
        threading.Thread(target=run_project, args=(module_name,), daemon=True).start()
        return jsonify({"status": "success", "message": f"{module_name} Launched!"})
    else:
        return jsonify({"status": "error", "message": "System is already running."})

@app.route("/status", methods=["GET"])
def status():
    global current_process
    is_running = current_process is not None and current_process.poll() is None
    return jsonify({"running": is_running})

if __name__ == "__main__":
    print("[INFO] Starting Project Access UI on http://localhost:5000")
    app.run(debug=True, port=5000)
