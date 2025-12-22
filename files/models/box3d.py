from pydantic import BaseModel
from typing import List, Tuple

class Point3D(BaseModel):
    x: float; y: float; z: float
    def to_tuple(self): return (self.x, self.y, self.z)

class Box3D(BaseModel):
    min_pt: Point3D
    max_pt: Point3D
    label: str  # e.g., "Wall", "Slab"