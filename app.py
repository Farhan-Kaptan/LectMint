import streamlit as st
import gemini_client, helpers, config, ui

# -------------------------------------- Constants --------------------------
DEFAULT = {
    "link": None,
    "notes": None,
    "cards": None,
    "card_pos": 0,
    "quiz": None,
    "quiz_problems": [],
    "quiz_submitted": False,
    "log": [],
    "video_time": 0
}

# -------------------------------------- init_state() ----------------------------------------
def init_state():
    for key, value in DEFAULT.items():
        if key not in st.session_state:
            st.session_state[key] = value.copy() if isinstance(value, list) else value

# -------------------------------------- reset_state() ------------------------------------------
def reset_state():
    for key, value in DEFAULT.items():
        st.session_state[key] = value.copy() if isinstance(value, list) else value
    st.rerun()

# -------------------------------------- show_input_screen() ------------------------------------
def show_input_screen(client, level, language):
    ui.render_landing_hero(level, language)
    with st.form("lecture_form"):
        url = st.text_input(
            "Paste YouTube lecture link",
            placeholder="https://www.youtube.com/watch?v=..."
        )
        submitted = st.form_submit_button("Build Study Kit", type="primary", width="stretch")

    status = st.container()

    ui.render_landing_features()

    with status:
        if submitted:
            if client is None:
                st.error("API key missing. Add GEMINI_API_KEY to your .env file.")
                st.stop()

            vid_id = helpers.youtube_id(url)
            if vid_id is None:
                st.error("That doesn't look like a YouTube video link.")
                st.stop()

            st.session_state.link = "https://www.youtube.com/watch?v=" + vid_id
            with st.spinner("Analyzing lecture... keep sidebar settings unchanged until done."):
                try:
                    st.session_state.notes = gemini_client.extract_notes(
                        client,
                        st.session_state.link,
                        level,
                        language,
                        st.session_state.log
                     )
                    st.rerun()
                except Exception as e:
                    st.error(helpers.friendly_error(e))
                    st.session_state.link = None
        

# -------------------------------------- show_flashcard_tab() ------------------------------------
def show_flashcard_tab(client, count, language):
    if not st.session_state.cards:
        if st.button("Generate Flashcards", width="stretch", type="primary"):
            with st.spinner("Generating flashcards... please wait before clicking other controls."):
                try:
                    st.session_state.cards = gemini_client.make_flashcards(
                        client, 
                        st.session_state.notes, 
                        count,
                        language,
                        st.session_state.log)
                    st.rerun()
                except Exception as e:
                    st.error(helpers.friendly_error(e))
    else:
        cards = st.session_state.cards
        idx = st.session_state.card_pos % len(cards)
        box = cards[idx]

        _, center_col, _ = st.columns([1, 2.2, 1])
        with center_col:
            ui.render_flashcard(box["front"], box["back"], idx + 1, len(cards))
                    
            c1, c2 = st.columns(2)

            with c1:
                if st.button("⬅️Previous", width="stretch"):
                    st.session_state.card_pos -= 1
                    st.rerun()
            with c2: 
                if st.button("Next➡️",width="stretch"):
                    st.session_state.card_pos += 1
                    st.rerun()

# -------------------------------------------- show_quiz_tab() ----------------------------------------------
def show_quiz_tab(client, count, language):
    if not st.session_state.quiz:
        if st.button("Generate Quiz", width= "stretch", type="primary"):
            with st.spinner("Generating Quiz... please wait before clicking other controls."):
                try:
                    questions = gemini_client.make_quiz(
                        client,
                        st.session_state.notes, 
                        count, 
                        language,
                        st.session_state.log
                    )
                    st.session_state.quiz, st.session_state.quiz_problems = helpers.validate_quiz(questions)
                    st.rerun()
                except Exception as e:
                    st.error(helpers.friendly_error(e))
    else:
        _, center_col, _ = st.columns([1, 2, 1])
        with center_col:
            if st.session_state.quiz_problems:
                st.warning(f"Dropped {len(st.session_state.quiz_problems)} Questions")
                with st.expander("See Details"):
                    for prb in st.session_state.quiz_problems:
                        st.write(f"- {prb}")

            with st.form("Quiz", clear_on_submit=True):
                st.header("Quiz", text_alignment="center")
                for i, q in enumerate(st.session_state.quiz, start=1):
                    st.radio(
                        f"**Q{i}. {q['question']}**",
                        q["options"],
                        index=None,
                        key=f"q_{i}"
                    )
                if st.form_submit_button("Submit", width="stretch"):
                    st.session_state.quiz_submitted = True
                    st.rerun()

        _, center_col, _ = st.columns([1, 4, 1])
        with center_col:
            if st.session_state.quiz_submitted:
                ans = []
                for i in range(1, len(st.session_state.quiz) + 1):
                    ans.append(st.session_state.get(f"q_{i}"))
                score, results = helpers.grade_quiz(st.session_state.quiz, ans)
                no_of_q = len(st.session_state.quiz)
                percent = (score * 100) / no_of_q
                with st.card("Quiz Results", elevated=True):
                    left, right = st.columns(2)
                    left.metric("Percentage",f"{percent:.2f}%")
                    # Printing score 
                    right.metric("Score", f"{score} / {no_of_q}")
                    # Showing explanation
                    for i, result in enumerate(results, start=1):
                        st.divider()
                        if result["is_correct"]:
                            st.markdown(f"Q{i}. :green-badge[CORRECT] - {result["chosen"]}")
                            st.markdown(f"**Explanation**: {st.session_state.quiz[i - 1]["explanation"]}")
                        elif result["chosen"] == None:
                            st.markdown(f"Q{i}. :gray-badge[SKIPPED]")
                            st.markdown(f"**CORRECT ANSWER** - {result["correct"]}")
                            st.markdown(f"**Explanation**: {st.session_state.quiz[i - 1]["explanation"]}")
                        else:
                            st.markdown(f"Q{i}. :red-badge[INCORRECT] - {result["chosen"]}")
                            st.markdown(f"**CORRECT ANSWER** - {result["correct"]}")
                            st.markdown(f"**Explanation**: {st.session_state.quiz[i - 1]["explanation"]}")
                if st.button("Retake Quiz"):
                    st.session_state.quiz_submitted = False
                    for i in range(1, len(st.session_state.quiz) + 1):
                        st.session_state.pop(f"q_{i}", None)
                    st.rerun()

# -------------------------------------------- show_quiz_tab() ----------------------------------------------
def show_usage_tab():
    totals = helpers.summarize_log(st.session_state.log)
    _, col, _ = st.columns([1, 5, 1])
    with col:
        with st.card("Usage", elevated=True):
            left, mid, right = st.columns(3)
            left.metric("API calls", totals[0])
            mid.metric("Total tokens", totals[1])
            right.metric("Total time(s)", totals[2])
            if not len(st.session_state.log):
                st.markdown("NO API calls yet")
                return
            st.dataframe(st.session_state.log)


# ===================================================== Main =================================================
st.set_page_config(
    page_title="LectMint | AI Study Workspace",
    page_icon="assets/logo.png",
    layout="wide",
    initial_sidebar_state="expanded"
) # Setting Page Configuration
ui.load_styles()

init_state()
client = gemini_client.get_client()

with st.sidebar:
    ui.render_sidebar_brand()
    language = st.selectbox("Language",config.LANGUAGES)
    level = st.selectbox("Level",config.LEVELS)
    flashcard_count = st.slider("Flashcards", 5, 20, 10)
    quiz_count = st.slider("Quiz questions", 3, 15, 5)
    st.divider()
    if st.button("New video", width= "stretch"):
        reset_state()

if st.session_state.notes is None: 
    show_input_screen(client, level, language)
else:
    notes = st.session_state.notes
    ui.load_interactions(st.session_state.video_time)

    col1, col2 = st.columns([1.1, 1], gap="large")

    with col1:
        st.video(st.session_state.link, start_time = st.session_state.video_time)

    with col2:
        ui.render_lecture_header(
            notes["title"],
            level,
            language,
            len(notes["chapters"])
        )
        with st.container(border=True):
            st.write(notes["summary"])

    _, col, _ = st.columns([1, 5, 1])
    with col:
        with st.expander("See Chapters and Notes"):
            st.subheader("Chapters", divider="blue")
            _, mid, _ = st.columns([1, 8, 1])
            with mid:
                for i, chapter in enumerate(st.session_state.notes["chapters"]):
                    with st.card(f"{i + 1}. {chapter["heading"]}", elevated=True) as card:
                        if card.header_extras.button(chapter["start"], icon="▶", key=f"jump_{i}"):
                            st.session_state.video_time = helpers.timestamp_to_seconds(chapter["start"])
                            st.rerun()
                        for key_p in chapter["key_points"]:
                            st.markdown(f"- {key_p}")
            st.subheader("Key Terms", divider="violet")
            _, mid, _ = st.columns([1, 8, 1])
            with mid:
                for i, term in enumerate(st.session_state.notes["key_terms"]):
                    with st.card(f"{i + 1}. {term["term"]}", elevated=True):
                        st.markdown(term["definition"])

    tab1, tab2, tab3 = st.tabs(["🃏 Flashcards", "📝 Quiz", "📊 Usage"])
    with tab1:
        show_flashcard_tab(client, flashcard_count, language)
    with tab2:
        show_quiz_tab(client, quiz_count, language)
    with tab3:
        show_usage_tab()