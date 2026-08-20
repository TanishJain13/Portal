import numpy as np

def transform_point(point, from_portal, to_portal):
    """
    Transforms a point from from_portal space to to_portal space.
    point: (x, y) screen coordinates
    from_portal: dict with keys 'center', 'radius', 'rotation' (wait we don't have rotation yet, let's just use center and radius)
    to_portal: dict with keys 'center', 'radius'
    """
    # 1. Translate to origin relative to from_portal
    local_x = point[0] - from_portal['center'][0]
    local_y = point[1] - from_portal['center'][1]
    
    # 2. Scale
    scale_factor = to_portal['radius'] / from_portal['radius']
    scaled_x = local_x * scale_factor
    scaled_y = local_y * scale_factor
    
    # Optional: rotation could be applied here if portals have different rotations
    
    # 3. Translate to to_portal screen coords
    final_x = scaled_x + to_portal['center'][0]
    final_y = scaled_y + to_portal['center'][1]
    
    return int(final_x), int(final_y)

def is_point_in_portal(point, portal):
    """Check if a point is within the portal radius."""
    dist = np.linalg.norm(np.array(point) - np.array(portal['center']))
    return dist < portal['radius']

