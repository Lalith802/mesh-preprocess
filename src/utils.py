# src/utils.py
import numpy as np
import trimesh

def load_mesh(path):
    mesh = trimesh.load(path, process=False)
    if not hasattr(mesh, 'vertices'):
        raise ValueError(f"No vertices found in mesh: {path}")
    return mesh

def vertices_array(mesh):
    return np.asarray(mesh.vertices, dtype=float)

def save_mesh_vertices_as_obj(vertices, faces, out_path):
    # faces can be None
    mesh = trimesh.Trimesh(vertices=vertices, faces=faces, process=False)
    mesh.export(out_path)

def stats_for_vertices(vertices):
    stats = {}
    stats['num_vertices'] = int(vertices.shape[0])
    stats['min'] = vertices.min(axis=0).tolist()
    stats['max'] = vertices.max(axis=0).tolist()
    stats['mean'] = vertices.mean(axis=0).tolist()
    stats['std'] = vertices.std(axis=0).tolist()
    return stats

def minmax_normalize(vertices):
    vmin = vertices.min(axis=0)
    vmax = vertices.max(axis=0)
    denom = (vmax - vmin)
    denom[denom == 0] = 1.0
    normalized = (vertices - vmin) / denom
    meta = {'method': 'minmax', 'vmin': vmin.tolist(), 'vmax': vmax.tolist()}
    return normalized, meta

def unit_sphere_normalize(vertices):
    centroid = vertices.mean(axis=0)
    centered = vertices - centroid
    dists = np.linalg.norm(centered, axis=1)
    maxd = float(dists.max()) if dists.size > 0 else 1.0
    if maxd == 0.0:
        maxd = 1.0
    normalized = centered / maxd
    meta = {'method': 'unit_sphere', 'centroid': centroid.tolist(), 'scale': float(maxd)}
    return normalized, meta

def zscore_normalize(vertices):
    mu = vertices.mean(axis=0)
    sigma = vertices.std(axis=0)
    sigma[sigma == 0] = 1.0
    normalized = (vertices - mu) / sigma
    meta = {'method': 'zscore', 'mu': mu.tolist(), 'sigma': sigma.tolist()}
    return normalized, meta

def quantize(normalized_vertices, n_bins=1024):
    nv = np.clip(normalized_vertices, 0.0, 1.0)
    q = np.floor(nv * (n_bins - 1)).astype(np.int32)
    meta = {'n_bins': int(n_bins)}
    return q, meta

def dequantize(q_vertices, n_bins=1024):
    return q_vertices.astype(float) / (n_bins - 1)

def denormalize(normalized_vertices, meta):
    method = meta.get('method')
    if method == 'minmax':
        vmin = np.asarray(meta['vmin'])
        vmax = np.asarray(meta['vmax'])
        return normalized_vertices * (vmax - vmin) + vmin
    elif method == 'unit_sphere':
        centroid = np.asarray(meta['centroid'])
        scale = float(meta['scale'])
        return normalized_vertices * scale + centroid
    elif method == 'zscore':
        mu = np.asarray(meta['mu'])
        sigma = np.asarray(meta['sigma'])
        return normalized_vertices * sigma + mu
    else:
        raise ValueError("Unknown normalization meta")

def compute_mse_mae(original, reconstructed):
    diff = original - reconstructed
    mse = np.mean(diff ** 2, axis=0)
    mae = np.mean(np.abs(diff), axis=0)
    return mse, mae
