from fastapi import FastAPI
from app.routers import auth, project, model_file, parameters, calculation, ai
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="3D Pricing Service")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173/projects"],  # Adjust this in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(project.router, prefix="/projects", tags=["projects"])
app.include_router(model_file.router, prefix="/projects", tags=["models"])
app.include_router(parameters.router, prefix="/projects", tags=["parameters"])
app.include_router(calculation.router, prefix="/projects", tags=["calculation"])
app.include_router(ai.router, prefix="/projects", tags=["AI"])