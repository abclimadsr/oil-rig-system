from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text, select
from pydantic import BaseModel
from datetime import date
from database import get_db
from models.db_models import OilRig

router = APIRouter()

class OilRigCreate(BaseModel):
    rig_name:          str
    location:          str
    installation_date: date
    status:            str = "active"

class OilRigStatusUpdate(BaseModel):
    status: str

@router.get("/")
async def get_all_oilrigs(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(OilRig))
    return result.scalars().all()

@router.get("/{rig_id}")
async def get_oilrig(rig_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(OilRig).where(OilRig.rig_id == rig_id))
    rig = result.scalar_one_or_none()
    if not rig:
        raise HTTPException(status_code=404, detail="OilRig tidak ditemukan")
    return rig

@router.post("/", status_code=201)
async def add_oilrig(data: OilRigCreate, db: AsyncSession = Depends(get_db)):
    # MySQL stored procedure dipanggil dengan CALL
    await db.execute(
        text("CALL sp_add_oilrig(:name, :location, :install_date, :status)"),
        {
            "name":         data.rig_name,
            "location":     data.location,
            "install_date": data.installation_date,
            "status":       data.status
        }
    )
    await db.commit()
    return {"message": "OilRig berhasil ditambahkan"}

@router.patch("/{rig_id}/status")
async def update_oilrig_status(
    rig_id: int,
    data: OilRigStatusUpdate,
    db: AsyncSession = Depends(get_db)
):
    await db.execute(
        text("CALL sp_update_oilrig_status(:rig_id, :status)"),
        {"rig_id": rig_id, "status": data.status}
    )
    await db.commit()
    return {"message": f"Status OilRig {rig_id} berhasil diperbarui"}

@router.get("/{rig_id}/maintenances")
async def get_maintenance_history(rig_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        text("CALL fn_get_maintenance_history(:rig_id)"),
        {"rig_id": rig_id}
    )
    rows = result.mappings().all()
    return rows