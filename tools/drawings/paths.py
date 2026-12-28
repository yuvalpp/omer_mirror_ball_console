import os,shutil
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.normpath(HERE+"/../..")+"/"
STEP=ROOT+"hardware/cad/step/"; BUILD=HERE+"/build/"; os.makedirs(BUILD,exist_ok=True)
CHROME=os.environ.get("CHROME") or next((shutil.which(n) for n in("google-chrome","chromium","chromium-browser","chrome") if shutil.which(n)),"google-chrome")
