# ⚡ Quick Start - AI Quiz Generator

## 🎯 What You Get

A fully functional **AI Quiz Generator** that creates **50 MCQs** based on any skill and difficulty level using Google Gemini AI.

---

## 🚀 Start in 3 Steps

### Step 1: Open Terminal 1 - Start Backend
```bash
cd backend
python app.py
```
✅ You should see: `Running on http://localhost:8000`

### Step 2: Open Terminal 2 - Start Frontend
```bash
cd frontend
npm start
```
✅ Browser opens automatically to `http://localhost:3000`

### Step 3: Use Quiz Generator
1. Click **"Quiz"** in the top navigation
2. Enter skills: `Python, Machine Learning, SQL`
3. Select level: `Intermediate`
4. Click **"Generate Quiz (50 Questions)"**
5. Wait 30-60 seconds for AI to generate questions
6. Answer all 50 questions
7. Click **"Submit Quiz"**
8. See your score & feedback! 🎉

---

## ✅ Prerequisites Check

**Make sure you have:**
- ✅ Python installed (`python --version`)
- ✅ Node.js installed (`node --version`)
- ✅ GOOGLE_API_KEY in `backend/.env`
- ✅ MongoDB URI configured in `backend/.env`

---

## 🔑 Get GOOGLE_API_KEY (Free!)

1. Go to: https://makersuite.google.com/app/apikey
2. Click **"Create API Key"**
3. Copy the key
4. Paste in `backend/.env` like this:
   ```env
   GOOGLE_API_KEY=your_key_here
   ```

---

## 📊 Example: What the Quiz Looks Like

```
Your Quiz (Intermediate Level)                    Question 3 of 50

[████░░░░░░░░░░░░░░░░░░░░░] 6%

1. What is the difference between lists and tuples in Python?
   ○ Lists are mutable, tuples are immutable
   ○ Tuples are mutable, lists are immutable  
   ○ They have no differences
   ○ Lists can only store numbers

   [Submit Quiz]

🎉 Quiz Completed!
Your Score: 42 / 50
Percentage: 84%
⭐ Great Job! You have a strong understanding.
```

---

## 📝 File Structure

```
backend/
├── app.py                    # Main Flask app
├── routes/
│   └── quizApp.py           # ✨ NEW: Quiz generator
├── .env                      # Your API keys
└── requirements.txt          # Dependencies

frontend/
├── src/
│   ├── components/
│   │   └── Quiz.js          # ✨ ENHANCED: Quiz interface
│   └── utils/
│       └── api.js           # API helper
```

---

## 🧪 Test the API (Optional)

Open PowerShell and run:

```powershell
$headers = @{"Content-Type" = "application/json"}
$body = @{
    skills = "Python, SQL"
    level = "beginner"
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://localhost:8000/quiz/generate_quiz" `
  -Method POST `
  -Headers $headers `
  -Body $body
```

---

## 🆘 Common Issues

| Issue | Solution |
|-------|----------|
| Backend won't start | Check Python is installed: `python --version` |
| Frontend won't start | Check Node.js: `node --version`, then `npm install` |
| "Cannot find API key" | Add GOOGLE_API_KEY to `backend/.env` |
| Quiz takes too long | Normal! Gemini takes 30-60 seconds for 50 questions |
| "Cannot reach server" | Make sure backend is running on port 8000 |

---

## 📚 Full Documentation

For detailed setup, customization, and troubleshooting:
👉 See: **QUIZ_GENERATOR_GUIDE.md**

---

## 💡 Tips

✨ **Best Skills Format:**
- ✅ Good: "Advanced Python Backend Development"
- ❌ Avoid: "coding"

⚡ **Speed Tips:**
- Questions take 30-60 seconds to generate (this is normal)
- Don't refresh while generating

🎓 **For Best Results:**
- Use specific skills separated by commas
- Match difficulty level to your actual level
- Review incorrect answers to learn

---

## 🎉 You're All Set!

Your AI Quiz Generator is ready to use. Start generating custom quizzes now! 🚀