import json
import pandas as pd
from pathlib import Path

# === Locate outputs directory ===
outputs_dir = Path("outputs")

# === Find all *_recon_summary.json files ===
summary_files = sorted(outputs_dir.glob("*_recon_summary.json"))
if not summary_files:
    print("⚠️ No *_recon_summary.json files found in outputs/")
    exit()

rows = []

for file in summary_files:
    try:
        with open(file, "r") as f:
            data = json.load(f)
    except Exception as e:
        print(f"⚠️ Failed to read {file.name}: {e}")
        continue

    mesh_name = file.stem.replace("_recon_summary", "")

    # Expect list of entries, each with method + mse_per_axis + mae_per_axis
    if isinstance(data, list):
        for entry in data:
            method = entry.get("method", "unknown")
            mse = entry.get("mse_per_axis", [])
            mae = entry.get("mae_per_axis", [])
            rows.append({
                "Mesh": mesh_name,
                "Normalization": method,
                "MSE (X)": f"{mse[0]:.3e}" if len(mse) > 0 else "",
                "MSE (Y)": f"{mse[1]:.3e}" if len(mse) > 1 else "",
                "MSE (Z)": f"{mse[2]:.3e}" if len(mse) > 2 else "",
                "MAE (X)": f"{mae[0]:.3e}" if len(mae) > 0 else "",
                "MAE (Y)": f"{mae[1]:.3e}" if len(mae) > 1 else "",
                "MAE (Z)": f"{mae[2]:.3e}" if len(mae) > 2 else "",
                "MSE (avg)": f"{entry.get('mse', 0):.3e}",
                "MAE (avg)": f"{entry.get('mae', 0):.3e}"
            })

    else:
        print(f"⚠️ Unexpected format in {file.name} (expected list)")

# === Generate Markdown table ===
if not rows:
    print("⚠️ No results extracted — check JSON structure.")
    exit()

df = pd.DataFrame(rows)
markdown_table = df.to_markdown(index=False)

# === Save ===
output_md = Path("results_summary.md")
output_md.write_text(markdown_table)

print(f"\n✅ Results summary saved to: {output_md.resolve()}")
print("\n📊 Markdown Table Preview:\n")
print(markdown_table)
