from typing import List
from files.models.box3d import Box3D, Point3D
import ifcopenshell
import ifcopenshell.util.shape

def parse_ifc_to_internal(file_path: str) -> List[Box3D]:
    model = ifcopenshell.open(file_path)
    obstacles = []
    
    # Target structural elements
    classes = ["IfcWall", "IfcSlab", "IfcBeam", "IfcColumn"]
    
    for cls in classes:
        for element in model.by_type(cls):
            if element.Representation:
                # Generate a bounding box
                shape = ifcopenshell.util.shape.get_shape(element)
                # bounding_box returns [[min_x, min_y, min_z], [max_x, max_y, max_z]]
                bbox = ifcopenshell.util.shape.get_bbox(shape)
                
                obstacles.append(Box3D(
                    min_pt=Point3D(x=bbox[0][0], y=bbox[0][1], z=bbox[0][2]),
                    max_pt=Point3D(x=bbox[1][0], y=bbox[1][1], z=bbox[1][2]),
                    label=cls
                ))
    return obstacles