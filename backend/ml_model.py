import pandas as pd
import os

class SkillGapAnalyzer:
    def __init__(self):
        self.df = None
        self.role_map = {}
        self.load_data()

    def load_data(self):
        """Load and preprocess the job skills data"""
        csv_path = os.path.join(os.path.dirname(__file__), 'role.csv')

        if not os.path.exists(csv_path):
            raise FileNotFoundError(f"❌ CSV file not found at: {csv_path}")

        df = pd.read_csv(csv_path)
        df['role'] = df['role'].astype(str).str.strip().str.lower()
        df['skills'] = df['skills'].astype(str)
        df['min_score'] = pd.to_numeric(df['min_score'], errors='coerce')
        df['max_score'] = pd.to_numeric(df['max_score'], errors='coerce')
        df = df.dropna(subset=['role', 'skills', 'min_score', 'max_score'])
        df = df[df['role'] != '']

        role_map = {}
        for _, row in df.iterrows():
            raw_skills = [s.strip().lower() for s in str(row['skills']).split(',') if s.strip()]
            if not raw_skills:
                continue
            unique_skills = []
            seen = set()
            for skill in raw_skills:
                if skill not in seen:
                    seen.add(skill)
                    unique_skills.append(skill)
            entry = {
                "required_skills": unique_skills,
                "min_score": float(row['min_score']),
                "max_score": float(row['max_score'])
            }
            role_map.setdefault(row['role'], []).append(entry)

        self.df = df
        self.role_map = role_map

    def analyze_skills(self, user_role, user_skills, user_score):
        """
        Analyze user's missing skills and overall match for a given role.
        """
        if not user_role:
            return {"error": "⚠️ Job role is required."}

        role_key = user_role.strip().lower()
        role_entries = self.role_map.get(role_key)
        if not role_entries:
            return {"error": f"⚠️ Job role '{user_role}' not found in dataset."}

        if isinstance(user_skills, str):
            user_skills = [s.strip() for s in user_skills.split(',') if s.strip()]
        elif not isinstance(user_skills, (list, tuple, set)):
            user_skills = []

        normalized_skills = []
        for skill in user_skills:
            if isinstance(skill, str):
                value = skill.strip().lower()
                if value:
                    normalized_skills.append(value)

        user_skill_set = set(normalized_skills)
        if not user_skill_set:
            return {"error": "⚠️ At least one skill must be provided."}

        try:
            score_value = float(user_score)
        except (TypeError, ValueError):
            score_value = 0.0

        best_match = None
        for entry in role_entries:
            required = entry["required_skills"]
            missing = [skill for skill in required if skill not in user_skill_set]
            matched = len(required) - len(missing)
            total = len(required)
            skill_match_percent = (matched / total) * 100 if total else 0.0

            min_score = entry["min_score"]
            max_score = entry["max_score"]
            if max_score <= min_score:
                normalized_score = 1.0 if score_value >= max_score else 0.0
            else:
                normalized_score = (score_value - min_score) / (max_score - min_score)
            normalized_score = max(0.0, min(normalized_score, 1.0))

            overall_match = (0.7 * skill_match_percent) + (0.3 * (normalized_score * 100))
            candidate = {
                "role": user_role,
                "matched_skills": matched,
                "total_skills": total,
                "missing_skills": missing,
                "skill_match_percent": round(skill_match_percent, 2),
                "overall_match_percent": round(overall_match, 2),
            }

            if not best_match or candidate["overall_match_percent"] > best_match["overall_match_percent"]:
                best_match = candidate

        return best_match


# ✅ Create a global instance
analyzer = SkillGapAnalyzer()
