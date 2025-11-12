// Simple connection test for Quiz API
async function testQuizConnection() {
    try {
        console.log("Testing backend connection...");
        
        const response = await fetch("http://127.0.0.1:8000/quiz/generate_quiz", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ skill: "JavaScript", level: "Beginner" }),
        });

        const data = await response.json();
        
        if (data.quiz) {
            console.log("✅ Connection successful! Quiz generated:");
            console.log(data.quiz);
        } else {
            console.log("❌ Error:", data.error);
        }
    } catch (err) {
        console.log("❌ Connection failed:", err.message);
    }
}

testQuizConnection();