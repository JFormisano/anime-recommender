from flask import Flask, redirect, url_for, render_template, request, session, jsonify, flash
import faiss
import numpy as np
import pandas as pd
from dotenv import load_dotenv
import os

#Changes to be made:
#Show a photo next to each anime selected or recommended(current)
#Make bootstrap elements to make website look better
#Add CSS to make the website look better
#Convert into a SQL Database for speed

app = Flask(__name__)
app.secret_key  = os.getenv("SECRET_KEY")

#Processing the anime csv and the embeddings index
question_mark_photo = "https://www.clipartmax.com/png/middle/293-2938578_question-mark-png-question-mark-svg-icon.png"
df = pd.read_csv("anime.csv")
master_embeddings = np.load("embeddings.npy")
the_index = faiss.read_index('anime_index')
anime_to_index = pd.Series(df.index, index=df["title"]).to_dict()
anime_to_index.update(pd.Series(df.index, index=df["title_english"]).to_dict())

def get_photos(anime_list):
    photo_list = []
    for anime in anime_list:
        anime_row = df[df["title"] == anime]
        if not anime_row.empty:
            photo_list.append(anime_row.iloc[0]["image_jpg_url"])
        else:
            photo_list.append(question_mark_photo)
    return photo_list




@app.route("/", methods = ["POST", "GET"])
def anime_form():
    if session.get("no_anime", False):
        session["no_anime"] = False
        flash("ERROR: No vaild anime was submitted\nPlease use the autofill", "error")
    if request.method == "POST":
        if request.form["form_type"] == "add":
            anime = request.form["am"]
            if session.get("anime"):
                session["anime"] = session["anime"] + [anime]
            else:
                session["anime"] = [anime] 
        elif request.form["form_type"] == "delete":
            anime_remove = request.form["anime_name"]
            if anime_remove in session.get("anime", []):
                new_list = session.get("anime").copy()
                new_list.remove(anime_remove)
                session["anime"] = new_list
        return render_template("animeform.html", display_list = session.get("anime", []), the_length = len(session.get("anime", [])), img_list = get_photos(session.get("anime", [])))
    else:
        return render_template("animeform.html", display_list = session.get("anime", []), the_length = len(session.get("anime", [])), img_list = get_photos(session.get("anime", [])))

@app.route("/results")
def anime_results():
    anime_indexes = []
    for anime in session.get("anime", []):
        if anime in anime_to_index.keys():
            anime_indexes.append(anime_to_index.get(anime))
    
    embeddings = []
    for index in anime_indexes:
        embeddings.append(master_embeddings[index])
    
    if len(embeddings) == 0:
        session["no_anime"] = True
        session["anime"] = []
        return redirect(url_for('anime_form'))
    
    avg_fav = np.mean(embeddings, axis = 0)
    D, I = the_index.search(avg_fav.reshape(1,-1), len(embeddings) + 5)
    best_matches = np.array(df["title"])[I.flatten()]
    best_matches = best_matches.tolist()
    for input_anime in session["anime"]:
        if input_anime in best_matches:
            best_matches.remove(input_anime)
    best_matches = best_matches[:5]
    session["anime"] = []
    return render_template("animeresults.html", output_anime = best_matches, output_anime_len = len(best_matches), img_list = get_photos(best_matches))

@app.route("/search", methods = ["GET"])
def search():
    query = request.args.get('q', '')
    query = query.lower()
    possible_keys = []
    for key in anime_to_index.keys():
        if type(key) == str and query == key.lower()[:len(query)]:
            possible_keys.append(key)
        if len(possible_keys) == 10:
            break
    return jsonify(possible_keys)
    

if __name__ == "__main__":
    app.run(debug=True)