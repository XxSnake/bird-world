"""Convert source textures to the flat format the renderer reads."""
import sys,numpy as np,struct
from PIL import Image
import os
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets','tex')
def conv(src,dst,size=1024,gray=False):
    im=Image.open(f'{D}/{src}.jpg').convert('L' if gray else 'RGB').resize((size,size),Image.LANCZOS)
    a=np.asarray(im); c=1 if gray else 3
    open(f'{D}/{dst}.rtx','wb').write(struct.pack('iii',size,size,c)+a.tobytes())
conv('bark_brown_02_diff','bark'); conv('bark_brown_02_disp','barkD',gray=True)
conv('plastered_wall_diff','plaster'); conv('worn_plaster_wall_diff','plaster2')
conv('dark_wooden_planks_diff','wood'); conv('brown_planks_03_diff','wood2')
conv('granite_tile_diff','granite'); conv('cobblestone_pavement_diff','cobble')
conv('rock_wall_08_diff','rock'); conv('grey_roof_01_diff','tile')
