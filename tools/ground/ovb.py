import pyarrow.dataset as ds,pyarrow.fs as fs,pyarrow.compute as pc,pyarrow.parquet as pq,time,sys,re
t=time.time(); import inspect
src=open("ov.py").read(); m=re.search(r"release/([0-9\-\.]+)",src); rel=m[1] if m else None; print(rel)
s3=fs.S3FileSystem(anonymous=True,region="us-west-2")
d=ds.dataset(f"overturemaps-us-west-2/release/{rel}/theme=buildings/type=building/",filesystem=s3,format="parquet")
b=(127.15,35.17,127.75,35.69); f=(pc.field("bbox","xmin")>b[0])&(pc.field("bbox","xmin")<b[2])&(pc.field("bbox","ymin")>b[1])&(pc.field("bbox","ymin")<b[3])
T=d.to_table(filter=f,columns=["id","geometry","height","num_floors","sources","class","subtype"]); print(T.num_rows,round(time.time()-t,1)); pq.write_table(T,"raw/building_ov.parquet")
