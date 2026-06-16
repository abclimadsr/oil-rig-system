from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text, select
from pydantic import BaseModel
from datetime import date
from database import get_db
from models.db_models import Sensor

router = APIRouter()

class SensorCreate(BaseModel):
    rig_id:            int
    sensor_type:       str
    installation_date: date
    status:            str = "active"

class SensorStatusUpdate(BaseModel):
    status: str

@router.get("/")
async def get_all_sensors(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Sensor))
    return result.scalars().all()

@router.get("/rig/{rig_id}")
async def get_sensors_by_rig(rig_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        text("CALL fn_get_sensors_by_rig(:rig_id)"),
        {"rig_id": rig_id}
    )
    return result.mappings().all()

@router.post("/", status_code=201)
async def add_sensor(data: SensorCreate, db: AsyncSession = Depends(get_db)):
    await db.execute(
        text("CALL sp_add_sensor(:rig_id, :sensor_type, :install_date, :status)"),
        {
            "rig_id":       data.rig_id,
            "sensor_type":  data.sensor_type,
            "install_date": data.installation_date,
            "status":       data.status
        }
    )
    await db.commit()
    return {"message": "Sensor berhasil ditambahkan"}

@router.patch("/{sensor_id}/status")
async def update_sensor_status(
    sensor_id: int,
    data: SensorStatusUpdate,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Sensor).where(Sensor.sensor_id == sensor_id))
    sensor = result.scalar_one_or_none()
    if not sensor:
        raise HTTPException(status_code=404, detail="Sensor tidak ditemukan")
    sensor.status = data.status
    await db.commit()
    return {"message": f"Status sensor {sensor_id} berhasil diperbarui"}