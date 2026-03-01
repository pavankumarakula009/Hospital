(function () {
    function localeFromLang(lang) {
        const map = {
            en: "en-US",
            hi: "hi-IN",
            te: "te-IN",
            ta: "ta-IN",
            kn: "kn-IN",
            bn: "bn-IN",
            ml: "ml-IN",
            es: "es-ES"
        };
        return map[lang] || "en-US";
    }

    function speakText(text) {
        if (!("speechSynthesis" in window)) {
            alert("Speech synthesis not supported in this browser.");
            return;
        }
        const msg = new SpeechSynthesisUtterance(text);
        msg.lang = localeFromLang(document.documentElement.lang);
        window.speechSynthesis.cancel();
        window.speechSynthesis.speak(msg);
    }

    const readBtn = document.getElementById("voiceReadBtn");
    if (readBtn) {
        readBtn.addEventListener("click", function () {
            const content = document.querySelector("main");
            if (!content) return;
            speakText(content.innerText.slice(0, 1800));
        });
    }

    function startRecognition(onResult) {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (!SpeechRecognition) {
            alert("Voice recognition not supported in this browser.");
            return null;
        }
        const recognition = new SpeechRecognition();
        recognition.lang = localeFromLang(document.documentElement.lang);
        recognition.interimResults = false;
        recognition.maxAlternatives = 1;
        recognition.onresult = function (event) {
            const text = event.results[0][0].transcript.trim();
            onResult(text);
        };
        recognition.onerror = function () {
            alert("Could not understand voice input.");
        };
        recognition.start();
        return recognition;
    }

    const cmdBtn = document.getElementById("voiceCmdBtn");
    if (cmdBtn) {
        cmdBtn.addEventListener("click", function () {
            startRecognition(function (text) {
                const cmd = text.toLowerCase();
                if (cmd.includes("home")) window.location.href = "/home";
                else if (cmd.includes("doctor")) window.location.href = "/doctors";
                else if (cmd.includes("appointment")) window.location.href = "/appointments";
                else if (cmd.includes("assistant")) window.location.href = "/assistant";
                else if (cmd.includes("pharmacy")) window.location.href = "/pharmacy";
                else if (cmd.includes("help")) window.location.href = "/helpline";
                else if (cmd.includes("logout")) window.location.href = "/logout";
                else speakText("Command not recognized. Try again.");
            });
        });
    }

    const voiceProblemBtn = document.getElementById("voiceProblemBtn");
    if (voiceProblemBtn) {
        voiceProblemBtn.addEventListener("click", function () {
            startRecognition(function (text) {
                const problemInput = document.getElementById("problemInput");
                if (problemInput) {
                    problemInput.value = text;
                    speakText("Problem captured. Press Get Suggestion.");
                }
            });
        });
    }
})();
