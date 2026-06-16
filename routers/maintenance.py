from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text, select
from pydantic import BaseModel
from datetime import date
from typing import List, Optional
from database import get_db
from models.db_models import MaintenanceRecord

router = APIRouter()

class MaintenanceCreate(BaseModel):
    rig_id:           int
    maintenance_date: date
    maintenance_type: str
    cost:             float
    status:           str = "scheduled"

class AssignTechnician(BaseModel):
    tech_id: int
    role:    str = "technician"

class MaintenanceStatusUpdate(BaseModel):
    status: str

@router.get("/")
async def get_all_maintenances(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(MaintenanceRecord))
    return result.scalars().all()

@router.post("/", status_code=201)
async def create_maintenance(data: MaintenanceCreate, db: AsyncSession = Depends(get_db)):
    await db.execute(
        text("CALL sp_create_maintenance(:rig_id, :date, :type, :cost, :status)"),
        {
            "rig_id": data.rig_id,
            "date":   data.maintenance_date,
            "type":   data.maintenance_type,
            "cost":   data.cost,
            "status": data.status
        }
    )
    await db.commit()
    return {"message": "Maintenance berhasil dibuat"}

# Assign teknisi ke maintenance (dipanggil terpisah per teknisi)
@router.post("/{maintenance_id}/assign", status_code=201)
async def assign_technician(
    maintenance_id: int,
    data: AssignTechnician,
    db: AsyncSession = Depends(get_db)
):
    await db.execute(
        text("CALL sp_assign_technician(:maintenance_id, :tech_id, :role)"),
        {
            "maintenance_id": maintenance_id,
            "tech_id":        data.tech_id,
            "role":           data.role
        }
    )
    await db.commit()
    return {"message": f"Teknisi {data.tech_id} berhasil di-assign ke maintenance {maintenance_id}"}

@router.patch("/{maintenance_id}/status")
async def update_maintenance_status(
    maintenance_id: int,
    data: MaintenanceStatusUpdate,
    db: AsyncSession = Depends(get_db)
):
    await db.execute(
        text("CALL sp_update_maintenance_status(:id, :status)"),
        {"id": maintenance_id, "status": data.status}
    )
    await db.commit()
    return {"message": f"Status maintenance {maintenance_id} diperbarui. Status rig otomatis terupdate via trigger."}