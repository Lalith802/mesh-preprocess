# 🌀 Mesh Preprocessing Pipeline

A Python and Blender-based 3D mesh preprocessing pipeline for normalization, quantization, reconstruction, and visual validation.

---

## 🚀 Features

- **Mesh Inspection:** Load `.obj` models and compute vertex statistics (min, max, mean, std).  
- **Normalization & Quantization:** Supports both *Min–Max* and *Unit–Sphere* normalization with customizable quantization bins.  
- **Reconstruction & Error Metrics:** Dequantizes and reconstructs meshes, computing per-axis MSE and MAE.  
- **Adaptive Quantization (Bonus):** PCA-based alignment for rotation and translation invariance; adaptive binning based on vertex density.  
- **Visualization (Blender 4.x):** Automated rendering overlay of original vs reconstructed meshes for visual error inspection.  

---

## 🛠 Tech Stack

**Languages:** Python 3.11+, Bash  
**3D Renderer:** Blender 4.x (Eevee/Cycles)  
**Libraries Used:**
- NumPy
- Trimesh
- Matplotlib
- Pandas
- scikit-learn
- tqdm
- Open3D *(optional)*

---

## 📂 Repository Structure

```
mesh-preprocess/
├─ data/                     # Input .obj meshes
│   ├─ branch.obj
│   ├─ cylinder.obj
│   └─ ...
├─ outputs/
│   ├─ normalized/
│   ├─ quantized/
│   ├─ reconstructed/
│   ├─ figures/
│   └─ bonus/
├─ src/
│   ├─ utils.py
│   ├─ task1_inspect.py
│   ├─ task2_normalize_quantize.py
│   ├─ task3_reconstruct_error.py
│   └─ bonus_option2_adaptive_quant.py
├─ blender_capture.py        # Blender 4.x overlay render script
├─ run_all.sh                # Batch-run helper
├─ requirements.txt
└─ README.md
```

---

## ⚙️ Setup Instructions

### 1️⃣ Clone the repository
```bash
git clone https://github.com/Lalith802/mesh-preprocess.git
cd mesh-preprocess
```

### 2️⃣ Install dependencies (Python 3.11+)
```bash
pip install numpy trimesh open3d matplotlib pandas tqdm scikit-learn
```

### 3️⃣ Ensure Blender 4.0+ is installed
```bash
brew install --cask blender
```

---

## ▶️ Usage

### Run all tasks automatically for all `.obj` files
```bash
for mesh in data/*.obj; do
  name=$(basename "$mesh" .obj)
  python3.11 src/task1_inspect.py "$mesh" --out "outputs/${name}_stats.json"
  python3.11 src/task2_normalize_quantize.py "$mesh" --out outputs --bins 1024
  python3.11 src/task3_reconstruct_error.py "$mesh" --out outputs --bins 1024
done
```

### Run adaptive quantization (Bonus Option 2)
```bash
python3.11 src/bonus_option2_adaptive_quant.py data/branch.obj --out outputs/bonus
```

### Render comparison overlay using Blender
```bash
/Applications/Blender.app/Contents/MacOS/Blender   --background --python blender_capture.py --   data/branch.obj outputs/reconstructed/branch_minmax_recon.obj outputs/blender_branch_compare.png
```

---

## 📊Results

| Mesh      | Normalization   |   MSE (X) |   MSE (Y) |   MSE (Z) |   MAE (X) |   MAE (Y) |   MAE (Z) |   MSE (avg) |   MAE (avg) |
|:----------|:----------------|----------:|----------:|----------:|----------:|----------:|----------:|------------:|------------:|
| branch    | minmax          | 8.983e-07 | 1.174e-06 | 2.725e-07 | 0.0008187 | 0.000933  | 0.0004503 |   7.815e-07 |   0.000734  |
| branch    | unit_sphere     | 1.181e-06 | 1.174e-06 | 1.182e-06 | 0.0009505 | 0.000933  | 0.0009424 |   1.179e-06 |   0.000942  |
| cylinder  | minmax          | 1.195e-06 | 0         | 1.195e-06 | 0.0009164 | 0         | 0.0009164 |   7.966e-07 |   0.0006109 |
| cylinder  | unit_sphere     | 1.195e-06 | 0         | 1.195e-06 | 0.0009164 | 0         | 0.0009164 |   7.966e-07 |   0.0006109 |
| explosive | minmax          | 5.254e-08 | 2.721e-07 | 4.797e-08 | 0.0001961 | 0.0004384 | 0.0001912 |   1.242e-07 |   0.0002752 |
| explosive | unit_sphere     | 3.134e-07 | 2.721e-07 | 3.199e-07 | 0.0004852 | 0.0004384 | 0.0004893 |   3.018e-07 |   0.000471  |
| fence     | minmax          | 2.636e-07 | 2.069e-07 | 8.521e-11 | 0.0004258 | 0.0003888 | 3.874e-06 |   1.569e-07 |   0.0002728 |
| fence     | unit_sphere     | 2.636e-07 | 3.208e-07 | 2.256e-07 | 0.0004258 | 0.0004751 | 0.0004204 |   2.7e-07   |   0.0004405 |
| girl      | minmax          | 3.148e-07 | 2.595e-07 | 4.2e-08   | 0.0004907 | 0.0004415 | 0.0001774 |   2.054e-07 |   0.0003699 |
| girl      | unit_sphere     | 3.093e-07 | 3.246e-07 | 3.128e-07 | 0.0004834 | 0.0004913 | 0.0004835 |   3.156e-07 |   0.0004861 |
| person    | minmax          | 9.084e-07 | 1.397e-06 | 6.155e-08 | 0.0008201 | 0.00104   | 0.0002149 |   7.89e-07  |   0.0006917 |
| person    | unit_sphere     | 1.383e-06 | 1.626e-06 | 2.532e-06 | 0.001106  | 0.001167  | 0.001381  |   1.847e-06 |   0.001218  |
| table     | minmax          | 4.331e-08 | 1.031e-07 | 3e-07     | 0.0001638 | 0.0002713 | 0.000485  |   1.488e-07 |   0.0003067 |
| table     | unit_sphere     | 2.934e-07 | 3.427e-07 | 3e-07     | 0.0004667 | 0.0005189 | 0.000485  |   3.12e-07  |   0.0004902 |
| talwar    | minmax          | 1.387e-09 | 3.726e-07 | 1.806e-08 | 3.151e-05 | 0.0005371 | 0.0001166 |   1.307e-07 |   0.0002284 |
| talwar    | unit_sphere     | 3.499e-07 | 3.726e-07 | 2.845e-07 | 0.0005179 | 0.0005371 | 0.0004533 |   3.357e-07 |   0.0005028 |

**Observation:**  
Reconstruction errors remain consistently low, confirming quantization fidelity and accurate denormalization.

---

## 🎨 Visualization Example

> The render below demonstrates the overlay of the original (blue) and reconstructed (orange) mesh using Blender’s Eevee renderer.

![Reconstruction Overlay](outputs/Blender_View/blender_branch_compare.png)

---

## 💡 Core Concepts

- **Normalization:** Scales all vertex coordinates to a consistent numerical range.  
- **Quantization:** Compresses floating-point vertex positions into discrete bins.  
- **Reconstruction:** Dequantizes and reverses normalization.  
- **Error Metrics:** Uses MSE and MAE to quantify reconstruction accuracy.  
- **PCA Alignment:** Ensures orientation and translation invariance.  
- **Adaptive Quantization:** Allocates higher bin resolution in dense geometric regions.

---

## 🧰 Outputs

All processed results are stored in the `outputs/` folder:

- **normalized/** → normalized meshes (.obj)  
- **quantized/** → quantized meshes (.obj, .npy)  
- **reconstructed/** → dequantized meshes  
- **figures/** → MSE & MAE plots  
- **bonus/** → adaptive quantization and rotation-invariance results  
- **Blender_View/** → Blender renderings for visual validation  
---

## 🏁 Results Summary

✅ Accurate vertex-level reconstruction  
✅ Low geometric error (MSE ≈ 10⁻⁷)  
✅ PCA-based rotation & translation invariance  
✅ Adaptive quantization confirmed effective  
✅ Visual fidelity validated with Blender overlays  

---

## 👨‍💻 Author

**Lalith Krishna Vallamkonda**  
B.Tech CSE (Data Science) – SRM IST KTR  
RA2211056010095
lv8501@srmist.edu.in

> *“Precision in geometry is the first step toward realism in simulation.”*

---

### ⭐ If you found this project useful, give it a star on GitHub!
