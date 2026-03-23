import streamlit as st
import random
import pandas as pd
import os
import base64

def set_bg(image_file):
    with open(image_file, "rb") as f:
        data = f.read()
    encoded = base64.b64encode(data).decode()

    page_bg_img = f"""
    <style>
    .stApp {{
        background-image: url("data:image/png;base64,{encoded}");
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
    }}
    </style>
    """

    st.markdown(page_bg_img, unsafe_allow_html=True)

set_bg("bg2.jpg")
# File to store leaderboard
LEADERBOARD_FILE = "leaderboard.csv"

# Initialize leaderboard file
if not os.path.exists(LEADERBOARD_FILE):
    df = pd.DataFrame(columns=["Name", "Attempts"])
    df.to_csv(LEADERBOARD_FILE, index=False)

# Load leaderboard
leaderboard = pd.read_csv(LEADERBOARD_FILE)

# Initialize session state
if "number" not in st.session_state:
    st.session_state.number = random.randint(1, 100)
    st.session_state.attempts = 0
    st.session_state.max_attempts = 10
    st.session_state.game_over = False

st.title("🎯 Number Guessing Game with Leaderboard")

name = st.text_input("Enter your name:")

guess = st.number_input("Enter your guess:", min_value=1, max_value=100, step=1)

if st.button("Submit Guess"):
    if not st.session_state.game_over:
        st.session_state.attempts += 1

        if guess < st.session_state.number:
            st.warning("📉 Too low!")
        elif guess > st.session_state.number:
            st.warning("📈 Too high!")
        else:
            st.success("🎉 Correct! You guessed the number!")
            st.session_state.game_over = True

            # Save score
            if name:
                new_score = pd.DataFrame([[name, st.session_state.attempts]],
                                         columns=["Name", "Attempts"])
                leaderboard = pd.concat([leaderboard, new_score], ignore_index=True)
                leaderboard = leaderboard.sort_values(by="Attempts")
                leaderboard.to_csv(LEADERBOARD_FILE, index=False)

        if st.session_state.attempts >= st.session_state.max_attempts:
            st.error(f"❌ Game Over! The number was {st.session_state.number}")
            st.session_state.game_over = True

# Show attempts
st.write(f"Attempts: {st.session_state.attempts}/{st.session_state.max_attempts}")

# Restart button
if st.button("🔄 Restart Game"):
    st.session_state.number = random.randint(1, 100)
    st.session_state.attempts = 0
    st.session_state.game_over = False
    st.rerun()

# Sort leaderboard
leaderboard = leaderboard.sort_values(by="Attempts").reset_index(drop=True)

# Add Rank
leaderboard["Rank"] = leaderboard.index + 1

# Add Avatar URL
leaderboard["Avatar"] = leaderboard["Name"].apply(
    lambda name: f"https://api.dicebear.com/7.x/initials/svg?seed={name}"
)

# Reorder columns
leaderboard = leaderboard[["Rank", "Avatar", "Name", "Attempts"]]

st.subheader("🏆 Leaderboard")

# Display with avatars
for i, row in leaderboard.head(10).iterrows():
    col1, col2, col3, col4 = st.columns([1, 2, 3, 2])

    with col1:
        st.write(f"#{row['Rank']}")

    with col2:
        st.image(row["Avatar"], width=50)

    with col3:
        st.write(row["Name"])

    with col4:
        st.write(f"{row['Attempts']} attempts")

if st.button("🗑️ Reset Leaderboard"):
    df = pd.DataFrame(columns=["Name", "Attempts"])
    df.to_csv("leaderboard.csv", index=False)
    st.success("Leaderboard has been reset!")
    st.rerun()