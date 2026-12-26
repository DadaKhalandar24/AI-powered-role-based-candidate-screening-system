import sys
import os
import json
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.config import settings
from services.rag_service import rag_service
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from services.question_validation import validate_question_response

class InterviewService:
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        if not self.api_key:
            print("WARNING: GEMINI_API_KEY not set. LLM features will fail.")
            # Initialize with a dummy key to prevent immediate crashing on startup
            self.llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash-lite", google_api_key="dummy_key", max_retries=3, temperature=0.8)
        else:
            self.llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash-lite", google_api_key=self.api_key, max_retries=3, temperature=0.8)

    def extract_skills(self, resume_text: str) -> str:
        """Extracts skills and domain exposure from resume."""
        prompt = ChatPromptTemplate.from_template(
            "Analyze the following resume and extract the key technical skills, "
            "technologies, and domain exposure. Return a concise comma-separated list.\n\n"
            "Resume:\n{resume_text}"
        )
        chain = prompt | self.llm
        try:
            response = chain.invoke({"resume_text": resume_text[:10000]}) # Limit length
            return response.content.strip()
        except Exception as e:
            print(f"Error extracting skills via LLM: {e}")
            # Fallback keyword extraction
            keywords = ["Python", "FastAPI", "Machine Learning", "PyTorch", "TensorFlow", "React", "SQL", "Docker", "AWS", "Data Science", "REST API", "Git", "NLP", "RAG"]
            found = [k for k in keywords if k.lower() in resume_text.lower()]
            return ", ".join(found) if found else "General Software Engineering, Python, AI/ML"

    def construct_context_query(self, role: str, resume_skills: str, previous_qa: list) -> tuple[str, str]:
        """
        Context Construction step: Uses the LLM to analyze candidate skills, target role,
        and prior Q&A history to identify the next un-evaluated topic & RAG query.
        """
        asked_history = "\n".join([f"- Topic: {qa.get('topic', 'N/A')} | Question: {qa['question']}" for qa in previous_qa]) if previous_qa else "None yet"

        context_prompt = ChatPromptTemplate.from_template(
            "You are an expert technical interviewer planning an interview for a {role} position.\n\n"
            "The candidate has the following skills and experience:\n{resume_skills}\n\n"
            "Topics and questions already covered in this interview:\n{asked_history}\n\n"
            "Your task:\n"
            "1. Identify the NEXT distinct technical topic or domain to evaluate for this {role} role, "
            "considering the candidate's background. Choose a topic that has NOT been covered above.\n"
            "2. Generate a specific, targeted search query to retrieve technical reference material "
            "or textbook concepts about that topic.\n\n"
            "Respond in EXACTLY this format (two lines only):\n"
            "TOPIC: <the chosen topic>\n"
            "QUERY: <the search query>"
        )

        # Role-specific topic fallback pools to guarantee variety
        ROLE_TOPICS = {
            "AI/ML Engineer": [
                "Neural Network Architecture & Backpropagation",
                "Model Optimization & Quantization",
                "Retrieval-Augmented Generation (RAG) & Vector Stores",
                "PyTorch / TensorFlow Deep Learning Pipelines",
                "LLM Fine-Tuning & Evaluation Metrics"
            ],
            "Backend Engineer": [
                "Microservices vs Monolithic Architecture",
                "Database Indexing & Query Optimization",
                "Caching Strategies & Redis Integration",
                "RESTful & gRPC API Design",
                "Asynchronous Processing & Message Queues"
            ],
            "Data Scientist": [
                "Exploratory Data Analysis & Feature Selection",
                "Missing Data Imputation & Variance Preservation",
                "Supervised Learning & Model Evaluation Metrics",
                "A/B Testing & Hypothesis Testing",
                "Overfitting Prevention & Regularization Techniques"
            ],
            "Full Stack Developer": [
                "Virtual DOM & React Reconciliation",
                "Global State Management & Performance",
                "RESTful API Integration & Error Handling",
                "Database Schema Design & ORM Mapping",
                "Client-Side Caching & Security Best Practices"
            ]
        }

        fallback_pool = ROLE_TOPICS.get(role, ROLE_TOPICS["AI/ML Engineer"])
        fallback_idx = len(previous_qa) % len(fallback_pool)
        fallback_topic = fallback_pool[fallback_idx]

        try:
            response = (context_prompt | self.llm).invoke({
                "role": role,
                "resume_skills": resume_skills,
                "asked_history": asked_history,
            })
            lines = response.content.strip().split("\n")
            topic = ""
            query = ""
            for line in lines:
                if line.upper().startswith("TOPIC:"):
                    topic = line.split(":", 1)[1].strip()
                elif line.upper().startswith("QUERY:"):
                    query = line.split(":", 1)[1].strip()

            if not query:
                query = response.content.strip()
            if not topic:
                topic = fallback_topic

            print(f"[Context Construction] Role: {role} | Topic: {topic} | Query: {query}")
            return topic, query

        except Exception as e:
            print(f"Error in context construction: {e}")
            fallback_query = f"{role} reference concepts: {fallback_topic}"
            return fallback_topic, fallback_query

    def generate_question(self, role: str, resume_skills: str, previous_qa: list) -> tuple[str, str, str, str]:
        """Generates the next interview question using RAG with dynamic difficulty adaptation."""

        # Calculate dynamic difficulty based on average previous score
        if not previous_qa:
            difficulty = "Medium"
        else:
            scores = [qa.get("score") for qa in previous_qa if qa.get("score") is not None]
            if scores:
                avg_score = sum(scores) / len(scores)
                if avg_score >= 8.0:
                    difficulty = "Hard"
                elif avg_score <= 5.0:
                    difficulty = "Easy"
                else:
                    difficulty = "Medium"
            else:
                difficulty = "Medium"

        # List of previously asked questions to avoid duplication
        asked_questions = [qa["question"].strip().lower() for qa in previous_qa if qa.get("question")]

        # --- Step 1: Context Construction ---
        topic, rag_query = self.construct_context_query(role, resume_skills, previous_qa)

        # --- Step 2: Knowledge Retrieval (RAG) ---
        context = rag_service.retrieve_context(rag_query, role=role)

        if not context.strip():
            context = "No specific textbook context found. Rely on general knowledge."

        # --- Step 3: Question Generation ---
        question_prompt = ChatPromptTemplate.from_template(
            "You are an expert interviewer evaluating a candidate for a {role} position.\n\n"
            "Candidate background skills: {resume_skills}\n"
            "Interview history so far:\n{history}\n\n"
            "Target Evaluation Topic: **{topic}**\n"
            "Target Difficulty Level: **{difficulty}**\n\n"
            "Grounded Technical Reference Material:\n"
            "---\n{context}\n---\n\n"
            "Generate ONE clear, challenging interview question that:\n"
            "- Directly evaluates the topic **{topic}** at **{difficulty}** level\n"
            "- Tests practical engineering reasoning or conceptual depth\n"
            "- Is relevant to the candidate's background and {role} role\n"
            "- Is grounded in the reference material above\n"
            "- Is COMPLETELY DIFFERENT from all questions asked so far\n\n"
            "DO NOT rephrase or repeat any of these previous questions:\n"
            "{asked_questions}\n\n"
            "Return ONLY valid JSON with a top-level questions array containing exactly one object.\n"
            "The object must contain question, category, and difficulty string fields.\n"
            "Set category to the target topic and difficulty to the lowercase form of the target difficulty.\n"
            "Do not include Markdown fences or any text outside the JSON object."
        )

        history_str = "\n".join([f"Q ({qa.get('topic', 'General')}): {qa['question']}\nA: {qa['answer']}" for qa in previous_qa]) if previous_qa else "None"
        asked_questions_str = "\n".join([f"- {qa['question']}" for qa in previous_qa]) if previous_qa else "None"

        try:
            question_response = (question_prompt | self.llm).invoke({
                "role": role,
                "resume_skills": resume_skills,
                "history": history_str,
                "topic": topic,
                "difficulty": difficulty,
                "asked_questions": asked_questions_str,
                "context": context
            })
            parsed_response = json.loads(question_response.content.strip())
            validated_response = validate_question_response(parsed_response)
            question = validated_response.questions[0].question

            # Safeguard: If LLM generated a question already in history, reject and fallback
            if question.strip().lower() in asked_questions:
                raise ValueError("LLM generated duplicate question.")

        except Exception as e:
            print(f"Fallback question generator activated ({e})")
            q_idx = len(previous_qa) % 5

            fallback_templates = [
                f"How would you apply {topic} principles when architecting a production system for a {role}?",
                f"In the context of {topic}, what primary trade-offs do you balance between performance, complexity, and maintainability?",
                f"Could you walk through a real-world scenario where you used {topic} to solve a critical engineering issue?",
                f"What key failure modes or edge cases arise when working with {topic}, and how do you prevent them?",
                f"How do you measure and optimize performance when building solutions involving {topic}?"
            ]

            question = fallback_templates[q_idx]
            if question.strip().lower() in asked_questions:
                question = f"For question {len(previous_qa) + 1}: How do you approach {topic} implementation in your daily engineering work?"

        return question, context, topic, difficulty

    def evaluate_answer(self, question: str, answer: str, context: str) -> dict:
        """Evaluates the candidate's answer."""
        parser = JsonOutputParser()
        
        eval_prompt = ChatPromptTemplate.from_template(
            "Evaluate the candidate's answer to the interview question.\n\n"
            "Question: {question}\n"
            "Candidate Answer: {answer}\n\n"
            "Reference Context (Truth): {context}\n\n"
            "Provide a brief evaluation (feedback) and a score from 1 to 10.\n"
            "{format_instructions}"
        )
        
        chain = eval_prompt | self.llm | parser
        
        try:
            result = chain.invoke({
                "question": question,
                "answer": answer,
                "context": context,
                "format_instructions": parser.get_format_instructions()
            })
            return result
        except Exception as e:
            print(f"Error evaluating answer via LLM: {e}")
            # Heuristic feedback fallback
            ans_len = len(answer.strip())
            score = min(9, max(4, ans_len // 15 + 4))
            feedback = "Good response demonstrating your understanding." if score >= 7 else "Acceptable response. Try providing more depth or specific examples."
            return {"feedback": feedback, "score": score}
            
    def generate_summary(self, role: str, qa_history: list) -> str:
        """Generates a final summary of the interview."""
        summary_prompt = ChatPromptTemplate.from_template(
            "You are an AI hiring manager. Summarize the following interview for a {role} role.\n"
            "History:\n{history}\n\n"
            "Provide a comprehensive summary covering the candidate's strengths, weaknesses, and a final recommendation."
        )
        history_str = "\n".join([f"Q: {qa.question}\nA: {qa.answer}\nScore: {qa.score}/10\nEvaluation: {qa.evaluation}" for qa in qa_history])
        
        try:
            response = (summary_prompt | self.llm).invoke({
                "role": role,
                "history": history_str
            })
            return response.content
        except Exception as e:
            print(f"Error generating summary via LLM: {e}")
            total_questions = len(qa_history)
            if total_questions == 0:
                return f"Interview completed for {role} role."
            avg_score = sum([q.score or 5 for q in qa_history]) / total_questions
            recommendation = "Strong Recommend" if avg_score >= 7.5 else "Recommend" if avg_score >= 5.0 else "Needs Review"
            return (
                f"Candidate completed {total_questions} questions for the {role} position with an average score of {avg_score:.1f}/10.\n\n"
                f"Final Assessment: {recommendation}.\n"
                "The candidate demonstrated foundational knowledge across the evaluated technical topics."
            )

interview_service = InterviewService()
