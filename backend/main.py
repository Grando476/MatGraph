from fastapi import FastAPI
from core.cors import setup_cors
from routers import health, nodes, lessons, exercises, auth, student, tutor

app = FastAPI(
    title="EduMath API",
    description="Backend API dla platformy hybrydowej EduMath z autoryzacją Supabase JWT",
    version="1.0.0"
)

setup_cors(app)

app.include_router(health.router)
app.include_router(nodes.router)
app.include_router(lessons.router)
app.include_router(exercises.router)
app.include_router(auth.router)
app.include_router(student.router)
app.include_router(tutor.router)

