import streamlit as st
import random
import time

# Initialize session state variables
def initialize_game():
    """Initialize or reset the game state"""
    if 'game_initialized' not in st.session_state:
        st.session_state.game_initialized = True
        st.session_state.target_number = random.randint(1, 100)
        st.session_state.attempts = 0
        st.session_state.max_attempts = 10
        st.session_state.game_over = False
        st.session_state.won = False
        st.session_state.guess_history = []
        st.session_state.feedback = ""
        st.session_state.total_games = 0
        st.session_state.total_wins = 0

def reset_game():
    """Reset the game for a new round"""
    st.session_state.target_number = random.randint(1, 100)
    st.session_state.attempts = 0
    st.session_state.game_over = False
    st.session_state.won = False
    st.session_state.guess_history = []
    st.session_state.feedback = ""
    st.session_state.total_games += 1

def make_guess(guess):
    """Process a player's guess"""
    if st.session_state.game_over:
        return
    
    st.session_state.attempts += 1
    st.session_state.guess_history.append(guess)
    
    if guess == st.session_state.target_number:
        st.session_state.won = True
        st.session_state.game_over = True
        st.session_state.total_wins += 1
        st.session_state.feedback = f"🎉 Congratulations! You guessed it in {st.session_state.attempts} attempts!"
    elif guess < st.session_state.target_number:
        st.session_state.feedback = f"📈 Too low! Try a higher number."
    else:
        st.session_state.feedback = f"📉 Too high! Try a lower number."
    
    # Check if max attempts reached
    if st.session_state.attempts >= st.session_state.max_attempts and not st.session_state.won:
        st.session_state.game_over = True
        st.session_state.feedback = f"😔 Game Over! The number was {st.session_state.target_number}. Better luck next time!"

def get_difficulty_range():
    """Get the number range based on selected difficulty"""
    difficulty_ranges = {
        "Easy (1-50)": (1, 50),
        "Medium (1-100)": (1, 100),
        "Hard (1-200)": (1, 200)
    }
    return difficulty_ranges.get(st.session_state.get('difficulty', 'Medium (1-100)'), (1, 100))

def main():
    # Initialize the game
    initialize_game()
    
    # App title and description
    st.title("🎯 Number Guessing Game")
    st.markdown("---")
    st.markdown("**Welcome to the Number Guessing Game!** I'm thinking of a number, can you guess it?")
    
    # Sidebar for game settings and statistics
    with st.sidebar:
        st.header("🎮 Game Settings")
        
        # Difficulty selection
        difficulty = st.selectbox(
            "Choose Difficulty:",
            ["Easy (1-50)", "Medium (1-100)", "Hard (1-200)"],
            index=1,
            key='difficulty'
        )
        
        # Update target number range if difficulty changed
        min_num, max_num = get_difficulty_range()
        if hasattr(st.session_state, 'last_difficulty') and st.session_state.last_difficulty != difficulty:
            reset_game()
            st.session_state.target_number = random.randint(min_num, max_num)
        st.session_state.last_difficulty = difficulty
        
        st.markdown("---")
        st.header("📊 Statistics")
        if st.session_state.total_games > 0:
            win_rate = (st.session_state.total_wins / st.session_state.total_games) * 100
            st.metric("Games Played", st.session_state.total_games)
            st.metric("Games Won", st.session_state.total_wins)
            st.metric("Win Rate", f"{win_rate:.1f}%")
        else:
            st.info("Play your first game to see statistics!")
    
    # Main game area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Game info
        min_num, max_num = get_difficulty_range()
        st.info(f"🎯 Guess a number between **{min_num}** and **{max_num}**")
        
        # Display current game status
        attempts_left = st.session_state.max_attempts - st.session_state.attempts
        if not st.session_state.game_over:
            st.markdown(f"**Attempts remaining:** {attempts_left}")
        
        # Input field for guesses
        if not st.session_state.game_over:
            guess_input = st.number_input(
                "Enter your guess:",
                min_value=min_num,
                max_value=max_num,
                value=min_num,
                step=1,
                key="guess_input"
            )
            
            # Guess button
            if st.button("🎯 Make Guess", type="primary", use_container_width=True):
                if min_num <= guess_input <= max_num:
                    make_guess(guess_input)
                    st.rerun()
                else:
                    st.error(f"Please enter a number between {min_num} and {max_num}")
        
        # Display feedback
        if st.session_state.feedback:
            if st.session_state.won:
                st.success(st.session_state.feedback)
            elif st.session_state.game_over:
                st.error(st.session_state.feedback)
            else:
                st.warning(st.session_state.feedback)
    
    with col2:
        # Game controls
        if st.session_state.game_over:
            if st.button("🔄 New Game", type="primary", use_container_width=True):
                reset_game()
                min_num, max_num = get_difficulty_range()
                st.session_state.target_number = random.randint(min_num, max_num)
                st.rerun()
        
        if st.button("🔄 Reset Statistics", use_container_width=True):
            st.session_state.total_games = 0
            st.session_state.total_wins = 0
            st.success("Statistics reset!")
            time.sleep(1)
            st.rerun()
    
    # Guess history
    if st.session_state.guess_history:
        st.markdown("---")
        st.subheader("📝 Your Guesses")
        
        # Display guess history in a nice format
        history_cols = st.columns(min(len(st.session_state.guess_history), 5))
        for i, guess in enumerate(st.session_state.guess_history[-5:]):  # Show last 5 guesses
            with history_cols[i % 5]:
                if guess == st.session_state.target_number:
                    st.success(f"✅ {guess}")
                elif guess < st.session_state.target_number:
                    st.info(f"📈 {guess}")
                else:
                    st.info(f"📉 {guess}")
        
        if len(st.session_state.guess_history) > 5:
            with st.expander("View All Guesses"):
                for i, guess in enumerate(st.session_state.guess_history, 1):
                    if guess == st.session_state.target_number:
                        st.write(f"Guess {i}: **{guess}** ✅ (Correct!)")
                    elif guess < st.session_state.target_number:
                        st.write(f"Guess {i}: **{guess}** 📈 (Too low)")
                    else:
                        st.write(f"Guess {i}: **{guess}** 📉 (Too high)")
    
    # Game rules and instructions
    with st.expander("📋 How to Play"):
        st.markdown("""
        **Game Rules:**
        1. The computer thinks of a random number within your chosen difficulty range
        2. You have **10 attempts** to guess the correct number
        3. After each guess, you'll get feedback:
           - 📈 **Too low**: Your guess is smaller than the target
           - 📉 **Too high**: Your guess is larger than the target
           - ✅ **Correct**: You found the number!
        4. Win by guessing the correct number within the attempt limit
        5. Use the feedback to narrow down your next guess
        
        **Difficulty Levels:**
        - **Easy**: Numbers from 1 to 50
        - **Medium**: Numbers from 1 to 100  
        - **Hard**: Numbers from 1 to 200
        
        **Tips:**
        - Use a binary search strategy (start with the middle number)
        - Pay attention to the feedback after each guess
        - Keep track of your previous guesses to avoid repeating them
        """)

if __name__ == "__main__":
    main()
    custom_st_style = """
    <style>
    #MainMenu {visibility: hidden;}     /* Hides the hamburger menu */
    header {visibility: hidden;}       /* Hides the header */
    footer {visibility: hidden;}       /* Hides the default footer */
    
    /* Add custom footer */
    .custom-footer {
        position: fixed;
        left: 0;
        bottom: 0;
        width: 100%;
        background-color: #0e1117; /* dark background */
        color: #fafafa;            
        text-align: center;
        padding: 10px;
        font-size: 14px;
        border-top: 1px solid #444;
        z-index: 100;
    }

    .custom-footer a {
        color: #61dafb; /* link color (light blue) */
        text-decoration: none;
        margin: 0 8px;
    }

    .custom-footer a:hover {
        text-decoration: underline;
    }

    /* Responsive design */
    @media (max-width: 768px) {
        .custom-footer {
            font-size: 12px;
            padding: 8px;
        }
    }

    @media (max-width: 480px) {
        .custom-footer {
            font-size: 11px;
            padding: 6px;
        }
    }
    </style>

    <div class="custom-footer">
        Built by <b>Goodnews</b> © 2025 | Powered  by Streamlit <br>
        <a href="https://github.com/yourusername" target="_blank">GitHub</a> |
        
    </div>
"""
st.markdown(custom_st_style, unsafe_allow_html=True)
