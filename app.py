from flask import Flask, redirect, url_for, render_template, request, session
import faiss
import numpy as np
import pandas as pd

app = Flask(__name__)
app.secret_key  = "akMjdfbA84883k00!@@"

#Processing the anime csv and the embeddings index
#f = pd.read_csv("new_anime_data.csv", converters={"embedding": eval})
#df["embedding"] = df["embedding"].apply(np.array)
#index = faiss.read_index('anime_index')

@app.route("/", methods = ["POST", "GET"])
def anime_form():
    if request.method == "POST":
        anime = request.form["am"]
        if session.get("anime"):
            session["anime"] = session["anime"] + [anime]
        else:
            session["anime"] = [anime] 
        return render_template("animeform.html", display_list = session.get("anime", []), the_length = len(session.get("anime", [])))
    else:
        return render_template("animeform.html", display_list = session.get("anime", []), the_length = len(session.get("anime", [])))

@app.route("/results")
def anime_results():
    return render_template("animeresults.html")

if __name__ == "__main__":
    app.run(debug=True)