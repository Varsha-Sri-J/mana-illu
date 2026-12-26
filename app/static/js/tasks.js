/* ==========================================================================
   Mana Illu Persistent Family Task Manager (Dashboard & /tasks Page)
   ========================================================================== */

(function () {
  const PROFILE_KEY = "mana-illu-active-member";
  const taskApp = document.querySelector("[data-task-app]");
  if (!taskApp) return;

  let tasksState = Array.isArray(window.MANA_ILLU_TASKS)
    ? window.MANA_ILLU_TASKS.slice()
    : [];

  const taskListEl = taskApp.querySelector(".js-task-list");
  const counterEl = document.getElementById("taskCounter");
  const pendingSummaryEl = document.getElementById("taskSummaryPending");
  const completedSummaryEl = document.getElementById("taskSummaryCompleted");

  const filterMemberEl = taskApp.querySelector(".js-filter-member");
  const filterStatusEl = taskApp.querySelector(".js-filter-status");
  const filterTypeEl = taskApp.querySelector(".js-filter-type");

  const createForm = taskApp.querySelector(".js-task-create-form");
  const createErrorEl = taskApp.querySelector(".js-create-error");
  const quickAddForm = document.getElementById("dashboardQuickAdd");

  const activeProfileSelect = taskApp.querySelector(".js-active-profile");
  const createdByInput = taskApp.querySelector(".js-created-by-input");

  const editModal = document.getElementById("taskEditModal");
  const editForm = document.getElementById("taskEditForm");
  const editErrorEl = document.getElementById("editFormError");
  const closeEditBtn = document.getElementById("closeEditModalBtn");
  const cancelEditBtn = document.getElementById("cancelEditModalBtn");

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

  function syncActiveProfile() {
    if (!activeProfileSelect) return;
    try {
      const saved = localStorage.getItem(PROFILE_KEY);
      if (saved && activeProfileSelect.querySelector('option[value="' + saved + '"]')) {
        activeProfileSelect.value = saved;
      }
    } catch (err) {
      // Ignore storage errors
    }
    if (createdByInput) {
      createdByInput.value = activeProfileSelect.value;
    }
  }

  if (activeProfileSelect) {
    syncActiveProfile();
    activeProfileSelect.addEventListener("change", function () {
      try {
        localStorage.setItem(PROFILE_KEY, activeProfileSelect.value);
      } catch (err) {
        // Ignore storage errors
      }
      if (createdByInput) {
        createdByInput.value = activeProfileSelect.value;
      }
    });
  }

  // Toggle compact quick-add form on the dashboard
  document.querySelectorAll(".js-toggle-quick-add").forEach(function (btn) {
    btn.addEventListener("click", function () {
      if (!quickAddForm) return;
      const shouldShow = quickAddForm.hasAttribute("hidden");
      if (shouldShow) {
        quickAddForm.removeAttribute("hidden");
        const titleInput = quickAddForm.querySelector('input[name="title"]');
        if (titleInput) titleInput.focus();
      } else {
        quickAddForm.setAttribute("hidden", "");
      }
      document.querySelectorAll(".js-toggle-quick-add").forEach(function (toggleBtn) {
        toggleBtn.setAttribute("aria-expanded", String(shouldShow));
      });
    });
  });

  function priorityLabel(priority) {
    if (priority === "high") return "అధిక • High";
    if (priority === "low") return "సాధారణ • Low";
    return "మధ్యస్థ • Medium";
  }

  function typeLabel(taskType) {
    return taskType === "personal" ? "వ్యక్తిగత • Personal" : "ఉమ్మడి • Shared";
  }

  function updateCounters() {
    const completed = tasksState.filter(function (t) {
      return t.status === "completed";
    }).length;
    const pending = tasksState.length - completed;

    if (counterEl) {
      counterEl.textContent = completed + "/" + tasksState.length + " పూర్తి";
    }
    if (pendingSummaryEl) {
      pendingSummaryEl.textContent = "బాకీ పనులు: " + pending;
    }
    if (completedSummaryEl) {
      completedSummaryEl.textContent = "పూర్తయినవి: " + completed;
    }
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

    const titleLine = document.createElement("div");
    titleLine.className = "task-title-line";
    const titleSpan = document.createElement("span");
    titleSpan.className = "task-title-te";
    titleSpan.textContent = task.title;
    titleLine.appendChild(titleSpan);
    content.appendChild(titleLine);

    if (task.description) {
      const desc = document.createElement("p");
      desc.className = "task-desc";
      desc.textContent = task.description;
      content.appendChild(desc);
    }

    const metaLine = document.createElement("div");
    metaLine.className = "task-meta-line";

    const memberTag = document.createElement("span");
    memberTag.className = "task-member-tag";
    if (task.assignee_name) {
      const dot = document.createElement("span");
      dot.className = "member-dot";
      dot.style.backgroundColor = task.assignee_color || "#861e18";
      memberTag.appendChild(dot);
      memberTag.appendChild(
        document.createTextNode(" " + task.assignee_name_te + " (" + task.assignee_name + ")")
      );
    } else {
      memberTag.textContent = "అందరూ (Unassigned)";
    }
    metaLine.appendChild(memberTag);

    const typeTag = document.createElement("span");
    typeTag.className = "task-type-tag";
    typeTag.textContent = typeLabel(task.task_type);
    metaLine.appendChild(typeTag);

    const priorityTag = document.createElement("span");
    priorityTag.className = "task-priority-tag priority-" + task.priority;
    priorityTag.textContent = priorityLabel(task.priority);
    metaLine.appendChild(priorityTag);

    if (task.due_date) {
      const dueTag = document.createElement("span");
      dueTag.className = "task-due-tag";
      dueTag.textContent = "తేదీ: " + task.due_date;
      metaLine.appendChild(dueTag);
    }

    content.appendChild(metaLine);

    const actions = document.createElement("div");
    actions.className = "task-actions";

    const editBtn = document.createElement("button");
    editBtn.type = "button";
    editBtn.className = "task-action-btn js-task-edit";
    editBtn.dataset.taskId = String(task.id);
    editBtn.textContent = "సవరించు";
    editBtn.setAttribute("aria-label", "Edit " + task.title);

    const delBtn = document.createElement("button");
    delBtn.type = "button";
    delBtn.className = "task-action-btn is-danger js-task-delete";
    delBtn.dataset.taskId = String(task.id);
    delBtn.textContent = "తొలగించు";
    delBtn.setAttribute("aria-label", "Delete " + task.title);

    actions.appendChild(editBtn);
    actions.appendChild(delBtn);

    row.appendChild(checkWrap);
    row.appendChild(content);
    row.appendChild(actions);
    return row;
  }

  function renderTasks() {
    if (!taskListEl) return;
    taskListEl.innerHTML = "";

    if (tasksState.length === 0) {
      const empty = document.createElement("p");
      empty.className = "task-empty-state";
      empty.textContent = "ప్రస్తుతం ఈ విభాగంలో పనులు లేవు • No tasks found.";
      taskListEl.appendChild(empty);
    } else {
      tasksState.forEach(function (task) {
        taskListEl.appendChild(buildTaskRow(task));
      });
    }
    updateCounters();
  }

  async function fetchFilteredTasks() {
    const params = new URLSearchParams();
    if (filterMemberEl && filterMemberEl.value !== "all") {
      params.set("assigned_to", filterMemberEl.value);
    }
    if (filterStatusEl && filterStatusEl.value !== "all") {
      params.set("status", filterStatusEl.value);
    }
    if (filterTypeEl && filterTypeEl.value !== "all") {
      params.set("task_type", filterTypeEl.value);
    }

    const query = params.toString();
    const url = "/api/tasks" + (query ? "?" + query : "");
    const res = await fetch(url, {
      headers: { Accept: "application/json" },
    });
    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.error || "Could not load tasks.");
    }
    tasksState = data.tasks || [];
    renderTasks();
  }

  [filterMemberEl, filterStatusEl, filterTypeEl].forEach(function (selectEl) {
    if (!selectEl) return;
    selectEl.addEventListener("change", function () {
      fetchFilteredTasks().catch(function (err) {
        showToast(err.message);
      });
    });
  });

  // Create task via async fetch
  if (createForm) {
    createForm.addEventListener("submit", async function (event) {
      event.preventDefault();
      if (createErrorEl) {
        createErrorEl.hidden = true;
        createErrorEl.textContent = "";
      }

      const formData = new FormData(createForm);
      const payload = {
        title: (formData.get("title") || "").toString().trim(),
        description: (formData.get("description") || "").toString().trim(),
        assigned_to: formData.get("assigned_to") || null,
        created_by:
          (activeProfileSelect && activeProfileSelect.value) ||
          formData.get("created_by") ||
          null,
        task_type: formData.get("task_type") || "shared",
        priority: formData.get("priority") || "medium",
        due_date: formData.get("due_date") || null,
      };

      if (!payload.title) {
        if (createErrorEl) {
          createErrorEl.textContent = "దయచేసి పని పేరు రాయండి • Task title is required.";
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
          body: JSON.stringify(payload),
        });
        const data = await res.json();
        if (!res.ok) {
          throw new Error(data.error || "Could not create task.");
        }

        createForm.reset();
        syncActiveProfile();
        if (quickAddForm) {
          quickAddForm.setAttribute("hidden", "");
        }
        await fetchFilteredTasks();
        showToast("కొత్త పని చేర్చబడింది • Task added.");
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
    document.getElementById("editTaskDescription").value = task.description || "";
    document.getElementById("editTaskAssignee").value = task.assigned_to ? String(task.assigned_to) : "";
    document.getElementById("editTaskType").value = task.task_type || "shared";
    document.getElementById("editTaskPriority").value = task.priority || "medium";
    document.getElementById("editTaskDueDate").value = task.due_date || "";
    document.getElementById("editTaskStatus").value = task.status || "pending";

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
      const payload = {
        title: document.getElementById("editTaskTitle").value.trim(),
        description: document.getElementById("editTaskDescription").value.trim(),
        assigned_to: document.getElementById("editTaskAssignee").value || null,
        task_type: document.getElementById("editTaskType").value,
        priority: document.getElementById("editTaskPriority").value,
        due_date: document.getElementById("editTaskDueDate").value || null,
        status: document.getElementById("editTaskStatus").value,
      };

      if (!payload.title) {
        if (editErrorEl) {
          editErrorEl.textContent = "పని పేరు ఖాళీగా ఉండకూడదు • Title cannot be empty.";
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
          body: JSON.stringify(payload),
        });
        const data = await res.json();
        if (!res.ok) {
          throw new Error(data.error || "Failed to update task.");
        }
        closeEditModal();
        await fetchFilteredTasks();
        showToast("మార్పులు సేవ్ చేయబడ్డాయి • Task updated.");
      } catch (err) {
        if (editErrorEl) {
          editErrorEl.textContent = err.message;
          editErrorEl.hidden = false;
        }
      }
    });
  }

  // Event delegation for toggle, edit, and delete inside task list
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
          throw new Error(data.error || "Could not update status.");
        }
        await fetchFilteredTasks();
      } catch (err) {
        checkbox.checked = !checkbox.checked;
        showToast(err.message);
      }
    });

    taskListEl.addEventListener("click", async function (event) {
      const editBtn = event.target.closest(".js-task-edit");
      if (editBtn) {
        const taskId = Number(editBtn.dataset.taskId);
        const task = tasksState.find(function (item) {
          return item.id === taskId;
        });
        if (task) openEditModal(task);
        return;
      }

      const deleteBtn = event.target.closest(".js-task-delete");
      if (deleteBtn) {
        const taskId = deleteBtn.dataset.taskId;
        try {
          const res = await fetch("/tasks/" + taskId, {
            method: "DELETE",
            headers: { Accept: "application/json" },
          });
          const data = await res.json();
          if (!res.ok) {
            throw new Error(data.error || "Could not delete task.");
          }
          await fetchFilteredTasks();
          showToast("పని తొలగించబడింది • Task removed.");
        } catch (err) {
          showToast(err.message);
        }
      }
    });
  }

  updateCounters();
})();
