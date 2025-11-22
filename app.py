import os
import pickle
import streamlit as st
import requests
from dotenv import load_dotenv

# LOAD .env FILE
load_dotenv()

# -------------------------------
# DOWNLOAD similarity.pkl IF MISSING
# -------------------------------
def download_similarity():
    url = "https://github.com/Ankit-kumar7061/movie_recommender_system/releases/download/v1.0/similarity.pkl"
    filename = "similarity.pkl"

    if not os.path.exists(filename):
        st.write("Downloading similarity.pkl... please wait...")
        response = requests.get(url, stream=True)

        with open(filename, "wb") as file:
            for chunk in response.iter_content(chunk_size=4096):
                file.write(chunk)

        st.write("Download completed: similarity.pkl")

download_similarity()


# -------------------------------
# TMDB POSTER FETCH (LIVE)
# -------------------------------
def fetch_poster(movie_id):
    API_KEY = os.getenv("TMDB_API_KEY")  # 🔥 SAFE WAY (READ FROM .env)

    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={API_KEY}&language=en-US"

    data = requests.get(url).json()
    poster_path = data.get('poster_path')

    if poster_path:
        return "https://image.tmdb.org/t/p/w500" + poster_path
    else:
        return "https://via.placeholder.com/500x750?text=No+Poster"


# -------------------------------
# RECOMMENDATION FUNCTION
# -------------------------------
def recommend(movie):
    index = movies[movies['title'] == movie].index[0]
    distances = sorted(list(enumerate(similarity[index])), reverse=True, key=lambda x: x[1])

    recommended_movie_names = []
    recommended_movie_posters = []

    for i in distances[1:6]:
        movie_id = movies.iloc[i[0]].movie_id
        recommended_movie_names.append(movies.iloc[i[0]].title)
        recommended_movie_posters.append(fetch_poster(movie_id))

    return recommended_movie_names, recommended_movie_posters


# -------------------------------
# STREAMLIT UI
# -------------------------------
st.header('🎬 Movie Recommender System')

movies = pickle.load(open('movie_list.pkl','rb'))
similarity = pickle.load(open('similarity.pkl','rb'))

movie_list = movies['title'].values

selected_movie = st.selectbox(
    "Type or select a movie from the dropdown",
    movie_list
)

if st.button('Show Recommendation'):
    recommended_movie_names, recommended_movie_posters = recommend(selected_movie)
    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.text(recommended_movie_names[0])
        st.image(recommended_movie_posters[0])
    with col2:
        st.text(recommended_movie_names[1])
        st.image(recommended_movie_posters[1])
    with col3:
        st.text(recommended_movie_names[2])
        st.image(recommended_movie_posters[2])
    with col4:
        st.text(recommended_movie_names[3])
        st.image(recommended_movie_posters[3])
    with col5:
        st.text(recommended_movie_names[4])
        st.image(recommended_movie_posters[4])
