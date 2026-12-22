from app.core.database import SessionLocal
from app.core.security import hash_password
from app.modules.user.models import User
import app.models 
        

EMAIL = "admin@smartlogi.ma"
PASSWORD = "Admin123!"   

def main():
    db = SessionLocal()
    try:
        if db.query(User).filter(User.email == EMAIL).first():
            print("Admin deja exist")
            return
        db.add(User(email=EMAIL, password_hash=hash_password(PASSWORD), role="GESTIONNAIRE"))
        db.commit()
        print("Admin créé:", EMAIL)
    finally:
        db.close()

if __name__ == "__main__":
    main()