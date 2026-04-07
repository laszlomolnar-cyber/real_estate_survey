from pydantic import BaseModel, Field
from typing import List, Optional
import uuid, datetime

class Room(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    width_m: float
    length_m: float
    sockets_count: int = 0
    switches_count: int = 0
    lights_count: int = 0
    socket_issue: bool = False
    switch_issue: bool = False
    light_issue: bool = False
    notes: Optional[str] = ""

    @property
    def floor_area_m2(self): return round(self.width_m * self.length_m, 2)
    @property
    def ceiling_area_m2(self): return round(self.width_m * self.length_m, 2)
    def wall_area_m2(self, height): return round(2 * height * (self.width_m + self.length_m), 2)

class Survey(BaseModel):
    id: str
    created_at: str
    status: str = "in_progress"
    height_m: Optional[float] = 0
    rooms: List[Room] = []
