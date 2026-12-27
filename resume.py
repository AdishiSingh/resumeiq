
import os
import sys
import time
from pathlib import Path
from typing import TypedDict

import pymupdf as fitz
from docx import Document
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START, END


# ==========================================
# 1. STATE DEFINITION
# ==========================================

class ResumeState(TypedDict):
    resume_file_path: str
    job_description: str
    resume_text: str
    candidate_profile: str
    job_requirements: str
    match_analysis: str
    skill_gaps: str
    recommendations: str
    final_resume: str
    fact_check_report: str
    corrected_resume: str


# ==========================================
# 2. GROQ LLM CONFIGURATION
# ==========================================

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found. Check your .env file.")

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.2,
    max_tokens=1200,
    # gpt-oss reasoning tokens share the max_tokens budget with the answer
    reasoning_effort="low",
    api_key=api_key
)


# ==========================================
# 3. COMMON LLM INVOCATION FUNCTION
# ==========================================


def invoke_llm(prompt, max_tokens=500, max_retries=4):

    for attempt in range(max_retries):

        try:
            response = llm.bind(
                max_tokens=max_tokens
            ).invoke(prompt)

            # Debug information
            print("\n--- LLM RESPONSE DEBUG ---")
            print("Finish reason:", response.response_metadata.get("finish_reason"))
            print("Usage:", response.response_metadata.get("token_usage"))
            print("Output characters:", len(response.content))
            print("--------------------------")

            return response

        except Exception as e:

            error_message = str(e).lower()

            if "429" in error_message or "rate_limit" in error_message:

                wait_time = 20 * (attempt + 1)

                print(f"Rate limit reached. Retrying in {wait_time}s...")
                time.sleep(wait_time)

            else:
                raise

    raise Exception("Groq rate limit persists.")

# ==========================================
# 4. RESUME TEXT EXTRACTION
# ==========================================

def extract_resume_text(file_path: str) -> str:

    file_extension = Path(file_path).suffix.lower()

    if file_extension == ".pdf":

        with fitz.open(file_path) as pdf:

            resume_text = ""

            for page in pdf:
                resume_text += page.get_text() + "\n"

    elif file_extension == ".docx":

        doc = Document(file_path)

        resume_text = "\n".join(
            paragraph.text for paragraph in doc.paragraphs
        )

    else:
        raise ValueError(
            "Unsupported file format. Please upload PDF or DOCX."
        )

    if not resume_text.strip():
        raise ValueError("No readable text found in the resume.")

    return resume_text


# ==========================================
# NODE 1: RESUME EXTRACTION
# ==========================================

def resume_extraction_node(state: ResumeState):

    file_path = state["resume_file_path"]

    resume_text = extract_resume_text(file_path)

    print("\nResume extraction completed!")
    print("Resume characters:", len(resume_text))
    print("Resume words:", len(resume_text.split()))

    return {
        "resume_text": resume_text
    }


# ==========================================
# NODE 2: JOB DESCRIPTION INPUT
# ==========================================

def job_description_node(state: ResumeState):

    job_description = state["job_description"]

    if not job_description.strip():
        raise ValueError("Job description cannot be empty.")

    return {
        "job_description": job_description
    }


# ==========================================
# NODE 3: CANDIDATE PROFILE ANALYZER
# ==========================================

def candidate_profile_node(state: ResumeState):

    resume_text = state["resume_text"]

    prompt = f"""
    Analyze the resume and create a concise candidate profile.

    Include:
    1. Name and contact details
    2. Education
    3. Technical skills and programming languages
    4. Projects
    5. Internships and experience
    6. Certifications and achievements

    Rules:
    - Use only facts from the resume.
    - Do not invent skills or experience.
    - Write Not Mentioned if information is unavailable.
    - Use short bullet points.
    - Do not repeat information unnecessarily.

    RESUME:
    {resume_text}

    Return only the structured candidate profile.
    """

    print("\nRunning Candidate Profile Analyzer...")

    response = invoke_llm(prompt, max_tokens=450)

    return {
        "candidate_profile": response.content
    }


# ==========================================
# NODE 4: JOB REQUIREMENTS EXTRACTOR
# ==========================================

def job_requirements_node(state: ResumeState):

    job_description = state["job_description"]

    prompt = f"""
    Extract the important requirements from this job description.

    Organize them into:

    1. Required technical skills
    2. Programming languages
    3. Frameworks and libraries
    4. Education and qualifications
    5. Work experience
    6. Key responsibilities
    7. Preferred skills
    8. Soft skills

    Rules:
    - Extract only requirements mentioned in the JD.
    - Separate mandatory and preferred skills.
    - Do not invent requirements.
    - Keep the output concise.

    JOB DESCRIPTION:
    {job_description}

    Return only the structured requirements.
    """

    print("\nRunning Job Requirements Extractor...")

    response = invoke_llm(prompt, max_tokens=400)

    return {
        "job_requirements": response.content
    }


# ==========================================
# NODE 5: RESUME AND JOB MATCH ANALYZER
# ==========================================

def resume_matcher_node(state: ResumeState):

    candidate_profile = state["candidate_profile"]
    job_requirements = state["job_requirements"]

    prompt = f"""
    Compare the candidate profile with the job requirements.

    CANDIDATE PROFILE:
    {candidate_profile}

    JOB REQUIREMENTS:
    {job_requirements}

    Analyze:

    1. Matching Skills:
       Skills explicitly present in both.

    2. Missing Skills:
       Required skills not mentioned in the resume.

    3. Relevant Experience:
       Relevant projects and internships.

    4. Education Match:
       Whether the candidate meets the education requirements.

    5. Overall Match:
       Give an approximate match percentage with a brief explanation.

    Rules:
    - Do not assume the candidate knows an unmentioned skill.
    - Distinguish direct matches from related skills.
    - Missing information does not prove lack of ability.
    - Do not guarantee job selection.
    - Keep the analysis concise.

    Return a structured match analysis.
    """

    print("\nRunning Resume and Job Match Analyzer...")

    response = invoke_llm(prompt, max_tokens=450)

    return {
        "match_analysis": response.content
    }


# ==========================================
# NODE 6: SKILL GAP ANALYZER
# ==========================================

def skill_gap_analyzer_node(state: ResumeState):

    candidate_profile = state["candidate_profile"]
    job_requirements = state["job_requirements"]
    match_analysis = state["match_analysis"]

    prompt = f"""
    Perform a skill gap analysis for this candidate.

    CANDIDATE PROFILE:
    {candidate_profile}

    JOB REQUIREMENTS:
    {job_requirements}

    MATCH ANALYSIS:
    {match_analysis}

    Identify:

    1. Missing Skills:
       Important required skills not mentioned in the resume.

    2. Weakly Demonstrated Skills:
       Skills mentioned but not sufficiently supported by
       projects or practical experience.

    3. Why They Matter:
       Briefly explain their relevance to the job.

    4. Improvement Suggestions:
       Suggest practical ways to learn or demonstrate them.

    Rules:
    - Separate missing and weakly demonstrated skills.
    - Do not assume the candidate lacks an unmentioned skill.
    - Prioritize the most important gaps.
    - Keep suggestions practical and concise.

    Return only the skill gap analysis.
    """

    print("\nRunning Skill Gap Analyzer...")

    response = invoke_llm(prompt, max_tokens=500)

    return {
        "skill_gaps": response.content
    }


# ==========================================
# NODE 7: RECOMMENDATIONS GENERATOR
# ==========================================

def recommendation_generator_node(state: ResumeState):

    candidate_profile = state["candidate_profile"]
    job_requirements = state["job_requirements"]
    match_analysis = state["match_analysis"]
    skill_gaps = state["skill_gaps"]

    prompt = f"""
    Generate personalized resume and career recommendations.

    CANDIDATE PROFILE:
    {candidate_profile}

    JOB REQUIREMENTS:
    {job_requirements}

    MATCH ANALYSIS:
    {match_analysis}

    SKILL GAP ANALYSIS:
    {skill_gaps}

    Provide recommendations under these headings:

    1. Resume Improvements:
       Changes to improve relevance to the job.

    2. Skills to Highlight:
       Existing skills that deserve more visibility.

    3. Project Improvements:
       Ways to describe existing projects more effectively.

    4. Missing Information:
       Information the candidate could add only if genuinely true.

    5. Skills to Learn:
       Important new skills to prioritize.

    6. Action Plan:
       Three to five practical next steps.

    Rules:
    - Never invent candidate experience or achievements.
    - Clearly distinguish existing skills from skills to learn.
    - Keep recommendations specific and concise.

    Return only the recommendation report.
    """

    print("\nRunning Recommendations Generator...")

    response = invoke_llm(prompt, max_tokens=450)

    return {
        "recommendations": response.content
    }


# ==========================================
# NODE 8: FINAL RESUME GENERATOR
# ==========================================

def final_resume_generator_node(state: ResumeState):

    resume_text = state["resume_text"]
    recommendations = state["recommendations"]

    prompt = f"""
    You are a professional resume writer.

    Improve the candidate's original resume for the target job.

    ORIGINAL RESUME (ONLY SOURCE OF FACTS):
    {resume_text}

    IMPROVEMENT RECOMMENDATIONS:
    {recommendations}

    STRICT RULES:

    1. The original resume is the only source of candidate facts.
    2. Do not invent skills, projects, experience or certifications.
    3. Never invent metrics, dates, scores or achievements.
    4. Do not add skills just because they appear in recommendations.
    5. Improve wording without changing factual meaning.
    6. Highlight relevant existing skills and projects.
    7. Omit information that is not available.
    8. Do not add a skill unless the original resume supports it.

    Use these sections where applicable:

    - Contact Information
    - Professional Summary
    - Technical Skills
    - Education
    - Projects
    - Experience / Internships
    - Certifications
    - Achievements

    Formatting:
    - Use clean, professional resume formatting.
    - Use concise bullet points.
    - Avoid unnecessary descriptions.
    - Aim for a maximum of two pages.
    - Return the complete resume, not an explanation.

    Return only the improved resume.
    """

    print("\nRunning Final Resume Generator...")

    response = invoke_llm(prompt, max_tokens=1200)

    return {
        "final_resume": response.content
    }


# ==========================================
# NODE 9: RESUME FACT CHECKER
# ==========================================

def resume_fact_checker_node(state: ResumeState):

    original_resume = state["resume_text"]
    final_resume = state["final_resume"]

    prompt = f"""
    You are a strict resume fact-checking expert.

    Verify the generated resume against the original resume.

    ORIGINAL RESUME (SOURCE OF TRUTH):
    {original_resume}

    GENERATED RESUME:
    {final_resume}

    Check:
    - Personal details
    - Education and academic scores
    - Technical skills
    - Projects and project features
    - Internships and experience
    - Certifications and achievements
    - Dates, numbers and performance metrics

    Identify:
    1. Unsupported claims: Not found in the original resume.
    2. Incorrect claims: Contradict the original resume.
    3. Exaggerated claims: Overstate the original information.

    Rules:
    - Do not assume a claim is true because it sounds reasonable.
    - The original resume is the only source of truth.
    - Do not invent replacement facts.
    - Do not list every verified sentence.
    - Focus on claims that need attention.

    OUTPUT FORMAT:

    RESUME FACT-CHECK REPORT

    Overall Status: PASS or NEEDS REVISION

    Unsupported Claims:
    - List each unsupported claim, or write None.

    Incorrect Claims:
    - List each incorrect claim, or write None.

    Exaggerated Claims:
    - List each exaggerated claim, or write None.

    Recommended Corrections:
    - Suggest how each issue should be corrected.

    Final Verdict:
    Briefly explain whether the resume is factually safe to use.

    IMPORTANT:
    If any important claim is unsupported, incorrect or exaggerated,
    the overall status must be NEEDS REVISION.

    Return only the report.
    """

    print("\nRunning Resume Fact Checker...")

    response = invoke_llm(prompt, max_tokens=500)

    return {
        "fact_check_report": response.content
    }


# ==========================================
# NODE 10: RESUME CORRECTION
# ==========================================

def resume_correction_node(state: ResumeState):

    original_resume = state["resume_text"]
    final_resume = state["final_resume"]
    fact_check_report = state["fact_check_report"]

    prompt = f"""
    You are a professional resume editor.

    Correct the generated resume using the fact-check report.

    ORIGINAL RESUME (ONLY SOURCE OF FACTS):
    {original_resume}

    GENERATED RESUME:
    {final_resume}

    FACT-CHECK REPORT:
    {fact_check_report}

    STRICT RULES:

    1. The original resume is the only source of candidate facts.
    2. Remove unsupported claims.
    3. Correct claims that contradict the original resume.
    4. Rewrite exaggerated claims without changing their meaning.
    5. Never invent skills, projects, experience or certifications.
    6. Never invent metrics, dates, scores or achievements.
    7. Preserve relevant verified information.
    8. Improve grammar, formatting and clarity.
    9. Do not add skills simply because they appear in the JD.
    10. Omit claims that cannot be verified.

    Formatting:
    - Use professional resume formatting.
    - Use concise bullet points.
    - Aim for a maximum of two pages.
    - Return the complete corrected resume.
    - Do not include explanations or the fact-check report.

    Return only the corrected resume.
    """

    print("\nRunning Resume Correction Node...")

    response = invoke_llm(prompt, max_tokens=1200)

    return {
        "corrected_resume": response.content
    }


# ==========================================
# 5. LANGGRAPH WORKFLOW
# ==========================================

graph = StateGraph(ResumeState)

# Register all 10 nodes

graph.add_node("Resume Extraction Node", resume_extraction_node)
graph.add_node("Job Description Input Node", job_description_node)
graph.add_node("Candidate Profile Analyzer", candidate_profile_node)
graph.add_node("Job Requirements Extractor", job_requirements_node)
graph.add_node("Resume and Job Match Analyzer", resume_matcher_node)
graph.add_node("Skill Gap Analyzer", skill_gap_analyzer_node)
graph.add_node("Recommendations Node", recommendation_generator_node)
graph.add_node("Final Resume Generator Node", final_resume_generator_node)
graph.add_node("Resume Fact Checker", resume_fact_checker_node)
graph.add_node("Resume Correction Node", resume_correction_node)


# Define sequential edges

graph.add_edge(START, "Resume Extraction Node")
graph.add_edge("Resume Extraction Node", "Job Description Input Node")
graph.add_edge("Job Description Input Node", "Candidate Profile Analyzer")
graph.add_edge("Candidate Profile Analyzer", "Job Requirements Extractor")
graph.add_edge("Job Requirements Extractor", "Resume and Job Match Analyzer")
graph.add_edge("Resume and Job Match Analyzer", "Skill Gap Analyzer")
graph.add_edge("Skill Gap Analyzer", "Recommendations Node")
graph.add_edge("Recommendations Node", "Final Resume Generator Node")
graph.add_edge("Final Resume Generator Node", "Resume Fact Checker")
graph.add_edge("Resume Fact Checker", "Resume Correction Node")
graph.add_edge("Resume Correction Node", END)


# Compile the graph

app = graph.compile()


# Runs only via: python resume.py path/to/resume.pdf (not on import)
if __name__ == "__main__":

    if len(sys.argv) != 2:
        sys.exit("Usage: python resume.py path/to/resume.pdf")

    # ==========================================
    # 6. TEST THE COMPLETE WORKFLOW
    # ==========================================

    initial_state = {
        "resume_file_path": sys.argv[1],

        "job_description": """
        Job Role: AI/ML Engineer

        Required Skills:
        - Python
        - Machine Learning
        - Deep Learning
        - Natural Language Processing (NLP)
        - LangChain
        - Retrieval Augmented Generation (RAG)
        - Generative AI

        Responsibilities:
        - Develop and implement machine learning models.
        - Build AI-powered applications.
        - Work with large datasets.
        - Develop and integrate LLM-based applications.
        - Collaborate with engineering teams.
        """
    }


    # ==========================================
    # 7. EXECUTE WORKFLOW
    # ==========================================

    print("\nStarting AI Resume Analyzer Workflow...\n")

    try:

        result = app.invoke(initial_state)

        print("\nWorkflow executed successfully!")

        outputs = [
            ("CANDIDATE PROFILE", "candidate_profile"),
            ("JOB REQUIREMENTS", "job_requirements"),
            ("RESUME MATCH ANALYSIS", "match_analysis"),
            ("SKILL GAP ANALYSIS", "skill_gaps"),
            ("RESUME IMPROVEMENT RECOMMENDATIONS", "recommendations"),
            ("FINAL IMPROVED RESUME", "final_resume"),
            ("RESUME FACT-CHECK REPORT", "fact_check_report"),
            ("CORRECTED FINAL RESUME", "corrected_resume")
        ]

        for heading, key in outputs:

            print("\n" + "=" * 65)
            print(heading)
            print("=" * 65)

            print(result.get(key, "No output generated."))


    except Exception as e:

        print("\nAn error occurred while executing the workflow:")
        print(e)
