# OCR each scan at 2x; keep TSV
import subprocess,sys
from PIL import Image
for p in sys.argv[1:]:
    im=Image.open(f'scans/{p}.jpg'); im=im.resize((im.width*2,im.height*2),Image.LANCZOS).convert('L'); im.save(f'/tmp/{p}.png')
    subprocess.run(['tesseract',f'/tmp/{p}.png',f'ocr/{p}','-l','heb','--psm','3','tsv'],capture_output=True)
    print(p,flush=True)
