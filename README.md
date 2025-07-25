# anime-recommender
A Flask-based web application that lets users build a list of their favorite anime and get personalized recommendations.

Users can:

Search for anime by name with autocomplete.

View a list of selected anime along with images.

Remove anime from the list.

Get new recommendations based on similarity of precomputed embeddings.

Features
Anime search with autocomplete: Quickly find anime from a large dataset.

Recommendation engine with embeddings: Uses precomputed vector embeddings for each anime and FAISS for fast similarity search.

Image display: Shows anime cover images next to their names.

Interactive UI: Add and remove anime dynamically.

Session storage: User-selected anime are saved in session during browsing.

Tech Stack
Backend: Flask (Python), FAISS for similarity search

Frontend: HTML, CSS (Flexbox), Bootstrap for styling

Data: Anime dataset in CSV with precomputed embeddings
Thank you to Md Sazzad Siddique for posting their csv data on Kaggle
Link here: https://www.kaggle.com/datasets/sazzadsiddiquelikhon/myanimelist-anime-database-july-2025

Session handling: Flask sessions for storing user lists

