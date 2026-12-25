import sys,numpy as np,json
sys.path.insert(0,"/home/user/w/sr")
import pyarrow.parquet as pq
t=pq.read_table("/home/user/w/raw/segment.parquet"); print(t.schema.names, t.num_rows)
