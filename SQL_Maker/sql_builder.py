import sqlite3
import pandas as pd
df = pd.read_csv("anime.csv")
conn = sqlite3.connect("anime.db")
df.to_sql("anime", conn, if_exists="replace", index=False)
conn.close()