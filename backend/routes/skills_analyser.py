from flask import Blueprint, request, jsonify
from ml_model import analyzer  # import your SkillGapAnalyzer instance

company_predictor_bp = Blueprint("skill_gap_analyzer", __name__)

@company_predictor_bp.route("/analyze", methods=["POST"])
def analyze_skills():
    try:
        data = request.get_json() or {}

        role = data.get('role', '').strip()
        skills = data.get('skills', [])
        score = data.get('score', 0)

        if not role or not skills:
            return jsonify({"error": "Please provide both role and skills"}), 400

        # Convert score safely
        try:
            score = float(score)
        except ValueError:
            return jsonify({"error": "Invalid score format"}), 400

        # Run analysis
        result = analyzer.analyze_skills(role, skills, score)

        if "error" in result:
            return jsonify(result), 404

        return jsonify({
            "role": result["role"],
            "matched_skills": result["matched_skills"],
            "total_skills": result["total_skills"],
            "missing_skills": result["missing_skills"],
            "skill_match_percent": result["skill_match_percent"],
            "overall_match_percent": result["overall_match_percent"]
        }), 200

    except Exception as e:
        print("❌ Error during skill gap analysis:", e)
        return jsonify({"error": "Internal server error"}), 500
