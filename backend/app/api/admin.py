from fastapi import APIRouter, HTTPException
import os
import shutil
from pathlib import Path
from app.core.db import engine, DB_FILE_PATH, create_db_and_tables

router = APIRouter()

from sqlmodel import SQLModel, Session, select
from app.models import Org, UnionAirport, Counterparty, User
from uuid import UUID

@router.post("/reset-db")
def reset_db():
    """
    Safely reset the database and clear uploads for a clean demo state.
    """
    print("--- STARTING DB RESET ---")
    try:
        # 1. Close all connections and dispose of the engine
        engine.dispose()
        
        # 2. Reset Database tables
        if "postgresql" in str(engine.url):
            print(f"Postgres detected at {engine.url}. Dropping tables...")
            SQLModel.metadata.drop_all(engine)
            create_db_and_tables()
            print("Postgres tables dropped and recreated.")
        else:
            db_path = Path(DB_FILE_PATH)
            print(f"SQLite detected at {db_path}. Unlinking...")
            if db_path.exists():
                db_path.unlink()
            create_db_and_tables()
            print("SQLite file reset.")

        # 3. Seed baseline data for demo
        with Session(engine) as session:
            print("Seeding baseline data...")
            
            # Create Default Org
            org_id = UUID("e172fe9b-eb5d-4140-b489-766896f3cb9a")
            org = Org(id=org_id, name="SkyNet Airlines")
            session.add(org)
            session.flush() # Ensure it gets to DB first
            print(f"Org created: {org_id}")
            
            # Create Default User
            user_id = UUID("00000000-0000-0000-0000-000000000001")
            user = User(id=user_id, org_id=org_id, email="demo@example.com", full_name="Demo User")
            session.add(user)
            session.flush()
            print(f"User created: {user_id}")

            # Create Default Airport
            airport_id = UUID("17745ecd-fe79-46cd-93ea-baa9978feec2")
            airport = UnionAirport(id=airport_id, name="London Heathrow", code="LHR", country_code="GB")
            session.add(airport)
            session.flush()
            print(f"Airport created: {airport_id}")
            
            # Create Default Supplier
            supplier_id = UUID("05c50b61-6007-4931-92db-4ced601a02bd")
            supplier = Counterparty(id=supplier_id, org_id=org_id, name="SAF Fuel Solutions", type="SUPPLIER")
            session.add(supplier)
            session.flush()
            print(f"Supplier created: {supplier_id}")
            
            session.commit()
            print("COMMIT SUCCESSFUL")
        
        # 4. Clear the uploads and audit_packs directories (contents only)
        # Wrap this in another try/except so it doesn't fail the whole reset
        try:
            for folder in ["uploads", "audit_packs"]:
                path = Path("/app") / folder
                if not path.exists():
                    path = Path(__file__).parent.parent.parent / folder
                
                if path.exists() and path.is_dir():
                    for item in path.iterdir():
                        try:
                            if item.is_file():
                                item.unlink()
                            elif item.is_dir() and item.name != "demo_outputs":
                                shutil.rmtree(item)
                        except Exception as e:
                            print(f"Failed to delete {item}: {e}")
                    print(f"Cleared contents of {path}")
        except Exception as e:
            print(f"Directory cleanup warned: {e}")

        return {
            "status": "success",
            "message": "Database reset and seeded successfully"
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"Reset failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Database reset failed: {str(e)}")
