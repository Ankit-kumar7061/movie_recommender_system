import os
import base64
import pickle
import streamlit as st
import requests
from dotenv import load_dotenv
import re
from streamlit_option_menu import option_menu

# Load environment variables
load_dotenv()

# =========================================================================
# 0. PAGE CONFIGURATION
# =========================================================================
st.set_page_config(page_title="Movie Recommender", layout="wide", initial_sidebar_state="collapsed")

# =========================================================================
# 1. SETUP & BACKGROUND
# =========================================================================

BACKGROUND_IMAGE_PATH = "bg.png"

def add_bg(image_path):
    try:
        with open(image_path, "rb") as img:
            encoded = base64.b64encode(img.read()).decode()

        st.markdown(
            f"""
            <style>
            .stApp {{
                background-image: linear-gradient(rgba(0, 0, 0, 0.85), rgba(0, 0, 0, 0.85)), 
                url("data:image/png;base64,{encoded}");
                background-size: cover;
                background-position: center;
                background-attachment: fixed;
                background-repeat: no-repeat;
            }}
            </style>
            """,
            unsafe_allow_html=True
        )
    except FileNotFoundError:
        pass

add_bg(BACKGROUND_IMAGE_PATH)

# =========================================================================
# 2. FILE DOWNLOADER
# =========================================================================
BASE_RELEASE_URL = "https://github.com/Ankit-kumar7061/movie_recommender_system/releases/download/v1.0"

def download_file(filename):
    url = f"{BASE_RELEASE_URL}/{filename}"
    if not os.path.exists(filename):
        with st.spinner(f"Downloading: **{filename}**..."):
            try:
                response = requests.get(url, stream=True)
                if response.status_code == 200:
                    with open(filename, "wb") as file:
                        for chunk in response.iter_content(chunk_size=4096): 
                            file.write(chunk)
                else: 
                    return False
            except: 
                return False
    return True

download_file("similarity.pkl")
download_file("movie_list.pkl")

# =========================================================================
# 3. API & LOGIC (Updated for 15 Recommendations)
# =========================================================================

def fetch_poster(movie_id):
    API_KEY = os.getenv("TMDB_API_KEY")
    if not API_KEY: 
        return "https://via.placeholder.com/500?text=API+Missing"
    try:
        data = requests.get(
            f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={API_KEY}"
        ).json()
        return "https://image.tmdb.org/t/p/w500" + data.get("poster_path") \
            if data.get("poster_path") else "https://via.placeholder.com/500"
    except:
        return "https://via.placeholder.com/500"

def recommend(movie):
    try:
        index = movies[movies["title"] == movie].index[0]
        distances = sorted(list(enumerate(similarity[index])), reverse=True, key=lambda x: x[1])[1:15+1]
        
        names, posters = [], []
        for i in distances:
            names.append(movies.iloc[i[0]].title)
            posters.append(fetch_poster(movies.iloc[i[0]].movie_id))
        return names, posters

    except:
        return [], []

# =========================================================================
# 4. LOAD DATA + SORTING
# =========================================================================

try:
    movies = pickle.load(open("movie_list.pkl", "rb"))
    similarity = pickle.load(open("similarity.pkl", "rb"))
    movie_list_raw = movies["title"].tolist()
except:
    st.error("Data Error.")
    st.stop()

def custom_sort_key(title):
    if not title:
        return (4, title)
    first = title[0].lower()
    if 'a' <= first <= 'z':
        return (1, title.lower())
    elif '0' <= first <= '9':
        return (2, title)
    else:
        return (3, title)

movie_list = sorted(movie_list_raw, key=custom_sort_key)

# =========================================================================
# 5. CSS STYLING
# =========================================================================
st.markdown(
    """
    <style>
    header {visibility: hidden;}
    div[data-testid="stToolbar"] {display: none;}
    .block-container {padding-top: 0.5rem;}

    div[data-testid="stImage"] img { 
        border-radius: 10px; 
        transition: 0.3s ease; 
    }
    div[data-testid="stImage"]:hover img {
        transform: scale(1.05);
        box-shadow: 0 0 20px rgba(229, 9, 20, 0.8);
    }
    </style>
    """,
    unsafe_allow_html=True
)

# ===================== MAKE BUTTON ALWAYS RED =======================
st.markdown("""
<style>
.stButton > button {
    background-color: #e50914 !important;
    color: white !important;
    border: none !important;
    padding: 10px 28px;
    font-size: 16px;
    border-radius: 8px;
    font-weight: bold;
    transition: 0.3s ease-in-out;
    box-shadow: 0 0 12px rgba(0,0,0,0.4);
}

.stButton > button:hover {
    background-color: #b20710 !important;
    transform: scale(1.05);
    box-shadow: 0 0 15px rgba(229, 9, 20, 0.7);
}
</style>
""", unsafe_allow_html=True)

# =========================================================================
# 6. PROFESSIONAL MODERN NAVBAR (RIGHT TOP)
# =========================================================================

nav_col1, nav_col2 = st.columns([1.2, 2])

with nav_col1:
    st.markdown("""
        <div style="padding-top: 10px;">
            <h2 style="font-family: 'Arial Black'; margin: 0; color: #e50914; letter-spacing: 1px;">
                MOVIE<span style="color:white;">X</span>
            </h2>
        </div>
    """, unsafe_allow_html=True)

with nav_col2:
    selected = option_menu(
        menu_title=None,
        options=["Home", "About Me", "Contact"],
        icons=["house-door-fill", "person-badge-fill", "envelope-fill"],
        orientation="horizontal",
        default_index=0,
        styles={
            "container": {
                "padding": "8px 20px",
                "background-color": "rgba(0,0,0,0.25)",
                "backdrop-filter": "blur(10px)",
                "border-radius": "10px",
                "border": "1px solid rgba(255,255,255,0.1)",
                "justify-content": "flex-end",
                "box-shadow": "0 4px 15px rgba(0,0,0,0.4)"
            },
            "icon": {"color": "white", "font-size": "16px"},
            "nav-link": {
                "font-size": "15px",
                "color": "white",
                "padding": "8px 18px",
                "margin": "0px 6px",
                "border-radius": "6px",
                "transition": "all 0.25s ease-in-out"
            },
            "nav-link:hover": {
                "background-color": "rgba(255,255,255,0.15)",
                "color": "white",
                "transform": "scale(1.08)",
                "box-shadow": "0 0 10px rgba(229,9,20,0.7)",
                "border": "1px solid rgba(229,9,20,0.5)"
            },
            "nav-link-selected": {
                "background-color": "#e50914",
                "color": "white",
                "font-weight": "bold",
                "box-shadow": "0 0 15px rgba(229,9,20,0.7)",
                "border": "1px solid #e50914"
            }
        }
    )

st.markdown("<hr style='margin-top: 5px; border-color: #333;'>", unsafe_allow_html=True)

# =========================================================================
# 7. PAGE CONTENT (15 Movies Grid)
# =========================================================================

if selected == "Home":
    st.markdown("<h1 style='text-align:center; color:#e50914;'>Movie Recommender</h1>", unsafe_allow_html=True)

    selected_movie = st.selectbox("Select a Movie", movie_list)

    if st.button("Show Recommendation"):
        names, posters = recommend(selected_movie)

        if names:
            st.markdown("---")
            cols = st.columns(5)

            for i in range(0, min(5, len(names))):
                with cols[i]:
                    st.image(posters[i])
                    st.caption(names[i])

            if len(names) > 5:
                cols = st.columns(5)
                for i in range(5, min(10, len(names))):
                    with cols[i - 5]:
                        st.image(posters[i])
                        st.caption(names[i])

            if len(names) > 10:
                cols = st.columns(5)
                for i in range(10, min(15, len(names))):
                    with cols[i - 10]:
                        st.image(posters[i])
                        st.caption(names[i])


elif selected == "About Me":
    st.markdown("<h2 style='color:#e50914;'>👋 About Me</h2>", unsafe_allow_html=True)
    st.write("I'm **Ankit Kumar**, Python Developer & MCA Student.")
    st.write("I build intelligent apps using ML, Streamlit, Django.")

elif selected == "Contact":
    st.markdown("<h2 style='color:#e50914;'>Contact Me</h2>", unsafe_allow_html=True)
    st.write("📱 Phone: +91 70618 45540")
    st.write("🐙 GitHub: https://github.com/Ankit-kumar7061")
    st.write("💼 LinkedIn: https://www.linkedin.com/in/ankit-kumar5")
