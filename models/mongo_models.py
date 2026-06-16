from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List

# ── Sensor Readings ─────────────────────────────────────────

class SensorMetadata(BaseModel):
    recorded_by:      str = "system"
    firmware_version: Optional[str] = None

class SensorReadingCreate(BaseModel):
    sensor_id:   int
    rig_id:      int
    sensor_type: str
    value:       float
    unit:        str
    is_anomaly:  bool = False
    metadata:    Optional[SensorMetadata] = None

class SensorReadingOut(SensorReadingCreate):
    id:        str
    timestamp: datetime

# ── Maintenance Notes ────────────────────────────────────────

class MaintenanceFinding(BaseModel):
    component:    str
    condition:    str
    action_taken: str
    parts_used:   List[str] = []

class Attachment(BaseModel):
    filename: str
    url:      str
    type:     str  # "image", "document", dll

class MaintenanceNoteCreate(BaseModel):
    maintenance_id: int
    rig_id:         int
    notes:          str
    findings:       List[MaintenanceFinding] = []
    attachments:    List[Attachment] = []

class MaintenanceNoteOut(MaintenanceNoteCreate):
    id:         str
    created_at: datetime