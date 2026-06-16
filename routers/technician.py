from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text, select
from pydantic import BaseModel
from typing import Optional
from database import get_db
from models.db_models import Technician

router = APIRouter()

class TechnicianCreate(BaseModel):
    name:           str
    specialization: str
    phone:          Optional[str] = None
    email:          Optional[str] = None

class SpecializationUpdate(BaseModel):
    specialization: str

@router.get("/")
async def get_all_technicians(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Technician))
    return result.scalars().all()

@router.get("/{tech_id}")
async def get_technician(tech_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Technician).where(Technician.tech_id == tech_id))
    tech = result.scalar_one_or_none()
    if not tech:
        raise HTTPException(status_code=404, detail="Teknisi tidak ditemukan")
    return tech

@router.post("/", status_code=201)
async def add_technician(data: TechnicianCreate, db: AsyncSession = Depends(get_db)):
    await db.execute(
        text("CALL sp_add_technician(:name, :spec, :phone, :email)"),
        {
            "name":  data.name,
            "spec":  data.specialization,
            "phone": data.phone,
            "email": data.email
        }
    )
    await db.commit()
    return {"message": "Teknisi berhasil ditambahkan"}

@router.patch("/{tech_id}/specialization")
async def update_specialization(
    tech_id: int,
    data: SpecializationUpdate,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Technician).where(Technician.tech_id == tech_id))
    tech = result.scalar_one_or_none()
    if not tech:
        raise HTTPException(status_code=404, detail="Teknisi tidak ditemukan")
    tech.specialization = data.specialization
    await db.commit()
    return {"message": "Spesialisasi berhasil diperbarui"}