import streamlit as st
import os
from dotenv import load_dotenv
from transcript import get_transcript
from article_generator import generate_article
from pdf_generator import generate_pdf

load_dotenv()

st.set_page_config(
    page_title="YouTube → Article Generator",
    page_icon="🎬",
    layout="centered"
)

st.markdown("""
<style>

/* MAIN BACKGROUND FIX */
.stApp {
    background: linear-gradient(135deg, #dff5e1, #c8f2d3) !important;
}

/* REMOVE WHITE CONTAINERS */
.block-container {
    background: transparent !important;
}

/* CARD STYLE */
.card {
    background: rgba(255, 255, 255, 0.75);
    backdrop-filter: blur(12px);
    padding: 1.5rem;
    border-radius: 16px;
    box-shadow: 0 10px 30px rgba(0,0,0,0.1);
    margin-bottom: 1.5rem;
}

/* BUTTON */
.stButton > button {
    background: linear-gradient(135deg, #43a047, #1b5e20);
    color: white;
    border-radius: 12px;
    font-weight: 600;
    padding: 0.6rem 1.5rem;
    border: none;
    transition: 0.3s;
}

.stButton > button:hover {
    transform: scale(1.03);
    opacity: 0.9;
}

/* TITLE COLOR */
h1 {
    color: #1b5e20;
}

/* INPUT BOX */
input {
    border-radius: 10px !important;
}

</style>
""", unsafe_allow_html=True)

st.markdown("<div class='card'>", unsafe_allow_html=True)
st.title("🎬 YouTube Video → Article Generator")
st.caption("Convert any YouTube video into a clean, readable article + PDF 🌿")
st.markdown("</div>", unsafe_allow_html=True)

@st.cache_data(show_spinner=False)
def cached_transcript(url):
    return get_transcript(url)


st.markdown("<div class='card'>", unsafe_allow_html=True)

youtube_url = st.text_input("🔗 Enter YouTube URL")

generate_btn = st.button("🚀 Generate Article")

st.markdown("</div>", unsafe_allow_html=True)


if generate_btn:
    if not youtube_url.strip():
        st.error("⚠️ Please enter a YouTube URL")
    elif not os.getenv("GROQ_API_KEY"):
        st.error("⚠️ GROQ_API_KEY not found in .env file")
    else:
        # Step 1 — Transcript
        with st.spinner("📥 Fetching transcript..."):
            transcript, title, error = cached_transcript(youtube_url)

        if error:
            st.error(f"❌ {error}")
        else:
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            st.success(f"✅ Transcript fetched ({len(transcript.split())} words)")
            st.caption(f"🎥 {title}")

            with st.expander("📄 View Transcript"):
                st.text_area(
                    "Transcript",
                    transcript,
                    height=400
                )
            st.markdown("</div>", unsafe_allow_html=True)

            # Step 2 — Article
            with st.spinner("✍️ Generating article..."):
                article, err = generate_article(
                    transcript,
                    title,
                    "Informative Blog",
                    "Medium (~600 words)"   # ✅ fixed length
                )

            if err:
                st.error(f"❌ {err}")
            else:
                st.markdown("<div class='card'>", unsafe_allow_html=True)

                st.success("✅ Article generated")
                st.subheader("📝 Generated Article")

                st.write(article)
                st.info(f"📊 Word count: {len(article.split())}")

                st.code(article, language="markdown")

                st.markdown("</div>", unsafe_allow_html=True)

                # Step 3 — PDF
                with st.spinner("📄 Creating PDF..."):
                    pdf, pdf_err = generate_pdf(article, title)

                if pdf_err:
                    st.error(f"❌ {pdf_err}")
                else:
                    st.markdown("<div class='card'>", unsafe_allow_html=True)

                    st.success("✅ PDF ready")

                    safe_title = "".join(c for c in title if c.isalnum() or c in " _-")[:40]

                    st.download_button(
                        "⬇️ Download PDF",
                        data=pdf,
                        file_name=f"{safe_title}.pdf",
                        mime="application/pdf"
                    )

                    st.markdown("</div>", unsafe_allow_html=True)