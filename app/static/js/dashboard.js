/* ==========================================================================
   Mana Illu Dashboard Interactions
   Live clock, time-aware Telugu greeting & Phase 1 task checklist state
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

  function getGreetingForHour(hour) {
    if (hour >= 5 && hour < 12) {
      return {
        telugu: "శుభోదయం",
        transliteration: "Shubhodayam",
        english: "Good Morning",
        subtitle: "నమస్కారం • Wishing our home a calm, bright morning.",
      };
    }
    if (hour >= 12 && hour < 17) {
      return {
        telugu: "శుభ మధ్యాహ్నం",
        transliteration: "Shubha Madhyahnam",
        english: "Good Afternoon",
        subtitle: "నమస్కారం • Hope everyone is having a warm afternoon.",
      };
    }
    if (hour >= 17 && hour < 21) {
      return {
        telugu: "శుభ సాయంత్రం",
        transliteration: "Shubha Sayantram",
        english: "Good Evening",
        subtitle: "నమస్కారం • Time to wind down together at home.",
      };
    }
    return {
      telugu: "శుభ రాత్రి",
      transliteration: "Shubha Ratri",
      english: "Good Night",
      subtitle: "నమస్కారం • Peaceful rest for the whole family.",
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
        weekday: "long",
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
    if (greetingEnglishEl) {
      greetingEnglishEl.textContent = greeting.transliteration + " — " + greeting.english;
    }
    if (greetingSubtitleEl) greetingSubtitleEl.textContent = greeting.subtitle;
  }

  updateClockAndGreeting();
  window.setInterval(updateClockAndGreeting, 15000);

  // Interactive Phase 1 task checklist counter
  const taskCounterEl = document.getElementById("taskCounter");
  const taskCheckboxes = Array.from(document.querySelectorAll(".js-task-toggle"));

  function updateTaskSummary() {
    if (!taskCounterEl) return;
    const completed = taskCheckboxes.filter(function (box) {
      return box.checked;
    }).length;
    taskCounterEl.textContent = completed + "/" + taskCheckboxes.length + " Done";
  }

  taskCheckboxes.forEach(function (checkbox) {
    checkbox.addEventListener("change", function () {
      const parentCard = checkbox.closest(".task-item");
      if (parentCard) {
        parentCard.classList.toggle("is-done", checkbox.checked);
      }
      updateTaskSummary();
    });
  });

  updateTaskSummary();
})();
