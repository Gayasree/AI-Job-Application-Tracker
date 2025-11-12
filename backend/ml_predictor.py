from flask import Blueprint, request, jsonify
from ml_model import analyzer

skill_bp = Blueprint("skill_bp", __name__)

@skill_bp.route("/predict/skills", methods=["POST"])
def predict_skills():
    data = request.get_json()
    role = data.get("role")
    skills = data.get("skills", [])
    score = data.get("score", 0)

    result = analyzer.analyze_skills(role, skills, score)
    return jsonify(result)
