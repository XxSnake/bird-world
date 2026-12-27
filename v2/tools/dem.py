"""dem.py - Copernicus 30 m heights and Sentinel-2 colour on one local metric grid. Origin: Cangshan Gate, west end of Yu'er Road."""
import numpy as np,rasterio
from rasterio.merge import merge
from rasterio.warp import reproject,Resampling
from rasterio.transform import from_origin
from pyproj import Transformer
T=Transformer.from_crs(4326,32647,always_xy=True);GATE=T.transform(100.15560,25.69723)
E=(600000,2826000,634000,2872000);res=20
if __name__=='__main__':
    src=[rasterio.open(f) for f in('cop_n25e099.tif','cop_n25e100.tif')];m,tr=merge(src,bounds=(99.95,25.5,100.4,26.0));w=(E[2]-E[0])//res;h=(E[3]-E[1])//res
    o=np.zeros((h,w),'f4');reproject(m[0],o,src_transform=tr,src_crs=src[0].crs,dst_transform=from_origin(E[0],E[3],res,res),dst_crs='EPSG:32647',resampling=Resampling.cubic);np.save('dem20.npy',o)
    c=int((GATE[0]-E[0])/res),int((E[3]-GATE[1])/res);print('grid',o.shape,'min/max',o.min(),o.max(),'gate height',o[c[1],c[0]],'gate utm',GATE)
    x,y=T.transform(100.1090,25.6690);print('crest near',o[int((E[3]-y)/res)-150:int((E[3]-y)/res)+150,:int((x-E[0])/res)+40].max())
