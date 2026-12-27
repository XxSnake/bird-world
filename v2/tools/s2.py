"""s2.py scene out.npy [bands] - read the Dali window of a Sentinel-2 L2A scene (true surface reflectance, 10 m)."""
import sys,os,numpy as np,rasterio
from rasterio.windows import from_bounds
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif',GDAL_HTTP_MULTIPLEX='YES')
E=(600000,2826000,634000,2872000)                      # UTM 47N, crest of Cangshan to the hills east of Erhai
def read(scene,band,box=E,div=1):
    d=scene.split('_')[2];u=f'/vsicurl/https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/47/R/PJ/{d[:4]}/{int(d[4:6])}/{scene}/{band}.tif'
    with rasterio.open(u) as r:
        w=from_bounds(*box,r.transform);h=int((box[3]-box[1])/10/div);q=int((box[2]-box[0])/10/div);return r.read(window=w,out_shape=(r.count,h,q),boundless=False)
if __name__=='__main__':
    np.save(sys.argv[2],np.stack([read(sys.argv[1],b)[0] for b in (sys.argv[3] if len(sys.argv)>3 else 'B04,B03,B02').split(',')],-1))
