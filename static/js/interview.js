let index = 0;
let timer;
let timeLeft = 60;

let interviewActive = false;
let isSpeaking = false;

let answers = [];
let currentAnswer = "";

let recognition;
let voices = [];

// ================= LOAD VOICES =================
speechSynthesis.onvoiceschanged = () => {
    voices = speechSynthesis.getVoices();
};

// ================= CHAT =================
function addMessage(text, type){
    let chat = document.getElementById("chat");

    let div = document.createElement("div");
    div.className = "message " + type;

    div.innerText = text;

    chat.appendChild(div);
    chat.scrollTop = chat.scrollHeight;
}

function typeMessage(text, callback){

    let chat = document.getElementById("chat");

    let div = document.createElement("div");
    div.className = "message ai";

    chat.appendChild(div);

    let i = 0;

    function typing(){
        if(i < text.length){
            div.innerHTML += text.charAt(i);
            i++;
            setTimeout(typing, 10);
        } else {
            if(callback) callback();
        }
    }

    typing();
}

// ================= THINKING =================
function showThinking(){
    let chat = document.getElementById("chat");

    let div = document.createElement("div");
    div.className = "message ai typing";
    div.id = "thinkingBubble";

    div.innerText = "Typing...";

    chat.appendChild(div);
    chat.scrollTop = chat.scrollHeight;
}

function removeThinking(){
    let el = document.getElementById("thinkingBubble");
    if(el) el.remove();
}

// ================= START =================
function startInterview(){

    if(interviewActive) return;

    interviewActive = true;

    showThinking();

    setTimeout(() => {

        removeThinking();

        typeMessage("Hello, welcome to your AI mock interview. Let's begin.", () => {

            speakText("Hello, welcome to your AI mock interview. Let's begin.", () => {

                askQuestion();

            });

        });

    }, 1000);

    // Camera (safe)
    navigator.mediaDevices.getUserMedia({ video: true })
    .then(stream => {
        let cam = document.getElementById("camera");
        if(cam){
            cam.srcObject = stream;
        }
    })
    .catch(() => {});
}

// ================= ASK =================
function askQuestion(){

    if(!interviewActive) return;

    clearInterval(timer);

    if(index >= questions.length){
        endInterview();
        return;
    }

    let q = questions[index];

    showThinking();

    setTimeout(() => {

        removeThinking();

        typeMessage(q, () => {

            speakText(q, () => {

                startTimer();
                index++;

            });

        });

    }, 1200);
}

// ================= TIMER =================
function startTimer(){

    timeLeft = 60;
    document.getElementById("timer").innerText = "Time: " + timeLeft + "s";

    timer = setInterval(() => {

        timeLeft--;
        document.getElementById("timer").innerText = "Time: " + timeLeft + "s";

        if(timeLeft <= 0){

            clearInterval(timer);

            if(currentAnswer.trim() !== ""){
                answers.push(currentAnswer);
                addMessage(currentAnswer, "user");
            }

            currentAnswer = "";
            askQuestion();
        }

    }, 1000);
}

// ================= SPEECH =================
function recordAnswer(){

    if(!interviewActive || isSpeaking) return;

    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

    if(!SpeechRecognition){
        alert("Speech not supported");
        return;
    }

    if(recognition){
        recognition.stop();
    }

    recognition = new SpeechRecognition();

    recognition.continuous = true;
    recognition.interimResults = true;

    let finalTranscript = "";

    recognition.start();

    recognition.onresult = function(event){

        let interim = "";

        for(let i = event.resultIndex; i < event.results.length; i++){

            let text = event.results[i][0].transcript;

            if(event.results[i].isFinal){
                finalTranscript += text + " ";
            } else {
                interim += text;
            }
        }

        currentAnswer = finalTranscript + interim;
        document.getElementById("inputBox").value = currentAnswer;
    };

    // 🔥 FIX: keep recording alive
    recognition.onend = function(){
        if(interviewActive){
            recognition.start();
        }
    };
}

// ================= SUBMIT ANSWER =================
function submitAnswer(){

    if(!interviewActive) return;

    let typed = document.getElementById("inputBox").value.trim();
    let code = "";
    let codeEditor = document.getElementById("codeEditor");

    if(codeEditor){
        code = codeEditor.value.trim();
    }

    // 🔥 Detect if current question is coding
    let questionText = questions[index - 1].toLowerCase();

    let isCodingQuestion =
        questionText.includes("code") ||
        questionText.includes("program") ||
        questionText.includes("write") ||
        questionText.includes("algorithm");

    // 🔥 PRIORITY LOGIC
    if(typed !== ""){
        currentAnswer = typed;
    }

    // ✅ CODING ANSWER CASE
    if(isCodingQuestion){

        if(code === ""){
            alert("Please write your code!");
            return;
        }

        currentAnswer = "Code Answer:\n" + code;
    }

    // ✅ NORMAL ANSWER CASE
    else{

        if(!currentAnswer || currentAnswer.length < 2){
            alert("Please enter or speak your answer");
            return;
        }

        // append code if also written
        if(code !== ""){
            currentAnswer += "\n\nCode:\n" + code;
        }
    }

    // STOP MIC
    if(recognition){
        recognition.stop();
        recognition = null;
    }

    clearInterval(timer);

    let answerText = currentAnswer;

    answers.push(answerText);
    addMessage(answerText, "user");

    currentAnswer = "";
    document.getElementById("inputBox").value = "";

    // 🔥 CLEAR CODE EDITOR AFTER SUBMIT
    if(codeEditor){
        codeEditor.value = "";
    }

    let questionIndex = index - 1;

    showThinking();

    fetch("/analyze_answer", {
        method:"POST",
        headers:{
            "Content-Type":"application/json"
        },
        body:JSON.stringify({
            question: questions[questionIndex],
            answer: answerText
        })
    })
    .then(res => res.json())
    .then(data => {

        setTimeout(() => {

            removeThinking();

            if(data.level === "weak" && data.followup){

                typeMessage(data.followup, () => {
                    speakText(data.followup, () => {
                        startTimer();
                    });
                });

            } else {
                askQuestion();
            }

        }, 1000);

    })
    .catch(() => {
        removeThinking();
        askQuestion();
    });
}

// ================= END =================
function endInterview(){

    interviewActive = false;

    clearInterval(timer);
    speechSynthesis.cancel();

    if(recognition){
        recognition.stop();
        recognition = null;
    }

    addMessage("Interview Finished.", "ai");

    setTimeout(() => {
        submitInterview();
    }, 1500);
}

// ================= SUBMIT =================
function submitInterview(){

    fetch("/submit_interview", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            answers: answers,
            questions: questions
        })
    })
    .then(res => res.json())
    .then(data => {

        localStorage.setItem("feedback", JSON.stringify(data));
        window.location.href = "/result";

    })
    .catch(() => {
        alert("Submission failed");
    });
}

// ================= STOP =================
function stopInterview(){
    endInterview();
}

// ================= VOICE =================
function speakText(text, callback){

    if(!interviewActive) return;

    isSpeaking = true;

    speechSynthesis.cancel();

    let speech = new SpeechSynthesisUtterance(text);

    let available = voices.length ? voices : speechSynthesis.getVoices();

    // 🔥 BEST VOICE SELECTION
    let preferred =
        available.find(v => v.name.includes("Google US English")) ||
        available.find(v => v.name.includes("Samantha")) ||
        available.find(v => v.lang === "en-US");

    speech.voice = preferred || available[0];
    speech.rate = 0.9;
    speech.pitch = 1;

    speech.onend = () => {
        isSpeaking = false;
        if(callback) callback();
    };

    speechSynthesis.speak(speech);
}