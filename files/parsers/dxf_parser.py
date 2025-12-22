from typing import List
from files.models.box3d import Box3D, Point3D
import ezdxf

def parse_dxf_to_internal(file_path: str, default_height: float = 3.0) -> List[Box3D]:
    doc = ezdxf.readfile(file_path)
    msp = doc.modelspace()
    obstacles = []

    # Process Lines and Polylines as obstacles
    for entity in msp.query('LINE LWPOLYLINE POLYLINE'):
        if entity.dxftype() == 'LINE':
            start, end = entity.dxf.start, entity.dxf.end
            obstacles.append(Box3D(
                min_pt=Point3D(x=min(start.x, end.x), y=min(start.y, end.y), z=0),
                max_pt=Point3D(x=max(start.x, end.x), y=max(start.y, end.y), z=default_height),
                label="DXF_Wall"
            ))
        # Add logic for LWPOLYLINE by iterating through segments...
            
    return obstacles