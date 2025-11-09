# src/task1_inspect.py
import argparse
import json
from pathlib import Path
from utils import load_mesh, vertices_array, stats_for_vertices

def print_stats(stats):
    print("=== Vertex Statistics ===")
    print("Number of vertices:", stats['num_vertices'])
    print("Min per axis (x,y,z):", stats['min'])
    print("Max per axis (x,y,z):", stats['max'])
    print("Mean per axis (x,y,z):", stats['mean'])
    print("Std per axis (x,y,z):", stats['std'])

def main(mesh_path, out_json):
    mesh = load_mesh(mesh_path)
    vertices = vertices_array(mesh)
    stats = stats_for_vertices(vertices)
    print_stats(stats)
    if out_json:
        Path(out_json).parent.mkdir(parents=True, exist_ok=True)
        with open(out_json, 'w') as f:
            json.dump(stats, f, indent=2)
        print("Saved stats to", out_json)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mesh", help="path to .obj mesh")
    parser.add_argument("--out", help="output json file", default="outputs/stats.json")
    args = parser.parse_args()
    main(args.mesh, args.out)
