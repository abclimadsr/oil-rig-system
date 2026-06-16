from fastapi import APIRouter, Depends, Query
from datetime import datetime
from typing import Optional
from database import get_mongo
from models.mongo_models import SensorReadingCreate, MaintenanceNoteCreate

router = APIRouter()

@router.post("/readings", status_code=201)
async def add_sensor_reading(data: SensorReadingCreate, mongo=Depends(get_mongo)):
    doc = data.model_dump()
    doc["timestamp"] = datetime.utcnow()
    result = await mongo["sensor_readings"].insert_one(doc)
    return {"message": "Reading disimpan", "id": str(result.inserted_id)}

@router.get("/readings/{sensor_id}")
async def get_sensor_readings(
    sensor_id: int,
    start: Optional[datetime] = Query(None),
    end:   Optional[datetime] = Query(None),
    mongo=Depends(get_mongo)
):
    query: dict = {"sensor_id": sensor_id}
    if start or end:
        query["timestamp"] = {}
        if start:
            query["timestamp"]["$gte"] = start
        if end:
            query["timestamp"]["$lte"] = end

    cursor = mongo["sensor_readings"].find(query).sort("timestamp", -1).limit(100)
    readings = []
    async for doc in cursor:
        doc["id"] = str(doc.pop("_id"))
        readings.append(doc)
    return readings

@router.get("/readings/rig/{rig_id}")
async def get_readings_by_rig(
    rig_id: int,
    start: Optional[datetime] = Query(None),
    end:   Optional[datetime] = Query(None),
    mongo=Depends(get_mongo)
):
    query: dict = {"rig_id": rig_id}
    if start or end:
        query["timestamp"] = {}
        if start:
            query["timestamp"]["$gte"] = start
        if end:
            query["timestamp"]["$lte"] = end

    cursor = mongo["sensor_readings"].find(query).sort("timestamp", -1).limit(200)
    readings = []
    async for doc in cursor:
        doc["id"] = str(doc.pop("_id"))
        readings.append(doc)
    return readings

@router.post("/maintenance-notes", status_code=201)
async def add_maintenance_note(data: MaintenanceNoteCreate, mongo=Depends(get_mongo)):
    doc = data.model_dump()
    doc["created_at"] = datetime.utcnow()
    result = await mongo["maintenance_notes"].insert_one(doc)
    return {"message": "Catatan maintenance disimpan", "id": str(result.inserted_id)}

@router.get("/maintenance-notes/{maintenance_id}")
async def get_maintenance_notes(maintenance_id: int, mongo=Depends(get_mongo)):
    cursor = mongo["maintenance_notes"].find({"maintenance_id": maintenance_id})
    notes = []
    async for doc in cursor:
        doc["id"] = str(doc.pop("_id"))
        notes.append(doc)
    return notes