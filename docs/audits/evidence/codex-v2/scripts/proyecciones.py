"""Contraste de muestras de la app con PROJ mediante pyproj."""
from pathlib import Path
import json
from math import hypot
import pyproj

p=Path(__file__).resolve().parent
reg=json.loads((p/"resultados.json").read_text())["regiones"]
sup=json.loads((p/"complementario.json").read_text())["complementario"]
nac=pyproj.Transformer.from_crs(4326,9377,always_xy=True)
rob=pyproj.Proj("+proj=robin +lon_0=10 +datum=WGS84")
a,b=nac.transform(-73,4)
s=rob(0,0)[0]/53.67284321  # 10 grados desde meridiano central en el SVG.
s=abs(s)
rows={}
rows["epsg9377"]=[]
for lon,lat,u,v in reg["proj_sample"]:
    x,y=nac.transform(lon,lat)
    rows["epsg9377"].append({"lon":lon,"lat":lat,"difference_m":hypot((u-550)/.00005-(x-a),(480-v)/.00005-(y-b))})
rows["robinson"]=[]
for lon,lat,u,v in sup["world_projection"]:
    x,y=rob(lon,lat)
    rows["robinson"].append({"lon":lon,"lat":lat,"difference_svg_units":hypot(u-(1000+x/s),v-(500-y/s))})
(p/"proyecciones.json").write_text(json.dumps(rows,indent=2))
print(rows)
