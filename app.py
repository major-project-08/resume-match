from dotenv import load_dotenv
import streamlit as st
import os
from PyPDF2 import PdfReader
import google.generativeai as genai

# Load environment variables
load_dotenv()

# Get API key
api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    st.error(
        "GOOGLE_API_KEY not found. Create a .env file with:\n"
        "GOOGLE_API_KEY=your_api_key_here"
    )
    st.stop()

# Configure Gemini
genai.configure(api_key=api_key)


class ATSAnalyzer:

    @staticmethod
    def extract_text_from_pdf(uploaded_file):
        try:
            pdf_reader = PdfReader(uploaded_file)
            text = ""

            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"

            return text

        except Exception as e:
            st.error(f"Error extracting PDF text: {e}")
            return None

    @staticmethod
    def get_gemini_response(prompt, resume_text, job_description):
        try:
            model = genai.GenerativeModel("gemini-2.5-flash")

            response = model.generate_content(
                f"""
                {prompt}

                JOB DESCRIPTION:
                {job_description}

                RESUME:
                {resume_text}
                """
            )

            return response.text

        except Exception as e:
            st.error(f"Error generating response: {e}")
            return None


def main():

    st.set_page_config(
        page_title="ATS Resume Analyzer",
        page_icon="📄",
        layout="wide"
    )

    st.title("📄 ATS Resume Analyzer")

    st.write(
        "Upload a resume and compare it against a job description using Gemini AI."
    )

    col1, col2 = st.columns(2)

    with col1:
        job_description = st.text_area(
            "Job Description",
            height=250
        )

    with col2:
        uploaded_file = st.file_uploader(
            "Upload Resume (PDF)",
            type=["pdf"]
        )

    analysis_type = st.selectbox(
        "Select Analysis Type",
        [
            "Detailed Resume Review",
            "Questions based on your Role",
            "Match Percentage Analysis"
        ]
    )

    if st.button("Analyze"):

        if not uploaded_file:
            st.warning("Please upload a resume.")
            return

        if not job_description.strip():
            st.warning("Please enter a job description.")
            return

        resume_text = ATSAnalyzer.extract_text_from_pdf(uploaded_file)

        if not resume_text:
            st.error("Could not extract text from the PDF.")
            return

        if analysis_type == "Detailed Resume Review":

            prompt = """
            Act as an experienced Technical HR Manager.

            Analyze:
            1. Resume strengths
            2. Resume weaknesses
            3. Skill gaps
            4. Improvements
            5. Hiring recommendation
            """

        elif analysis_type == "Questions based on your Role":

            prompt = """
            Generate 15 interview questions based on the resume and job description.

            Include:
            - Technical questions
            - Behavioral questions
            - Aptitude/logical questions

            Also provide ideal answers.
            """

        else:

            prompt = """
            Act as an ATS expert.

            Provide:
            1. ATS Match Percentage
            2. Matching keywords
            3. Missing keywords
            4. Skill gaps
            5. Resume improvement suggestions
            6. Five interview questions
            """

        with st.spinner("Analyzing..."):

            result = ATSAnalyzer.get_gemini_response(
                prompt,
                resume_text,
                job_description
            )

            if result:
                st.subheader("Results")
                st.markdown(result)

                st.download_button(
                    "Download Analysis",
                    result,
                    file_name="analysis.txt",
                    mime="text/plain"
                )


if __name__ == "__main__":
    main()