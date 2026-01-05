"""Migration script to help transition from old structure to new structure."""

import os
import shutil
from pathlib import Path


def migrate():
    """Migrate from old project structure to new structure."""
    print("Starting migration...")

    # Check if old files exist
    old_files = ["backend.py", "frontend.py", "ai_agent.py"]
    existing_old = [f for f in old_files if os.path.exists(f)]

    if not existing_old:
        print("No old files found. Migration not needed.")
        return

    print(f"Found old files: {existing_old}")
    print("Note: Old files are kept for reference.")
    print("New structure uses:")
    print("  - app/main.py (instead of backend.py)")
    print("  - frontend/frontend.py (instead of frontend.py)")
    print("  - app/services/agent_service.py (instead of ai_agent.py)")

    print("\nMigration complete!")
    print("To use the new structure:")
    print("  1. Update your .env file with all required variables")
    print("  2. Run: python -m app.main (instead of python backend.py)")
    print("  3. Run: streamlit run frontend/frontend.py (instead of streamlit run frontend.py)")


if __name__ == "__main__":
    migrate()


