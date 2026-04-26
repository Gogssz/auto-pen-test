from flask import Flask, render_template, request, jsonify, send_from_directory
import os
import json
from datetime import datetime

app = Flask(__name__)

# Paths
REPORTS_DIR = "/app/Reports"
APPROVALS_DIR = "/app/Uploads/approvals"

@app.route('/apt/dashboard')
def index():
    return render_template('dashboard.html')

@app.route('/api/stats')
def get_stats():
    """Returns overall scan statistics."""
    reports = [f for f in os.listdir(REPORTS_DIR) if f.endswith('.json')]
    approvals = [f for f in os.listdir(APPROVALS_DIR) if f.endswith('.json')]
    
    pending_count = 0
    for app_file in approvals:
        with open(os.path.join(APPROVALS_DIR, app_file), 'r') as f:
            if json.load(f).get('status') == 'pending':
                pending_count += 1
                
    return jsonify({
        "total_scans": len(reports),
        "pending_approvals": pending_count,
        "active_engagements": 1 # Mocked for now
    })

@app.route('/api/approvals')
def get_approvals():
    """Returns the list of approval requests."""
    approvals = []
    for f in os.listdir(APPROVALS_DIR):
        if f.endswith('.json'):
            with open(os.path.join(APPROVALS_DIR, f), 'r') as file:
                data = json.load(file)
                approvals.append(data)
    return jsonify(approvals)

@app.route('/api/approve', methods=['POST'])
def approve_action():
    """Approves or rejects an action."""
    action_id = request.json.get('action_id')
    status = request.json.get('status') # 'approved' or 'rejected'
    
    file_path = os.path.join(APPROVALS_DIR, f"{action_id}.json")
    if os.path.exists(file_path):
        with open(file_path, 'r') as f:
            data = json.load(f)
        
        data['status'] = status
        data['handled_at'] = datetime.utcnow().isoformat()
        
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=2)
            
        return jsonify({"message": f"Action {action_id} set to {status}"})
    return jsonify({"error": "Action not found"}), 404

@app.route('/api/reports')
def get_reports():
    """Returns the list of generated reports."""
    reports = []
    for f in os.listdir(REPORTS_DIR):
        if f.endswith('.json'):
            with open(os.path.join(REPORTS_DIR, f), 'r') as file:
                data = json.load(file)
                reports.append({
                    "scan_id": data.get("scan_id"),
                    "finding_count": data.get("finding_count"),
                    "filename": f.replace('.json', '.html')
                })
    return jsonify(reports)

@app.route('/reports/<path:filename>')
def serve_report(filename):
    return send_from_directory(REPORTS_DIR, filename)

@app.route('/api/logs')
def get_logs():
    """Returns recent logs from the orchestrator."""
    try:
        import docker
        client = docker.from_env()
        container = client.containers.get("APT_MAIN")
        output = container.logs(tail=100)
        return jsonify({"logs": output.decode('utf-8')})
    except Exception as e:
        return jsonify({"logs": f"Error fetching logs: {str(e)}"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)
