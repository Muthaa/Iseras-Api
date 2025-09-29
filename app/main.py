from fastapi import FastAPI
from app.routes import auth
from app.models.user import Base
from app.db.session import engine

# Ensure all models are imported
from app.models.user import User
from app.models.role import Role
from app.models.permission import Permission
from app.models.role_permission import RolePermission

from app.routes import users
from app.routes import mood
from app.routes import journal
from app.routes import content
from app.routes import insights
from app.routes import preferences
from app.routes import export
from app.routes import habits

app = FastAPI()

# Create tables
Base.metadata.create_all(bind=engine)

# Include routes
app.include_router(auth.router, prefix="/auth")
app.include_router(users.router)
app.include_router(mood.router)
app.include_router(journal.router)
app.include_router(content.router)
app.include_router(insights.router)
app.include_router(preferences.router)
app.include_router(export.router)
app.include_router(habits.router)

@app.get("/")
def read_root():
    return {"message": "Iseras API == Live"}

