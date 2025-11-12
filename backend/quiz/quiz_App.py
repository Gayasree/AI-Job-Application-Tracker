from flask import Blueprint, request, jsonify
import google.generativeai as genai
import os
import json

quiz_bp = Blueprint("quiz", __name__)

# ================================
# 🔹 Gemini Configuration
# ================================
gemini_api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
model = None
if gemini_api_key:
    genai.configure(api_key=gemini_api_key)
    model = genai.GenerativeModel("gemini-2.0-flash-lite")

# ================================
# 🔹 Generate Quiz Route
# ================================
@quiz_bp.route("/generate_quiz", methods=["POST"])
def generate_quiz():
    if model is None:
        return jsonify({"error": "Gemini API key not configured"}), 500
    try:
        data = request.get_json()
        skill = data.get("skill")
        level = data.get("level", "Beginner")

        if not skill:
            return jsonify({"error": "Skill field is required"}), 400

        # Difficulty prompt
        level_text = {
            "Beginner": "basic and conceptual",
            "Intermediate": "moderately challenging",
            "Advanced": "complex and scenario-based"
        }.get(level, "basic")

        prompt = f"""
        Generate a 50-question multiple-choice quiz on the topic "{skill}".
        The questions should be {level_text}.
        Each question should have 4 options and 1 correct answer.
        Return the output in **valid JSON format only** as a list like:
        [
          {{
            "question": "...",
            "options": ["...", "...", "...", "..."],
            "answer": "..."
          }}
        ]
        """

        # Gemini API call
        response = model.generate_content(prompt)
        quiz_text = response.text.strip().replace("```json", "").replace("```", "")
        quiz_data = json.loads(quiz_text)
        return jsonify({"quiz": quiz_data})

    except json.JSONDecodeError:
        return jsonify({"error": "Invalid response format from Gemini"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500
