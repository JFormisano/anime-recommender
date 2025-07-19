from flask import Flask, redirect, url_for, render_template
import faiss
import numpy as np
import pandas as pd

app = Flask(__name__)

#Processing the anime csv and the embeddings index
#f = pd.read_csv("new_anime_data.csv", converters={"embedding": eval})
#df["embedding"] = df["embedding"].apply(np.array)
#index = faiss.read_index('anime_index')

@app.route("/")
def home():
    return "<h1>HELLO<\h1>"

if __name__ == "__main__":
    app.run()