from sqlalchemy.orm import Session
from app.models.user import User
from app.core.security import get_password_hash
from app.core.config import settings
from app.crud.roles import get_role_by_name  # ← ensure this exists
import uuid

def seed_users(db: Session) -> None:
    print("▶ Seeding users...")

    defaults = [
        ("admin", "admin@example.com", "admin123", "admin"),
        ("moderator", "moderator@example.com", "moderator123", "moderator"),
        ("testuser", "user@example.com", "user123", "user"),
    ]

    r_missing = []
    # Fast pre-check: all required roles exist
    for _, _, _, role_name in defaults:
        role = get_role_by_name(db, role_name)
        if not role:
            r_missing.append(role_name)

    if r_missing:
        print(f"❌ Missing roles: {sorted(set(r_missing))}. Run RBAC seeding first.")
        return

    for username, email, password, role_name in defaults:
        existing = db.query(User).filter(User.email == email).first()
        if existing:
            print(f"ℹ️ Skipping existing: {email}")
            continue

        role = get_role_by_name(db, role_name)
        new_user = User(
            id=str(uuid.uuid4()),
            username=username,
            email=email,
            hashed_password=get_password_hash(password),
            role_id=role.id,
        )
        db.add(new_user)
        try:
            db.commit()
            db.refresh(new_user)
            print(f"✅ Created {username} ({email}) → role='{role_name}'")
        except Exception as e:
            db.rollback()
            print(f"❌ Failed creating {email}: {e}")

    print("🟢 User seeding complete.")
