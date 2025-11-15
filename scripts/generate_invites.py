"""Script to generate invite codes and store them in the database."""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.database import SessionLocal, init_db
from app.models import InviteCode
from app.utils import generate_invite_code, hash_invite_code


def generate_invites(count: int = 1000, output_file: str = "invites.txt"):
    """
    Generate invite codes and store them in the database.

    Args:
        count: Number of invite codes to generate (default: 1000)
        output_file: File to write plaintext codes to (default: invites.txt)
    """
    print(f"Generating {count} invite codes...")

    # Initialize database
    init_db()
    db = SessionLocal()

    original_codes = []
    invite_records = []

    try:
        # Generate codes
        for i in range(count):
            # Generate unique original code
            original_code = generate_invite_code()

            # Ensure uniqueness (extremely unlikely collision, but check anyway)
            while original_code in original_codes:
                original_code = generate_invite_code()

            original_codes.append(original_code)

            # Hash the code
            hashed_code = hash_invite_code(original_code)

            # Create database record
            invite = InviteCode(hashed_code=hashed_code)
            invite_records.append(invite)

            if (i + 1) % 100 == 0:
                print(f"Generated {i + 1}/{count} codes...")

        # Bulk insert into database
        print("Inserting codes into database...")
        db.bulk_save_objects(invite_records)
        db.commit()
        print(f"✅ Successfully inserted {count} invite codes into database")

        # Write original codes to file
        print(f"Writing plaintext codes to {output_file}...")
        with open(output_file, "w") as f:
            for code in original_codes:
                f.write(f"{code}\n")

        print(f"✅ Successfully wrote {count} codes to {output_file}")
        print("\n" + "=" * 60)
        print("IMPORTANT: Keep invites.txt secure!")
        print("These are the ONLY copies of the plaintext invite codes.")
        print("Distribute them carefully to your initial users.")
        print("=" * 60)

    except Exception as e:
        print(f"❌ Error generating invite codes: {str(e)}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Generate invite codes")
    parser.add_argument(
        "--count",
        type=int,
        default=1000,
        help="Number of invite codes to generate (default: 1000)",
    )
    parser.add_argument(
        "--output",
        type=str,
        default="invites.txt",
        help="Output file for plaintext codes (default: invites.txt)",
    )

    args = parser.parse_args()

    generate_invites(count=args.count, output_file=args.output)
