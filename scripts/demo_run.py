#!/usr/bin/env python3
"""
RefuelEU SAF Compliance OS - Golden Demo Runner
Usage:
    python demo_run.py --scenario a          # Happy path
    python demo_run.py --scenario b          # Blockers -> Fix -> Success
    python demo_run.py --base-url http://...
    python demo_run.py --reset-db            # Clear database before run
"""

import argparse
import os
import sys
import time
import json
import requests
import subprocess
from pathlib import Path
from datetime import date, timedelta
from uuid import uuid4

# Paths
SCRIPT_DIR = Path(__file__).parent
BASE_DIR = SCRIPT_DIR.parent
GOLDEN_DEMO_DIR = BASE_DIR / "tests" / "golden_demo"
OUTPUT_DIR = BASE_DIR / "audit_packs" / "demo_outputs"
DB_PATH = BASE_DIR / "backend" / "refueleu.db"  # Default SQLite path

def log(msg):
    print(f"[DEMO] {msg}")

def reset_database(base_url):
    """Call server-side reset endpoint for a clean demo state."""
    log(f"Triggering server-side database reset via {base_url}...")
    try:
        url = f"{base_url}/api/v1/admin/reset-db"
        resp = requests.post(url, timeout=30)
        if resp.status_code == 200:
            data = resp.json()
            log(f"  ✓ {data['message']}")
            return True
        else:
            log(f"  ✗ Reset failed: {resp.status_code} - {resp.text}")
            return False
    except Exception as e:
        log(f"  ✗ Error calling reset endpoint: {e}")
        return False

def health_check(base_url):
    """Check if backend is reachable."""
    try:
        resp = requests.get(f"{base_url}/health", timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            log(f"✓ Backend healthy: {data}")
            return True
    except Exception as e:
        log(f"✗ Backend unreachable: {e}")
    return False

def create_period(base_url, label, start_date, end_date, org_id, session):
    """Create a reporting period via API."""
    log(f"Creating period: {label} ({start_date} to {end_date})")
    url = f"{base_url}/api/v1/compliance/periods"
    payload = {
        "name": label,
        "start_date": str(start_date),
        "end_date": str(end_date)
    }
    resp = requests.post(url, json=payload, timeout=30)
    if resp.status_code in (200, 201):
        data = resp.json()
        period_id = data.get("id")
        log(f"  ✓ Period created: {period_id}")
        return period_id
    else:
        log(f"  ✗ Period creation failed: {resp.status_code} - {resp.text}")
        # Fallback to random (won't work for compliance but allows upload)
        period_id = str(uuid4())
        log(f"  Using fallback period ID: {period_id}")
        return period_id

def create_seed_data(base_url, org_id):
    """Use specific seeded IDs for the demo."""
    # Match the IDs seeded in backend/app/api/admin.py
    airport_id = "17745ecd-fe79-46cd-93ea-baa9978feec2"
    supplier_id = "05c50b61-6007-4931-92db-4ced601a02bd"
    log(f"Using Seeded IDs - Airport: {airport_id}, Supplier: {supplier_id}")
    return airport_id, supplier_id

def upload_file(base_url, file_path, period_id, airport_id, supplier_id):
    """Upload a file to the backend."""
    log(f"Uploading: {file_path.name}")
    url = f"{base_url}/api/v1/docs/upload"
    params = {
        "period_id": period_id,
        "airport_id": airport_id,
        "supplier_id": supplier_id
    }
    with open(file_path, "rb") as f:
        files = {"file": (file_path.name, f, "application/octet-stream")}
        resp = requests.post(url, params=params, files=files, timeout=60)
    
    if resp.status_code in (200, 201):
        doc_data = resp.json()
        log(f"  ✓ Uploaded: {doc_data.get('id', 'N/A')} - Status: {doc_data.get('status', 'N/A')}")
        return doc_data
    elif resp.status_code == 409:
        log(f"  ⚠ Duplicate file, skipped")
        return None
    else:
        log(f"  ✗ Upload failed: {resp.status_code} - {resp.text}")
        return None

def validate_doc(base_url, doc_id):
    """Validate a document extraction."""
    log(f"Validating doc: {doc_id}")
    url = f"{base_url}/api/v1/docs/{doc_id}/validate"
    resp = requests.post(url, timeout=30)
    if resp.status_code == 200:
        log(f"  ✓ Validated")
        return True
    else:
        log(f"  ✗ Validation failed: {resp.status_code}")
        return False

def trigger_reconciliation(base_url, period_id):
    """Trigger reconciliation to create deliveries from extracted data."""
    log("Triggering reconciliation...")
    url = f"{base_url}/api/v1/deliveries/reconcile"
    params = {"period_id": period_id}
    resp = requests.post(url, params=params, timeout=60)
    if resp.status_code == 200:
        data = resp.json()
        log(f"  ✓ Reconciliation: {data.get('message', 'OK')} - {data.get('proposed_deliveries_count', 0)} deliveries")
        return True
    else:
        log(f"  ✗ Reconciliation failed: {resp.status_code} - {resp.text}")
        return False

def run_compliance(base_url, period_id, user_id):
    """Trigger a compliance run."""
    log("Triggering compliance run...")
    url = f"{base_url}/api/v1/compliance/runs"
    params = {"period_id": period_id, "user_id": user_id}
    resp = requests.post(url, params=params, timeout=60)
    if resp.status_code == 200:
        data = resp.json()
        log(f"  ✓ Compliance run: {data.get('run_id')} - Result: {data.get('result')}")
        return data.get("run_id")
    else:
        log(f"  ✗ Compliance run failed: {resp.status_code} - {resp.text}")
        return None

def attempt_export(base_url, run_id, user_id):
    """Attempt to export audit pack. Returns (success, result_or_blockers)."""
    log("Attempting export...")
    url = f"{base_url}/api/v1/export/audit-pack"
    params = {"run_id": run_id, "user_id": user_id}
    resp = requests.post(url, params=params, timeout=120)
    
    if resp.status_code == 200:
        data = resp.json()
        log(f"  ✓ Export succeeded: {data.get('download_url')}")
        return True, data
    elif resp.status_code == 409:
        # Blockers
        detail = resp.json().get("detail", resp.text)
        log(f"  ⚠ Export blocked: {detail}")
        return False, detail
    else:
        log(f"  ✗ Export failed: {resp.status_code} - {resp.text}")
        return False, resp.text

def apply_scenario_b_fix(base_url, uploaded_docs, period_id, airport_id, supplier_id):
    """
    For Scenario B, the blocker is a mismatched batch ID in the certificate.
    The fix is to upload the corrected certificate.
    """
    log("Applying fix for Scenario B: Uploading corrected certificate...")
    fixed_cert_path = GOLDEN_DEMO_DIR / "scenario_b" / "saf_cert_b_fixed.pdf"
    if fixed_cert_path.exists():
        doc = upload_file(base_url, fixed_cert_path, period_id, airport_id, supplier_id)
        if doc:
            validate_doc(base_url, doc["id"])
            return True
    log("  ✗ Could not apply fix")
    return False

def save_output(scenario, run_id, export_result):
    """Save export results to output directory."""
    timestamp = time.strftime("%Y%m%dT%H%M%S")
    output_path = OUTPUT_DIR / f"{scenario}_{timestamp}"
    output_path.mkdir(parents=True, exist_ok=True)
    
    # For now, just save a summary JSON
    summary_file = output_path / "demo_summary.json"
    with open(summary_file, "w") as f:
        json.dump({
            "scenario": scenario,
            "run_id": str(run_id),
            "export_result": export_result,
            "timestamp": timestamp
        }, f, indent=2, default=str)
    
    log(f"Output saved to: {output_path}")
    return output_path

def run_scenario(scenario, base_url, mock_ai):
    """Run the full demo scenario."""
    log(f"=" * 50)
    log(f"STARTING SCENARIO {scenario.upper()}")
    log(f"Base URL: {base_url}")
    log(f"Mock AI: {mock_ai}")
    log(f"=" * 50)
    
    # 1. Health Check
    if not health_check(base_url):
        log("Backend not available. Aborting.")
        return False
    
    # 2. Setup
    org_id = str(uuid4())
    user_id = "00000000-0000-0000-0000-000000000001"  # Mock user from backend
    
    if scenario == "a":
        label = "2024-Q3"
        start_date = date(2024, 7, 1)
        end_date = date(2024, 9, 30)
        scenario_dir = GOLDEN_DEMO_DIR / "scenario_a"
    else:
        label = "2024-Q4"
        start_date = date(2024, 10, 1)
        end_date = date(2024, 12, 31)
        scenario_dir = GOLDEN_DEMO_DIR / "scenario_b"
    
    period_id = create_period(base_url, label, start_date, end_date, org_id, None)
    airport_id, supplier_id = create_seed_data(base_url, org_id)
    
    # 3. Upload Files
    log(f"\n--- Uploading Files from {scenario_dir} ---")
    uploaded_docs = []
    
    # For scenario B, skip the "fixed" file initially
    for file_path in sorted(scenario_dir.glob("*")):
        if file_path.is_file():
            if scenario == "b" and "fixed" in file_path.name:
                continue  # Skip the fix file initially
            doc = upload_file(base_url, file_path, period_id, airport_id, supplier_id)
            if doc:
                uploaded_docs.append(doc)
    
    # 4. Validate Documents
    log("\n--- Validating Extractions ---")
    for doc in uploaded_docs:
        # In Scenario B, we intentionally skip validating the SAF certificate to trigger a blocker
        if scenario == "b" and "saf_cert" in doc["filename"]:
            log(f"  Skipping validation for {doc['filename']} to simulate initial blocker...")
            continue
        validate_doc(base_url, doc["id"])
    
    # 5. Trigger Reconciliation
    log("\n--- Triggering Reconciliation ---")
    trigger_reconciliation(base_url, period_id)
    
    # 6. Run Compliance
    log("\n--- Running Compliance ---")
    run_id = run_compliance(base_url, period_id, user_id)
    if not run_id:
        log("No run ID - cannot proceed to export")
        return False
    
    # 7. Attempt Export
    log("\n--- Attempting Export ---")
    success, result = attempt_export(base_url, run_id, user_id)
    
    if scenario == "a":
        # Happy path - should succeed
        if success:
            save_output(scenario, run_id, result)
            log("\n✓✓✓ SCENARIO A COMPLETED SUCCESSFULLY ✓✓✓")
            return True
        else:
            log("\n✗ SCENARIO A FAILED - Export should have succeeded")
            return False
    
    elif scenario == "b":
        # Blockers path - should fail first, then succeed after fix
        if success:
            log("\n⚠ SCENARIO B - Export succeeded on first try (expected blockers)")
            save_output(scenario, run_id, result)
            return True
        
        # Apply fix
        log("\n--- Applying Blocker Fix ---")
        if not apply_scenario_b_fix(base_url, uploaded_docs, period_id, airport_id, supplier_id):
            return False
        
        # Re-trigger reconciliation to link the new validated certificate
        log("\n--- Re-triggering Reconciliation After Fix ---")
        trigger_reconciliation(base_url, period_id)
        
        # Re-run compliance after fix
        log("\n--- Re-running Compliance After Fix ---")
        run_id = run_compliance(base_url, period_id, user_id)
        if not run_id:
            log("Re-run failed")
            return False
        
        # Retry Export
        log("\n--- Retrying Export ---")
        success, result = attempt_export(base_url, run_id, user_id)
        
        if success:
            save_output(scenario, run_id, result)
            log("\n✓✓✓ SCENARIO B COMPLETED SUCCESSFULLY ✓✓✓")
            log("(Blockers encountered -> Fix applied -> Export succeeded)")
            return True
        else:
            log("\n✗ SCENARIO B FAILED - Export should have succeeded after fix")
            return False
    
    return False

def main():
    parser = argparse.ArgumentParser(description="RefuelEU SAF Golden Demo Runner")
    parser.add_argument("--scenario", choices=["a", "b"], default="a", help="Scenario to run")
    parser.add_argument("--base-url", default="http://127.0.0.1:8000", help="Backend base URL")
    parser.add_argument("--mock-ai", action="store_true", help="Set MOCK_AI=1 env var")
    parser.add_argument("--reset-db", action="store_true", help="Clear database before run")
    parser.add_argument("--period-label", default=None, help="Custom period label")
    
    args = parser.parse_args()
    
    if args.mock_ai:
        os.environ["MOCK_AI"] = "1"
    
    if args.reset_db:
        reset_database(args.base_url)
    
    success = run_scenario(args.scenario, args.base_url, args.mock_ai)
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
