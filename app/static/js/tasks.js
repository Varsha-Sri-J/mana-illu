/* ==========================================================================
   Mana Illu Simple Household Noticeboard Tasks (Dashboard & /tasks)
   ========================================================================== */

(function () {
  const taskApp = document.querySelector("[data-task-app]");
  if (!taskApp) return;

  let tasksState = Array.isArray(window.MANA_ILLU_TASKS)
    ? window.MANA_ILLU_TASKS.slice()
    : [];
  let pendingDeleteId = null;

  const taskListEl = taskApp.querySelector(".js-task-list");
  const counterEl = document.getElementById("taskCounter");
  const pendingSummaryEl = document.getElementById("taskSummaryPending");
  const completedSummaryEl = document.getElementById("taskSummaryCompleted");

  const createForm = taskApp.querySelector(".js-task-create-form");
  const createErrorEl = taskApp.querySelector(".js-create-error");

  const editModal = document.getElementById("taskEditModal");
  const editForm = document.getElementById("taskEditForm");
  const editErrorEl = document.getElementById("editFormError");
  const closeEditBtn = document.getElementById("closeEditModalBtn");
  const cancelEditBtn = document.getElementById("cancelEditModalBtn");

  const deleteModal = document.getElementById("taskDeleteModal");
  const deletePreviewEl = document.getElementById("deleteTaskPreview");
  const closeDeleteBtn = document.getElementById("closeDeleteModalBtn");
  const cancelDeleteBtn = document.getElementById("cancelDeleteModalBtn");
  const confirmDeleteBtn = document.getElementById("confirmDeleteModalBtn");

  const toastEl = document.getElementById("appToast");
  let toastTimer = null;

  function showToast(message) {
    if (!toastEl) return;
    toastEl.textContent = message;
    toastEl.classList.add("is-visible");
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(function () {
      toastEl.classList.remove("is-visible");
    }, 2600);
  }

  function closeAllTaskMenus(exceptMenu) {
    document.querySelectorAll(".js-task-menu-dropdown").forEach(function (menu) {
      if (menu === exceptMenu) return;
      menu.hidden = true;
      const trigger = menu.parentElement && menu.parentElement.querySelector(".js-task-menu-btn");
      if (trigger) trigger.setAttribute("aria-expanded", "false");
    });
  }

  function updateCounters() {
    const completed = tasksState.filter(function (t) {
      return t.status === "completed";
    }).length;
    const pending = tasksState.length - completed;

    if (counterEl) {
      counterEl.textContent =
        completed + "/" + tasksState.length + " పూర్తయింది — Completed";
    }
    if (pendingSummaryEl) {
      pendingSummaryEl.textContent = "ఇంకా పూర్తి కాలేదు — Pending: " + pending;
    }
    if (completedSummaryEl) {
      completedSummaryEl.textContent = "పూర్తయింది — Completed: " + completed;
    }
  }

  function createThreeDotIcon() {
    const svgNS = "http://www.w3.org/2000/svg";
    const svg = document.createElementNS(svgNS, "svg");
    svg.setAttribute("width", "18");
    svg.setAttribute("height", "18");
    svg.setAttribute("viewBox", "0 0 24 24");
    svg.setAttribute("fill", "currentColor");
    svg.setAttribute("aria-hidden", "true");
    [5, 12, 19].forEach(function (cy) {
      const circle = document.createElementNS(svgNS, "circle");
      circle.setAttribute("cx", "12");
      circle.setAttribute("cy", String(cy));
      circle.setAttribute("r", "2");
      svg.appendChild(circle);
    });
    return svg;
  }

  function buildTaskRow(task) {
    const row = document.createElement("div");
    row.className = "task-row" + (task.status === "completed" ? " is-done" : "");
    row.dataset.taskId = String(task.id);
    row.dataset.status = task.status;

    const checkWrap = document.createElement("label");
    checkWrap.className = "task-check-wrap";
    checkWrap.setAttribute("for", "task-check-" + task.id);

    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.className = "task-checkbox js-task-toggle";
    checkbox.id = "task-check-" + task.id;
    checkbox.dataset.taskId = String(task.id);
    checkbox.checked = task.status === "completed";
    checkbox.setAttribute("aria-label", task.title);
    checkWrap.appendChild(checkbox);

    const content = document.createElement("div");
    content.className = "task-content";

    const titleSpan = document.createElement("span");
    titleSpan.className = "task-title-te";
    titleSpan.textContent = task.title;
    content.appendChild(titleSpan);

    const menuWrap = document.createElement("div");
    menuWrap.className = "task-menu";

    const menuBtn = document.createElement("button");
    menuBtn.type = "button";
    menuBtn.className = "task-menu-trigger js-task-menu-btn";
    menuBtn.setAttribute("aria-haspopup", "true");
    menuBtn.setAttribute("aria-expanded", "false");
    menuBtn.setAttribute("aria-label", "మరిన్ని చర్యలు — Actions for " + task.title);
    menuBtn.appendChild(createThreeDotIcon());

    const dropdown = document.createElement("div");
    dropdown.className = "task-menu-dropdown js-task-menu-dropdown";
    dropdown.setAttribute("role", "menu");
    dropdown.hidden = true;

    const editBtn = document.createElement("button");
    editBtn.type = "button";
    editBtn.setAttribute("role", "menuitem");
    editBtn.className = "task-menu-item js-task-edit";
    editBtn.dataset.taskId = String(task.id);
    editBtn.textContent = "సవరించు — Edit";

    const delBtn = document.createElement("button");
    delBtn.type = "button";
    delBtn.setAttribute("role", "menuitem");
    delBtn.className = "task-menu-item is-danger js-task-delete";
    delBtn.dataset.taskId = String(task.id);
    delBtn.textContent = "తొలగించు — Delete";

    dropdown.appendChild(editBtn);
    dropdown.appendChild(delBtn);
    menuWrap.appendChild(menuBtn);
    menuWrap.appendChild(dropdown);

    row.appendChild(checkWrap);
    row.appendChild(content);
    row.appendChild(menuWrap);
    return row;
  }

  function renderTasks() {
    if (!taskListEl) return;
    taskListEl.innerHTML = "";

    if (tasksState.length === 0) {
      const empty = document.createElement("p");
      empty.className = "task-empty-state";
      empty.textContent = "ప్రస్తుతం పనులు లేవు — No tasks yet.";
      taskListEl.appendChild(empty);
    } else {
      tasksState.forEach(function (task) {
        taskListEl.appendChild(buildTaskRow(task));
      });
    }
    updateCounters();
  }

  async function refreshTasks() {
    const res = await fetch("/api/tasks", {
      headers: { Accept: "application/json" },
    });
    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.error || "పనులు లోడ్ కాలేదు — Could not load tasks.");
    }
    tasksState = data.tasks || [];
    renderTasks();
  }

  // One-field quick-add submission
  if (createForm) {
    createForm.addEventListener("submit", async function (event) {
      event.preventDefault();
      if (createErrorEl) {
        createErrorEl.hidden = true;
        createErrorEl.textContent = "";
      }

      const formData = new FormData(createForm);
      const title = (formData.get("title") || "").toString().trim();

      if (!title) {
        if (createErrorEl) {
          createErrorEl.textContent =
            "దయచేసి పని వివరాలు రాయండి — Task description cannot be empty.";
          createErrorEl.hidden = false;
        }
        return;
      }

      try {
        const res = await fetch("/tasks", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Accept: "application/json",
            "X-Requested-With": "XMLHttpRequest",
          },
          body: JSON.stringify({ title: title }),
        });
        const data = await res.json();
        if (!res.ok) {
          throw new Error(data.error || "పని చేర్చలేకపోయాము — Could not add task.");
        }

        createForm.reset();
        await refreshTasks();
        showToast("కొత్త పని చేర్చబడింది — Task added.");
      } catch (err) {
        if (createErrorEl) {
          createErrorEl.textContent = err.message;
          createErrorEl.hidden = false;
        }
      }
    });
  }

  // Edit modal helpers
  function openEditModal(task) {
    if (!editModal || !editForm) return;
    document.getElementById("editTaskId").value = task.id;
    document.getElementById("editTaskTitle").value = task.title || "";

    if (editErrorEl) {
      editErrorEl.hidden = true;
      editErrorEl.textContent = "";
    }
    editModal.hidden = false;
    editModal.setAttribute("aria-hidden", "false");
    document.getElementById("editTaskTitle").focus();
  }

  function closeEditModal() {
    if (!editModal) return;
    editModal.hidden = true;
    editModal.setAttribute("aria-hidden", "true");
  }

  if (closeEditBtn) closeEditBtn.addEventListener("click", closeEditModal);
  if (cancelEditBtn) cancelEditBtn.addEventListener("click", closeEditModal);
  if (editModal) {
    editModal.addEventListener("click", function (event) {
      if (event.target === editModal) closeEditModal();
    });
  }

  if (editForm) {
    editForm.addEventListener("submit", async function (event) {
      event.preventDefault();
      if (editErrorEl) {
        editErrorEl.hidden = true;
        editErrorEl.textContent = "";
      }

      const taskId = document.getElementById("editTaskId").value;
      const title = document.getElementById("editTaskTitle").value.trim();

      if (!title) {
        if (editErrorEl) {
          editErrorEl.textContent =
            "దయచేసి పని వివరాలు రాయండి — Task description cannot be empty.";
          editErrorEl.hidden = false;
        }
        return;
      }

      try {
        const res = await fetch("/tasks/" + taskId, {
          method: "PUT",
          headers: {
            "Content-Type": "application/json",
            Accept: "application/json",
          },
          body: JSON.stringify({ title: title }),
        });
        const data = await res.json();
        if (!res.ok) {
          throw new Error(data.error || "మార్పులు సేవ్ కాలేదు — Failed to update task.");
        }
        closeEditModal();
        await refreshTasks();
        showToast("మార్పులు సేవ్ చేయబడ్డాయి — Task updated.");
      } catch (err) {
        if (editErrorEl) {
          editErrorEl.textContent = err.message;
          editErrorEl.hidden = false;
        }
      }
    });
  }

  // Delete confirmation modal helpers
  function openDeleteModal(task) {
    if (!deleteModal) return;
    pendingDeleteId = task.id;
    if (deletePreviewEl) {
      deletePreviewEl.textContent = task.title;
    }
    deleteModal.hidden = false;
    deleteModal.setAttribute("aria-hidden", "false");
    if (confirmDeleteBtn) confirmDeleteBtn.focus();
  }

  function closeDeleteModal() {
    if (!deleteModal) return;
    pendingDeleteId = null;
    deleteModal.hidden = true;
    deleteModal.setAttribute("aria-hidden", "true");
  }

  if (closeDeleteBtn) closeDeleteBtn.addEventListener("click", closeDeleteModal);
  if (cancelDeleteBtn) cancelDeleteBtn.addEventListener("click", closeDeleteModal);
  if (deleteModal) {
    deleteModal.addEventListener("click", function (event) {
      if (event.target === deleteModal) closeDeleteModal();
    });
  }

  if (confirmDeleteBtn) {
    confirmDeleteBtn.addEventListener("click", async function () {
      if (!pendingDeleteId) return;
      const targetId = pendingDeleteId;
      try {
        const res = await fetch("/tasks/" + targetId, {
          method: "DELETE",
          headers: { Accept: "application/json" },
        });
        const data = await res.json();
        if (!res.ok) {
          throw new Error(data.error || "పని తొలగించలేకపోయాము — Could not delete task.");
        }
        closeDeleteModal();
        await refreshTasks();
        showToast("పని తొలగించబడింది — Task deleted.");
      } catch (err) {
        closeDeleteModal();
        showToast(err.message);
      }
    });
  }

  // Close menus on outside click or Escape
  document.addEventListener("click", function (event) {
    if (!event.target.closest(".task-menu")) {
      closeAllTaskMenus(null);
    }
  });

  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape") {
      closeAllTaskMenus(null);
    }
  });

  // Event delegation for checkbox toggle, three-dot menu, edit, and delete
  if (taskListEl) {
    taskListEl.addEventListener("change", async function (event) {
      const checkbox = event.target.closest(".js-task-toggle");
      if (!checkbox) return;

      const taskId = checkbox.dataset.taskId;
      try {
        const res = await fetch("/tasks/" + taskId + "/toggle", {
          method: "PATCH",
          headers: { Accept: "application/json" },
        });
        const data = await res.json();
        if (!res.ok) {
          throw new Error(data.error || "స్థితి మార్చలేకపోయాము — Could not update status.");
        }
        await refreshTasks();
        const isDone = data.task && data.task.status === "completed";
        showToast(
          isDone
            ? "పని పూర్తయింది — Task marked as completed."
            : "పని మళ్ళీ ప్రారంభించబడింది — Task marked as pending."
        );
      } catch (err) {
        checkbox.checked = !checkbox.checked;
        showToast(err.message);
      }
    });

    taskListEl.addEventListener("click", function (event) {
      const menuBtn = event.target.closest(".js-task-menu-btn");
      if (menuBtn) {
        event.stopPropagation();
        const dropdown = menuBtn.parentElement.querySelector(".js-task-menu-dropdown");
        if (!dropdown) return;
        const willOpen = dropdown.hidden;
        closeAllTaskMenus(willOpen ? dropdown : null);
        dropdown.hidden = !willOpen;
        menuBtn.setAttribute("aria-expanded", String(willOpen));
        return;
      }

      const editBtn = event.target.closest(".js-task-edit");
      if (editBtn) {
        closeAllTaskMenus(null);
        const taskId = Number(editBtn.dataset.taskId);
        const task = tasksState.find(function (item) {
          return item.id === taskId;
        });
        if (task) openEditModal(task);
        return;
      }

      const deleteBtn = event.target.closest(".js-task-delete");
      if (deleteBtn) {
        closeAllTaskMenus(null);
        const taskId = Number(deleteBtn.dataset.taskId);
        const task = tasksState.find(function (item) {
          return item.id === taskId;
        });
        if (task) openDeleteModal(task);
      }
    });
  }

  updateCounters();
})();
