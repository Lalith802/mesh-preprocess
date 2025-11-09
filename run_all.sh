# make sure run_all.sh is executable; if not, set it and run
chmod +x run_all.sh
# run using python3.11 explicitly inside the loop (safer). If run_all.sh calls plain `python3`, run this loop instead:
for mesh in data/*.obj; do
  name=$(basename "$mesh" .obj)
  echo "🔹 Processing $name.obj..."
  python3.11 src/task1_inspect.py "$mesh" --out "outputs/${name}_stats.json"
  python3.11 src/task2_normalize_quantize.py "$mesh" --out outputs --bins 1024
  python3.11 src/task3_reconstruct_error.py "$mesh" --out outputs --bins 1024
done
echo "✅ All done. Check outputs/"
