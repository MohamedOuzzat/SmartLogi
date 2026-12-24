import argparse
import getpass
import sys

import app.models  # noqa: F401  (registers every table)
from app.core.database import SessionLocal
from app.core.security import hash_password
from app.modules.utilisateur.models import RoleUtilisateur, Utilisateur
"admin email : admin@smartlogi.ma"
"password : Bayern 2003"

def main() -> int:
    parser = argparse.ArgumentParser(description="Create a GESTIONNAIRE account")
    parser.add_argument("--email", required=True)
    args = parser.parse_args()
    email = args.email.strip().lower()

    password = getpass.getpass("Password: ")
    if password != getpass.getpass("Confirm password: "):
        print("Error: the two passwords are different.", file=sys.stderr)
        return 1
    # bcrypt only reads the first 72 bytes: longer passwords are refused, not truncated.
    size = len(password.encode("utf-8"))
    if not 8 <= size <= 72:
        print("Error: the password must be between 8 and 72 bytes.", file=sys.stderr)
        return 1

    db = SessionLocal()
    try:
        if db.query(Utilisateur).filter(Utilisateur.email == email).first():
            print(f"Error: the email {email} is already used.", file=sys.stderr)
            return 1
        db.add(Utilisateur(email=email, mot_de_passe_hash=hash_password(password),
                           role=RoleUtilisateur.GESTIONNAIRE))
        db.commit()
        print(f"Gestionnaire created: {email}")
        return 0
    finally:
        db.close()


if __name__ == "__main__":
    sys.exit(main())
