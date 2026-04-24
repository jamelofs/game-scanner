import easyocr
from os import listdir
from os.path import isfile, join
from PIL import Image
import torch
import torchvision
import numpy as np

print(torch.__version__)
print(torchvision.__version__)
print(torch.cuda.is_available())  # True if GPU installed

reader = easyocr.Reader(['en'], gpu=True)
mypath = "screenshots"
onlyfiles = [f for f in listdir(mypath) if isfile(join(mypath, f))]

output = {}
count = 1
for file in onlyfiles:
    print(f"Processing {count}/{len(onlyfiles)}: {file}")
    img = Image.open(join(mypath, file))
    num = img.crop((0, 0, 74, 85))
    name = img.crop((74, 0, 400, 85))
    # num.show()
    # name.show()
    resultNum = reader.readtext(np.array(num))
    resultName = reader.readtext(np.array(name))
    keyNum = -1
    for box, text, conf in resultNum:
        # print(text)
        keyNum = int(text) if text.isdigit() else -1
    for box, text, conf in resultName:
        if "[" not in text or keyNum == -1:
            # print(text)
            output[keyNum] = text
            if(keyNum < 0 or keyNum > 100 or len(resultNum) > 1):
                print(f"Warning: Unusual keyNum {keyNum} in file {file}")
                # img.show()
    count += 1
print(dict(sorted(output.items())))