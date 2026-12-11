"""Validez de geometrías originales de departamentos con GDAL/GEOS."""
from pathlib import Path
import itertools
import json
import sys
from osgeo import gdal, ogr, osr

gdal.PushErrorHandler("CPLQuietErrorHandler")
file=Path(sys.argv[1])
fragment=file.read_text().split("const embeddedDepartments=",1)[1]
fc,_=json.JSONDecoder().raw_decode(fragment)
wgs=osr.SpatialReference()
wgs.ImportFromEPSG(4326)
wgs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
magna=osr.SpatialReference()
magna.ImportFromEPSG(9377)
magna.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
transform=osr.CoordinateTransformation(wgs,magna)
rec=[]
invalid=[]
for f in fc["features"]:
    label=next((f["properties"][k] for k in f["properties"] if "cnmbr" in k.lower() or "nombre" in k.lower() or "name" in k.lower()),f["properties"])
    geo=ogr.CreateGeometryFromJson(json.dumps(f["geometry"]))
    if not geo or not geo.IsValid():
        invalid.append(label)
        continue
    geo.Transform(transform)
    rec.append((label,geo))
overlaps=[]
for (a,g),(b,h) in itertools.combinations(rec,2):
    if not g.Intersects(h):
        continue
    x=g.Intersection(h)
    if x is None:
        continue
    if x.GetDimension()==2 and x.GetArea()>=10000:
        overlaps.append([a,b,round(x.GetArea()/1e6,5)])
data={"gdal":gdal.VersionInfo("--version"),"units":len(fc["features"]),"invalid":invalid,
      "valid":len(rec),"overlap_at_least_0_01_km2":sorted(overlaps,key=lambda x:-x[2])}
Path(__file__).with_name("topologia.json").write_text(json.dumps(data,ensure_ascii=False,indent=2))
print(json.dumps(data,ensure_ascii=False,indent=2))
