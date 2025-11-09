# src/task2_normalize_quantize.py
import argparse
import os
from pathlib import Path
import numpy as np
from utils import load_mesh, vertices_array, minmax_normalize, unit_sphere_normalize, quantize, save_mesh_vertices_as_obj

def save_vertices_obj(vertices, faces, out_path):
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    save_mesh_vertices_as_obj(vertices, faces, out_path)

def run(mesh_path, out_dir, bins=1024):
    mesh = load_mesh(mesh_path)
    vertices = vertices_array(mesh)
    faces = np.asarray(mesh.faces) if hasattr(mesh, 'faces') else None

    norm_methods = [
        ('minmax', minmax_normalize),
        ('unit_sphere', unit_sphere_normalize)
    ]

    for name, fn in norm_methods:
        normalized, meta = fn(vertices)

        if name == 'unit_sphere':
            # map normalized (roughly in [-1,1]) to [0,1] for quantization
            minv = normalized.min()
            maxv = normalized.max()
            if maxv - minv == 0:
                norm_for_q = np.clip(normalized, 0.0, 1.0)
            else:
                norm_for_q = (normalized - minv) / (maxv - minv)
            mapping_meta = {'mapped_min': float(minv), 'mapped_max': float(maxv)}
        else:
            norm_for_q = normalized
            mapping_meta = None

        q, _ = quantize(norm_for_q, n_bins=bins)
        # Save integer quantized arrays
        q_npy_path = os.path.join(out_dir, "quantized", f"{Path(mesh_path).stem}_{name}_q{bins}.npy")
        Path(os.path.dirname(q_npy_path)).mkdir(parents=True, exist_ok=True)
        np.save(q_npy_path, q)

        # Save normalized obj (as floating coordinates)
        norm_out = os.path.join(out_dir, "normalized", f"{Path(mesh_path).stem}_{name}.obj")
        save_vertices_obj(normalized, faces, norm_out)

        # Save quantized obj (convert ints back to floats in [0,1] for viewing)
        quant_out_coords = (q.astype(float) / (bins - 1))
        quant_out = os.path.join(out_dir, "quantized", f"{Path(mesh_path).stem}_{name}_q{bins}.obj")
        save_vertices_obj(quant_out_coords, faces, quant_out)

        print(f"[{name}] saved normalized OBJ: {norm_out}")
        print(f"[{name}] saved quantized OBJ: {quant_out}")
        print(f"[{name}] saved quantized ints: {q_npy_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mesh", help="path to mesh (.obj)")
    parser.add_argument("--out", default="outputs", help="output directory")
    parser.add_argument("--bins", type=int, default=1024, help="quantization bins")
    args = parser.parse_args()
    run(args.mesh, args.out, bins=args.bins)
