
import os
import csv
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEMO_DIR = os.path.join(BASE_DIR, "tests", "golden_demo")

SCENARIO_A = os.path.join(DEMO_DIR, "scenario_a")
SCENARIO_B = os.path.join(DEMO_DIR, "scenario_b")

def ensure_dirs():
    os.makedirs(SCENARIO_A, exist_ok=True)
    os.makedirs(SCENARIO_B, exist_ok=True)

def create_pdf(path, content_dict):
    c = canvas.Canvas(path, pagesize=letter)
    width, height = letter
    c.setFont("Helvetica", 12)
    
    y = height - 50
    c.drawString(50, y, "Synthetic Document - RefuelEU Demo")
    y -= 30
    
    for key, value in content_dict.items():
        c.drawString(50, y, f"{key}: {value}")
        y -= 20
        
    c.save()
    print(f"Created PDF: {path}")

def create_csv(path, rows):
    with open(path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerows(rows)
    print(f"Created CSV: {path}")

def generate_scenario_a():
    # Scenario A: Happy Path (2024-Q3)
    
    # 1. Invoice PDF
    create_pdf(os.path.join(SCENARIO_A, "invoice_a.pdf"), {
        "Document Type": "Fuel Invoice",
        "Invoice ID": "INV-2024-001",
        "Supplier": "Neste",
        "Buyer": "Airline Example",
        "Date": "2024-07-15",
        "Airport": "LHR"
    })

    # 2. Uplift CSV (Delivery Record)
    create_csv(os.path.join(SCENARIO_A, "uplift_a.csv"), [
        ["Date", "Airport", "Supplier", "TotalVolumeL", "SAFVolumeL", "BatchID"],
        ["2024-07-15", "LHR", "Neste", "50000", "15000", "BATCH-A-100"]
    ])

    # 3. SAF Certificate PDF
    create_pdf(os.path.join(SCENARIO_A, "saf_cert_a.pdf"), {
        "Document Type": "POS Proof",
        "Certificate ID": "CERT-A-100",
        "Batch ID": "BATCH-A-100",
        "Scope": "Mass Balance",
        "GHG Intensity": "20.5 gCO2e/MJ",
        "Feedstock": "Used Cooking Oil"
    })

def generate_scenario_b():
    # Scenario B: Blocker Path (2024-Q4)
    
    # 1. Invoice PDF
    create_pdf(os.path.join(SCENARIO_B, "invoice_b.pdf"), {
        "Document Type": "Fuel Invoice",
        "Invoice ID": "INV-2024-002",
        "Supplier": "Shell",
        "Date": "2024-10-20",
        "Airport": "AMS"
    })

    # 2. Uplift CSV
    create_csv(os.path.join(SCENARIO_B, "uplift_b.csv"), [
        ["Date", "Airport", "Supplier", "TotalVolumeL", "SAFVolumeL", "BatchID"],
        ["2024-10-20", "AMS", "Shell", "80000", "24000", "BATCH-B-999"]
    ])

    # 3. SAF Certificate (INVALID - Missing Batch ID/Link)
    create_pdf(os.path.join(SCENARIO_B, "saf_cert_b_invalid.pdf"), {
        "Document Type": "POS Proof",
        "Certificate ID": "CERT-B-INVALID",
        # Missing Batch ID match
        "Batch ID": "BATCH-MISMATCH-XYZ", 
        "Scope": "Mass Balance"
    })
    
    # 4. SAF Certificate (FIXED)
    create_pdf(os.path.join(SCENARIO_B, "saf_cert_b_fixed.pdf"), {
        "Document Type": "POS Proof",
        "Certificate ID": "CERT-B-FIXED",
        "Batch ID": "BATCH-B-999", # Matches CSV
        "Scope": "Mass Balance",
        "GHG Intensity": "18.2 gCO2e/MJ"
    })

if __name__ == "__main__":
    ensure_dirs()
    generate_scenario_a()
    generate_scenario_b()
