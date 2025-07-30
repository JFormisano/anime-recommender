from flask import Flask, redirect, url_for, render_template, request, session, jsonify, flash
import faiss
import numpy as np
import pandas as pd
from dotenv import load_dotenv
import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__)
app.secret_key  = os.getenv("SECRET_KEY")

#Processing the embeddings index
question_mark_photo = "https://www.clipartmax.com/png/middle/293-2938578_question-mark-png-question-mark-svg-icon.png"
master_embeddings = np.load(os.path.join(BASE_DIR, "embeddings.npy"))
the_index = faiss.read_index(os.path.join(BASE_DIR, "anime_index"))

def get_photos(anime_list):
    conn = sqlite3.connect("anime.db")
    cursor = conn.cursor()
    photo_list = []
    for anime in anime_list:
        cursor.execute("SELECT image_jpg_url FROM anime WHERE title = ?", (anime,))
        a_photo = cursor.fetchone()
        if a_photo != None:
            photo_list.append(a_photo[0])
        else:
            photo_list.append(question_mark_photo)
    conn.close()
    return photo_list




@app.route("/", methods = ["POST", "GET"])
def anime_form():
    session["results"] = []
    session["cashe"] = []
    session["first"] = True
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

@app.route("/results", methods = ["POST", "GET"])
def anime_results():
    add_anime = 5
    cashe_anime = 25
    if len(session.get("cashe", [])) < add_anime:
        anime_indexes = []
        conn = sqlite3.connect("anime.db")
        cursor = conn.cursor()
        for anime in session.get("anime", []):
            cursor.execute('SELECT "index" FROM anime WHERE title = ?', (anime,))
            index_lookup = cursor.fetchone()
            if index_lookup != None:
                anime_indexes.append(index_lookup[0])
        
        embeddings = []
        for index in anime_indexes:
            embeddings.append(master_embeddings[index])
        
        if len(embeddings) == 0:
            session["no_anime"] = True
            session["anime"] = []
            conn.close()
            return redirect(url_for("anime_form"))
        
        avg_fav = np.mean(embeddings, axis = 0)
        D, I = the_index.search(avg_fav.reshape(1,-1), len(embeddings) + len(session.get("results", [])) + cashe_anime)
        best_matches_indexes = I.flatten().tolist()
        best_matches = []
        for a_index in best_matches_indexes:
            cursor.execute('SELECT title FROM anime WHERE "index" = ?', (a_index,))
            a_title = cursor.fetchone()
            if a_title != None:
                best_matches.append(a_title[0])
        conn.close()
        for input_anime in session["anime"]:
            if input_anime in best_matches:
                best_matches.remove(input_anime)
        for exsiting_anime in session.get("results", []):
            if exsiting_anime in best_matches:
                best_matches.remove(exsiting_anime)
        session["cashe"] = best_matches

    if session.get("first") or request.method == "POST":
        session["first"] = False
        session["results"] = session.get("results", []) + session["cashe"][:add_anime]
        session["cashe"] = session["cashe"][add_anime:]

    all_info = []
    conn = sqlite3.connect("anime.db")
    cursor = conn.cursor()
    for a_title in session.get("results"):
        cursor.execute('SELECT title, title_english, synopsis FROM anime WHERE "title" = ?', (a_title,))
        a_info = cursor.fetchone()
        if a_info != None:
            all_info.append(a_info)
    conn.close()
    return render_template("animeresults.html", output_anime = all_info, output_anime_len = len(all_info), img_list = get_photos(session.get("results", [])))

@app.route("/search", methods = ["GET"])
def search():
    conn = sqlite3.connect("anime.db")
    cursor = conn.cursor()
    query = request.args.get('q', '')
    query = query.lower()
    query = query + "%"
    cursor.execute("SELECT title FROM anime WHERE title LIKE ?", (query,))
    animes = cursor.fetchmany(10)
    cursor.execute("SELECT title_english FROM anime WHERE title_english LIKE ?", (query,))
    animes_english = cursor.fetchmany(10)
    result = []
    while (animes != None and animes_english != None) and (len(animes) != 0 or len(animes_english) != 0):
        if len(animes) != 0:
            possible_anime = animes.pop(0)[0]
            if possible_anime not in result:
                result.append(possible_anime)
        if len(animes_english) != 0:
            possible_anime = animes_english.pop(0)[0]
            if possible_anime not in result:
                result.append(possible_anime)
    conn.close()
    return jsonify(result)


if __name__ == "__main__":
    app.run()
