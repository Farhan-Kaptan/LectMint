import html
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components
import base64

ASSETS_DIR = Path(__file__).parent / "assets"

def _logo_uri() -> str:
    b64 = base64.b64encode((ASSETS_DIR / "logo.png").read_bytes()).decode("ascii")
    return f"data:image/png;base64,{b64}"

def _read_asset(filename: str) -> str:
    return (ASSETS_DIR / filename).read_text(encoding="utf-8")


def load_styles() -> None:
    css = _read_asset("styles.css")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def load_interactions(video_time: int = 0) -> None:
    js = _read_asset("interactions.js").replace("{{VIDEO_TIME}}", str(int(video_time)))
    components.html(f"<script>{js}</script>", height=0, width=0)


def render_sidebar_brand() -> None:
    markup = _read_asset("sidebar_brand.html").replace("{{LOGO}}", _logo_uri())
    st.sidebar.markdown(markup, unsafe_allow_html=True)

def render_landing_hero(level: str, language: str) -> None:
    markup = (
        _read_asset("landing_hero.html")
        .replace("{{LOGO}}", _logo_uri())
        .replace("{{LEVEL}}", html.escape(level))
        .replace("{{LANG}}", html.escape(language))
    )
    st.markdown(markup, unsafe_allow_html=True)


def render_landing_features() -> None:
    st.markdown(_read_asset("landing_features.html"), unsafe_allow_html=True)


def render_lecture_header(title: str, level: str, language: str, chapter_count: int) -> None:
    markup = (
        _read_asset("lecture_header.html")
        .replace("{{TITLE}}", html.escape(str(title)))
        .replace("{{LEVEL}}", html.escape(str(level)))
        .replace("{{LANGUAGE}}", html.escape(str(language)))
        .replace("{{CHAPTERS}}", str(chapter_count))
    )
    st.markdown(markup, unsafe_allow_html=True)

def render_flashcard(front: str, back: str, current: int, total: int) -> None:
    front_html = html.escape(str(front)).replace("\n", "<br>")
    back_html = html.escape(str(back)).replace("\n", "<br>")
    markup = (
        _read_asset("flashcard.html")
        .replace("{{FRONT}}", front_html)
        .replace("{{BACK}}", back_html)
        .replace("{{CURRENT}}", str(current))
        .replace("{{TOTAL}}", str(total))
    )
    components.html(markup, height=345, scrolling=False)