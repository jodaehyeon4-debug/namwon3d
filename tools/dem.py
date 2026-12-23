from s2 import *
import warnings; warnings.filterwarnings("ignore")
N=2640
r=[]
for la in(35,): 
  for lo in(127,): r.append(read(f"https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N{la}_00_E{lo:03d}_00_DEM/Copernicus_DSM_COG_10_N{la}_00_E{lo:03d}_00_DEM.tif",N,rasterio.enums.Resampling.cubic)[0])
np.save("raw/dem20.npy",r[0].astype(np.float32)); print(r[0].min(),r[0].max())
w=read("https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N33E126_Map.tif",5280,rasterio.enums.Resampling.nearest)[0]
np.save("raw/wc10.npy",w); print(np.unique(w,return_counts=True))
