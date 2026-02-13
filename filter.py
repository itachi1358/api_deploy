import json
import sys

def filter_json_logic(json_path):
    """
    Reads a JSON file containing a list of plot objects (each with 'id', 'coords', 'center').
    Removes any polygon that contains the center of at least one other polygon.
    Keeps only the innermost (non‑containing) polygons.
    Overwrites the original file with the filtered list.
    """
    try:
        from shapely.geometry import Point, Polygon
        SHAPELY_AVAILABLE = True
    except ImportError:
        print("Shapely not installed. Please install it: pip install shapely")
        SHAPELY_AVAILABLE = False
        return

    # 1. Load JSON data
    with open(json_path, 'r') as f:
        data = json.load(f)

    if not data:
        print("No plots found in the JSON file.")
        return

    # 2. Build list of polygons and their center points
    plots = []
    for item in data:
        try:
            coords = item['coords']          # list of [x, y] pairs
            center = item['center']          # [cx, cy]
            # Close the polygon if needed (first != last)
            if coords[0] != coords[-1]:
                coords = coords + [coords[0]]
            poly = Polygon(coords)
            if not poly.is_valid:
                poly = poly.buffer(0)        # fix self‑intersections
            plots.append({
                'id': item['id'],
                'polygon': poly,
                'center': Point(center[0], center[1]),
                'original': item
            })
        except (KeyError, IndexError) as e:
            print(f"Skipping plot due to missing data: {e}")

    # 3. Mark polygons that contain at least one other center
    to_remove = set()
    n = len(plots)
    for i in range(n):
        poly_i = plots[i]['polygon']
        for j in range(n):
            if i == j:
                continue
            # If polygon i contains the center of polygon j -> i is a container
            if poly_i.contains(plots[j]['center']):
                to_remove.add(i)
                break   # no need to check other j for this i

    # 4. Build filtered list (keep plots that are NOT marked for removal)
    filtered = [plots[i]['original'] for i in range(n) if i not in to_remove]

    # 5. Write back to the same JSON file
    with open(json_path, 'w') as f:
        json.dump(filtered, f, indent=2)

    print(f"Removed {len(to_remove)} containing plots. Kept {len(filtered)} plots.")

    with open(json_path, 'w') as f:
        json.dump(filtered, f, indent=2)

    return filtered

if __name__ == "__main__":
    json_path="plots_output_temp.json"
    filter(json_path)



"""
image
|
process1(edge_detection)
|
process2 (Morphological Image Processing)
|
process3 (contrast-> high)
|
work.py(extracts components from satellite iamge)
|
filter.py()
"""