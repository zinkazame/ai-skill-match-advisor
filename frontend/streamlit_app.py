"""Streamlit frontend for AI Career Advisor"""

import streamlit as st
import requests
import uuid

API_URL = "http://localhost:8000"

if "user_id" not in st.session_state:
    st.session_state.user_id = str(uuid.uuid4())
if "messages" not in st.session_state:
    st.session_state.messages = []
if "skills" not in st.session_state:
    st.session_state.skills = []
if "resume_analysis" not in st.session_state:
    st.session_state.resume_analysis = ""
if "target_job" not in st.session_state:
    st.session_state.target_job = ""


def main():
    st.set_page_config(
        page_title="AI Career Advisor",
        page_icon="🎯",
        layout="wide"
    )

    st.title("🎯 AI Career Advisor")
    st.markdown("*Your intelligent companion for solving skill-job mismatch*")

    with st.sidebar:
        st.header("📋 Your Profile")

        st.subheader("Upload Resume")
        uploaded_file = st.file_uploader(
            "Upload your resume (PDF or DOCX)",
            type=["pdf", "docx"]
        )

        if uploaded_file:
            if st.button("Analyze Resume"):
                with st.spinner("Analyzing your resume..."):
                    files = {"file": uploaded_file}
                    response = requests.post(
                        f"{API_URL}/analyze-resume",
                        files=files,
                        params={"user_id": st.session_state.user_id}
                    )
                    if response.status_code == 200:
                        st.success("Resume analyzed!")
                        st.session_state.resume_analysis = response.json().get("analysis", "")
                        st.json(response.json())

        st.subheader("Your Skills")
        skills_input = st.text_area(
            "Enter your skills (comma-separated)",
            value=", ".join(st.session_state.skills)
        )
        if st.button("Update Skills"):
            st.session_state.skills = [
                s.strip() for s in skills_input.split(",") if s.strip()
            ]
            st.success(f"Updated {len(st.session_state.skills)} skills")

        st.subheader("Target Job")
        st.session_state.target_job = st.text_input(
            "What job are you targeting?", value=st.session_state.target_job
        )

        st.subheader("Quick Actions")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔍 Find Jobs"):
                if st.session_state.skills:
                    response = requests.post(
                        f"{API_URL}/find-jobs",
                        json={
                            "user_id": st.session_state.user_id,
                            "skills": st.session_state.skills
                        }
                    )
                    if response.status_code == 200:
                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": response.json()["matches"]
                        })
        with col2:
            if st.button("📚 Learning Path"):
                if st.session_state.skills:
                    response = requests.post(
                        f"{API_URL}/learning-path",
                        params={
                            "user_id": st.session_state.user_id,
                            "skills": st.session_state.skills[:5]
                        }
                    )
                    if response.status_code == 200:
                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": response.json()["learning_path"]
                        })

    st.header("💬 Chat with Your AI Career Advisor")

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    if prompt := st.chat_input("Ask me anything about your career..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    context_lines = []
                    if st.session_state.skills:
                        context_lines.append(f"My current skills: {', '.join(st.session_state.skills)}")
                    if st.session_state.target_job:
                        context_lines.append(f"My target job: {st.session_state.target_job}")
                    if st.session_state.resume_analysis:
                        context_lines.append(f"My resume analysis: {st.session_state.resume_analysis}")

                    full_message = prompt
                    if context_lines:
                        full_message = "\n".join(context_lines) + f"\n\nQuestion: {prompt}"

                    response = requests.post(
                        f"{API_URL}/chat",
                        json={
                            "user_id": st.session_state.user_id,
                            "message": full_message
                        }
                    )
                    if response.status_code == 200:
                        ai_response = response.json()["response"]
                        st.markdown(ai_response)
                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": ai_response
                        })
                    else:
                        st.error("Failed to get response")
                except Exception as e:
                    st.error(f"Error: {str(e)}")

    if not st.session_state.messages:
        st.markdown("---")
        st.header("🚀 Features")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.markdown("""
            ### 📊 Skill Analysis
            Upload your resume and get AI-powered skill extraction and assessment.
            """)

        with col2:
            st.markdown("""
            ### 🎯 Job Matching
            Find jobs that best match your skills and preferences.
            """)

        with col3:
            st.markdown("""
            ### 📈 Gap Analysis
            Identify skill gaps between you and your target roles.
            """)

        with col4:
            st.markdown("""
            ### 📚 Learning Paths
            Get personalized learning recommendations to close skill gaps.
            """)


if __name__ == "__main__":
    main()