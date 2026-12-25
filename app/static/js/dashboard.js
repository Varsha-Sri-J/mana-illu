/* ==========================================================================
   Mana Illu Dashboard Interactions
   Live clock, Telugu-primary time greeting & household task checklist
   ========================================================================== */

(function () {
  const TELUGU_DAYS = [
    "ఆదివారం",
    "సోమవారం",
    "మంగళవారం",
    "బుధవారం",
    "గురువారం",
    "శుక్రవారం",
    "శనివారం",
  ];

  const liveTimeEl = document.getElementById("liveTime");
  const liveDateEl = document.getElementById("liveDate");
  const liveDayTeEl = document.getElementById("liveDayTe");

  const greetingTeluguEl = document.getElementById("greetingTelugu");
  const greetingEnglishEl = document.getElementById("greetingEnglish");
  const greetingSubtitleEl = document.getElementById("greetingSubtitle");
  const greetingSubtitleEnEl = document.getElementById("greetingSubtitleEn");

  function getGreetingForHour(hour) {
    if (hour >= 5 && hour < 12) {
      return {
        telugu: "శుభోదయం",
        english: "Good Morning • Shubhodayam",
        subtitle: "నమస్కారం — మన ఇంటికి ప్రశాంతమైన, ఆనందకరమైన ఉదయం.",
        subtitleEn: "Wishing our home a peaceful and bright morning.",
      };
    }
    if (hour >= 12 && hour < 17) {
      return {
        telugu: "శుభ మధ్యాహ్నం",
        english: "Good Afternoon • Shubha Madhyahnam",
        subtitle: "నమస్కారం — మధ్యాహ్న భోజనం తర్వాత కాసేపు విశ్రాంతి.",
        subtitleEn: "Hope everyone is having a restful afternoon.",
      };
    }
    if (hour >= 17 && hour < 21) {
      return {
        telugu: "శుభ సాయంత్రం",
        english: "Good Evening • Shubha Sayantram",
        subtitle: "నమస్కారం — సంధ్యా దీపం, టీ వేళ అందరం కలుద్దాం.",
        subtitleEn: "Evening lamp and family tea time at home.",
      };
    }
    return {
      telugu: "శుభ రాత్రి",
      english: "Good Night • Shubha Ratri",
      subtitle: "నమస్కారం — ఇంటి వారందరికీ ప్రశాంతమైన నిద్ర.",
      subtitleEn: "Wishing everyone a quiet, restful night.",
    };
  }

  function updateClockAndGreeting() {
    const now = new Date();

    if (liveTimeEl) {
      liveTimeEl.textContent = now.toLocaleTimeString("en-IN", {
        hour: "2-digit",
        minute: "2-digit",
        hour12: true,
      });
    }

    if (liveDateEl) {
      liveDateEl.textContent = now.toLocaleDateString("en-IN", {
        day: "numeric",
        month: "long",
        year: "numeric",
      });
    }

    if (liveDayTeEl) {
      liveDayTeEl.textContent = TELUGU_DAYS[now.getDay()];
    }

    const greeting = getGreetingForHour(now.getHours());
    if (greetingTeluguEl) greetingTeluguEl.textContent = greeting.telugu;
    if (greetingEnglishEl) greetingEnglishEl.textContent = greeting.english;
    if (greetingSubtitleEl) greetingSubtitleEl.textContent = greeting.subtitle;
    if (greetingSubtitleEnEl) greetingSubtitleEnEl.textContent = greeting.subtitleEn;
  }

  updateClockAndGreeting();
  window.setInterval(updateClockAndGreeting, 15000);

  // Interactive Phase 1 household task checklist counter
  const taskCounterEl = document.getElementById("taskCounter");
  const taskCheckboxes = Array.from(document.querySelectorAll(".js-task-toggle"));

  function updateTaskSummary() {
    if (!taskCounterEl) return;
    const completed = taskCheckboxes.filter(function (box) {
      return box.checked;
    }).length;
    taskCounterEl.textContent = completed + "/" + taskCheckboxes.length + " పూర్తి";
  }

  taskCheckboxes.forEach(function (checkbox) {
    checkbox.addEventListener("change", function () {
      const parentRow = checkbox.closest(".task-row");
      if (parentRow) {
        parentRow.classList.toggle("is-done", checkbox.checked);
      }
      updateTaskSummary();
    });
  });

  updateTaskSummary();
})();
