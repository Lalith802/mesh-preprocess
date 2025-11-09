# src/bonus_option2_adaptive_quant.py
import argparse
import os
from pathlib import Path
import numpy as np
import trimesh
from sklearn.neighbors import NearestNeighbors
import matplotlib.pyplot as plt
import pandas as pd
import json
from utils import vertices_array, save_mesh_vertices_as_obj, denormalize, minmax_normalize, compute_mse_mae

def random_rotation_matrix():
    u1, u2, u3 = np.random.rand(), np.random.rand(), np.random.rand()
    q = np.array([
        np.sqrt(1 - u1) * np.sin(2 * np.pi * u2),
        np.sqrt(1 - u1) * np.cos(2 * np.pi * u2),
        np.sqrt(u1) * np.sin(2 * np.pi * u3),
        np.sqrt(u1) * np.cos(2 * np.pi * u3)
    ])
    q0, q1, q2, q3 = q
    R = np.array([
        [1 - 2*(q2**2 + q3**2), 2*(q1*q2 - q0*q3), 2*(q1*q3 + q0*q2)],
        [2*(q1*q2 + q0*q3), 1 - 2*(q1**2 + q3**2), 2*(q2*q3 - q0*q1)],
        [2*(q1*q3 - q0*q2), 2*(q2*q3 + q0*q1), 1 - 2*(q1**2 + q2**2)]
    ])
    return R

def random_translate_vector(scale=0.1):
    return (np.random.rand(3) - 0.5) * scale

def pca_align(vertices):
    centroid = vertices.mean(axis=0)
    centered = vertices - centroid
    cov = np.cov(centered.T)
    eigvals, eigvecs = np.linalg.eigh(cov)
    idx = np.argsort(eigvals)[::-1]
    eigvecs = eigvecs[:, idx]
    R = eigvecs
    aligned = centered.dot(R)
    return aligned, R, centroid

def inverse_pca_align(vertices_aligned, R, centroid):
    return vertices_aligned.dot(R.T) + centroid

def compute_local_density(vertices, k=8):
    if vertices.shape[0] <= k:
        dists = np.linalg.norm(vertices - vertices.mean(axis=0), axis=1)
        return np.clip(dists, 1e-6, None)
    nbrs = NearestNeighbors(n_neighbors=k+1).fit(vertices)
    distances, _ = nbrs.kneighbors(vertices)
    avg_dists = distances[:, 1:].mean(axis=1)
    avg_dists[avg_dists == 0] = 1e-6
    return avg_dists

def per_vertex_bins_from_density(density, bins_min=256, bins_max=4096):
    inv = 1.0 / density
    inv_norm = (inv - inv.min()) / (inv.max() - inv.min() + 1e-12)
    return (bins_min + inv_norm * (bins_max - bins_min)).astype(np.int32)

def quantize_per_vertex(normed, bins_per_vertex):
    q = np.zeros_like(normed, dtype=np.int32)
    for i in range(normed.shape[0]):
        b = int(bins_per_vertex[i])
        q[i, :] = np.floor(np.clip(normed[i, :], 0, 1) * (b - 1)).astype(np.int32)
    return q

def dequantize_per_vertex(q, bins_per_vertex):
    d = np.zeros_like(q, dtype=float)
    for i in range(q.shape[0]):
        b = int(bins_per_vertex[i])
        d[i, :] = q[i, :].astype(float) / (b - 1)
    return d

def run_bonus(mesh_path, out_dir, n_rot=4, k_nn=8, bins_uniform=1024, bins_min=256, bins_max=4096):
    np.random.seed(42)
    Path(out_dir).mkdir(parents=True, exist_ok=True)

    mesh = trimesh.load(mesh_path, process=False)
    verts_orig = vertices_array(mesh)
    faces = np.asarray(mesh.faces) if hasattr(mesh, 'faces') else None

    summary = []
    for i in range(n_rot):
        R = random_rotation_matrix()
        t = random_translate_vector(scale=0.3)
        verts_rot = verts_orig.dot(R.T) + t

        aligned, R_pca, c = pca_align(verts_rot)
        normed, meta = minmax_normalize(aligned)

        q_uniform = np.floor(np.clip(normed, 0, 1) * (bins_uniform - 1)).astype(np.int32)
        deq_uniform = q_uniform.astype(float) / (bins_uniform - 1)
        recon_uniform = denormalize(deq_uniform, meta)
        recon_uniform_world = inverse_pca_align(recon_uniform, R_pca, c)
        mse_u, mae_u = compute_mse_mae(verts_orig, recon_uniform_world)

        density = compute_local_density(normed, k=k_nn)
        bins_per_v = per_vertex_bins_from_density(density, bins_min, bins_max)
        q_adapt = quantize_per_vertex(normed, bins_per_v)
        deq_adapt = dequantize_per_vertex(q_adapt, bins_per_v)
        recon_adapt = denormalize(deq_adapt, meta)
        recon_adapt_world = inverse_pca_align(recon_adapt, R_pca, c)
        mse_a, mae_a = compute_mse_mae(verts_orig, recon_adapt_world)

        summary.append({
            "rotation": i,
            "mse_uniform": float(np.mean(mse_u)),
            "mae_uniform": float(np.mean(mae_u)),
            "mse_adaptive": float(np.mean(mse_a)),
            "mae_adaptive": float(np.mean(mae_a)),
            "mean_bins": int(bins_per_v.mean())
        })

    df = pd.DataFrame(summary)
    csv_path = Path(out_dir) / "summary_table.csv"
    df.to_csv(csv_path, index=False)
    plt.figure(figsize=(8,4))
    plt.plot(df["rotation"], df["mse_uniform"], "-o", label="Uniform")
    plt.plot(df["rotation"], df["mse_adaptive"], "-o", label="Adaptive")
    plt.title("MSE Comparison per Rotation")
    plt.xlabel("Rotation Index")
    plt.ylabel("Mean MSE")
    plt.legend()
    plt.tight_layout()
    fig_path = Path(out_dir) / "mse_comparison.png"
    plt.savefig(fig_path)
    print(f"✅ Done! Summary saved at {csv_path} and {fig_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mesh", help="path to mesh (.obj)")
    parser.add_argument("--out", default="outputs/bonus", help="output directory")
    args = parser.parse_args()
    run_bonus(args.mesh, args.out)
