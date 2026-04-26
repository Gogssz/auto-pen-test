import json
import os
import time
from datetime import datetime

class HITLManager:
    def __init__(self, approval_dir="/app/Uploads/approvals"):
        self.approval_dir = approval_dir
        if not os.path.exists(self.approval_dir):
            os.makedirs(self.approval_dir)

    def request_approval(self, action_id, action_description, data=None):
        """
        Writes an approval request and waits for user confirmation (or auto-approves if enabled).
        """
        auto_approve = os.getenv("AUTO_APPROVE", "false").lower() == "true"
        
        request_file = os.path.join(self.approval_dir, f"{action_id}.json")
        
        request_data = {
            "action_id": action_id,
            "description": action_description,
            "data": data,
            "status": "approved" if auto_approve else "pending",
            "timestamp": datetime.utcnow().isoformat()
        }
        
        with open(request_file, "w") as f:
            json.dump(request_data, f, indent=2)
            
        print(f"[HITL] Approval requested for {action_id}: {action_description}")
        
        if auto_approve:
            print(f"[HITL] AUTO-APPROVE ENABLED. Proceeding with {action_id}...")
            return True

        print(f"[HITL] Waiting for user to approve {request_file}...")
        
        # Wait for approval
        while True:
            if not os.path.exists(request_file):
                # If file is deleted, assume rejected?
                return False
                
            with open(request_file, "r") as f:
                try:
                    current_data = json.load(f)
                    if current_data.get("status") == "approved":
                        print(f"[HITL] Action {action_id} APPROVED.")
                        return True
                    elif current_data.get("status") == "rejected":
                        print(f"[HITL] Action {action_id} REJECTED.")
                        return False
                except json.JSONDecodeError:
                    pass
            
            time.sleep(2)

if __name__ == "__main__":
    # Test
    hitl = HITLManager()
    # This would block until someone updates the file
    # approved = hitl.request_approval("TEST-001", "Run Katana on example.com")
    # print(f"Result: {approved}")
