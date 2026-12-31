import subprocess,shutil
from pathlib import Path
root=Path(__file__).parent
subprocess.run(["npm","run","build"],cwd=root,check=True)
dst=root/"public"
dst.mkdir(exist_ok=True)
for path in dst.iterdir():
    if path.is_dir():
        shutil.rmtree(path)
    else:
        path.unlink()
for path in (root/"frontend"/"dist").iterdir():
    target=dst/path.name
    if path.is_dir():
        shutil.copytree(path,target)
    else:
        shutil.copy2(path,target)
