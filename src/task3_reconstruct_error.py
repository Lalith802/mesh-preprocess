# src/task3_reconstruct_error.py
import argparse
import os
from pathlib import Path
import numpy as np
import json
import matplotlib.pyplot as plt
from utils import load_mesh, vertices_array, minmax_normalize, unit_sphere_normalize, quantize, dequantize, denormalize, compute_mse_mae, save_mesh_vertices_as_obj

def reconstruct_and_evaluate(mesh_path, out_dir, bins=1024):
    mesh = load_mesh(mesh_path)
    vertices = vertices_array(mesh)
    faces = np.asarray(mesh.faces) if hasattr(mesh, 'faces') else None

    methods = [
        ('minmax', minmax_normalize),
        ('unit_sphere', unit_sphere_normalize)
    ]

    results = []
    for name, fn in methods:
        normalized, meta = fn(vertices)

        if name == 'unit_sphere':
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
        deq = dequantize(q, n_bins=bins)

        if mapping_meta:
            mmn = mapping_meta['mapped_min']
            mmx = mapping_meta['mapped_max']
            deq = deq * (mmx - mmn) + mmn

        reconstructed = denormalize(deq, meta)

        mse, mae = compute_mse_mae(vertices, reconstructed)
        overall_mse = float(np.mean(mse))
        overall_mae = float(np.mean(mae))
        results.append({
            'method': name,
            'mse_per_axis': mse.tolist(),
            'mae_per_axis': mae.tolist(),
            'mse': overall_mse,
            'mae': overall_mae
        })

        # save reconstructed mesh
        recon_out = os.path.join(out_dir, "reconstructed", f"{Path(mesh_path).stem}_{name}_recon.obj")
        Path(os.path.dirname(recon_out)).mkdir(parents=True, exist_ok=True)
        save_mesh_vertices_as_obj(reconstructed, faces, recon_out)

        # plot errors
        fig, ax = plt.subplots(1,2, figsize=(10,4))
        ax[0].bar(['x','y','z'], mse)
        ax[0].set_title(f'{name} MSE per axis (bins={bins})')
        ax[1].bar(['x','y','z'], mae)
        ax[1].set_title(f'{name} MAE per axis (bins={bins})')
        plt.tight_layout()
        fig_path = os.path.join(out_dir, "figures", f"{Path(mesh_path).stem}_{name}_error_bins{bins}.png")
        Path(os.path.dirname(fig_path)).mkdir(parents=True, exist_ok=True)
        plt.savefig(fig_path)
        plt.close(fig)

        print(f"[{name}] MSE per axis: {mse}, MAE per axis: {mae}")
        print(f"[{name}] Saved reconstructed OBJ: {recon_out} and figure: {fig_path}")

    # save summary
    summary_path = os.path.join(out_dir, f"{Path(mesh_path).stem}_recon_summary.json")
    Path(os.path.dirname(summary_path)).mkdir(parents=True, exist_ok=True)
    with open(summary_path, 'w') as f:
        json.dump(results, f, indent=2)
    print("Saved summary JSON:", summary_path)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mesh", help="path to mesh (.obj)")
    parser.add_argument("--out", default="outputs", help="output directory")
    parser.add_argument("--bins", type=int, default=1024, help="quantization bins")
    args = parser.parse_args()
    reconstruct_and_evaluate(args.mesh, args.out, args.bins)
