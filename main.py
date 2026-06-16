from fastapi import FastAPI

from routers import oilrig, sensor, technician, maintenance, monitoring

from database import engine, Base
from models import db_models


app = FastAPI(
    title="Oil Rig Sensor & Maintenance Record System",
    version="1.0.0"
)


@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


app.include_router(oilrig.router,      prefix="/oilrigs",      tags=["OilRig"])
app.include_router(sensor.router,      prefix="/sensors",      tags=["Sensor"])
app.include_router(technician.router,  prefix="/technicians",  tags=["Technician"])
app.include_router(maintenance.router, prefix="/maintenances", tags=["Maintenance"])
app.include_router(monitoring.router,  prefix="/monitoring",   tags=["Monitoring"])


@app.get("/")
async def root():
    return {"message": "Oil Rig System API is running"}