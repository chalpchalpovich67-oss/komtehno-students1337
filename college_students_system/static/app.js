"use strict";

const state = {
  students: [],
  groups: [],
  statuses: [],
};

const els = {
  searchInput: document.getElementById("searchInput"),
  filterGroup: document.getElementById("filterGroup"),
  filterStatus: document.getElementById("filterStatus"),
  sortBy: document.getElementById("sortBy"),
  studentsTableBody: document.getElementById("studentsTableBody"),
  studentsCount: document.getElementById("studentsCount"),
  groupsGrid: document.getElementById("groupsGrid"),
  statTotalStudents: document.getElementById("statTotalStudents"),
  statTotalGroups: document.getElementById("statTotalGroups"),
  statActive: document.getElementById("statActive"),
  statOther: document.getElementById("statOther"),
  toast: document.getElementById("toast"),
};

function showToast(message) {
  els.toast.textContent = message;
  els.toast.classList.remove("hidden");
  setTimeout(() => els.toast.classList.add("hidden"), 2800);
}

function openModal(id) {
  document.getElementById(id).classList.remove("hidden");
}

function closeModal(id) {
  document.getElementById(id).classList.add("hidden");
}

function showError(boxId, message) {
  const box = document.getElementById(boxId);
  if (!message) {
    box.classList.add("hidden");
    box.textContent = "";
    return;
  }
  box.textContent = message;
  box.classList.remove("hidden");
}

async function apiRequest(url, options = {}) {
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.error || "Ошибка запроса к серверу");
  }
  return data;
}

function statusBadgeClass(status) {
  if (status === "активный") return "badge-active";
  if (status === "академический отпуск") return "badge-leave";
  if (status === "выпускник") return "badge-grad";
  return "badge-expelled";
}

function escapeHtml(text) {
  return String(text ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

async function loadAll() {
  const params = new URLSearchParams({
    query: els.searchInput.value.trim(),
    group: els.filterGroup.value,
    status: els.filterStatus.value,
    sort_by: els.sortBy.value,
  });

  const [studentsRes, groupsRes, statsRes] = await Promise.all([
    apiRequest(`/api/students?${params.toString()}`),
    apiRequest("/api/groups"),
    apiRequest("/api/stats"),
  ]);

  state.students = studentsRes.students;
  state.statuses = studentsRes.statuses;
  state.groups = groupsRes.groups;

  renderSelectOptions();
  renderStats(statsRes);
  renderStudents();
  renderGroups();
}

function renderSelectOptions() {
  const prevGroupFilter = els.filterGroup.value;
  const prevStatusFilter = els.filterStatus.value;

  els.filterGroup.innerHTML = '<option value="">Все группы</option>';
  document.getElementById("sGroup").innerHTML = "";
  document.getElementById("targetGroupSelect").innerHTML = "";

  for (const g of state.groups) {
    const label = `${g.name} (${g.current_count}/${g.max_students})`;
    els.filterGroup.insertAdjacentHTML(
      "beforeend",
      `<option value="${escapeHtml(g.name)}">${escapeHtml(g.name)}</option>`
    );
    document
      .getElementById("sGroup")
      .insertAdjacentHTML(
        "beforeend",
        `<option value="${escapeHtml(g.name)}">${escapeHtml(label)}</option>`
      );
    document
      .getElementById("targetGroupSelect")
      .insertAdjacentHTML(
        "beforeend",
        `<option value="${escapeHtml(g.name)}">${escapeHtml(label)}</option>`
      );
  }
  els.filterGroup.value = prevGroupFilter;

  els.filterStatus.innerHTML = '<option value="">Все статусы</option>';
  const sStatus = document.getElementById("sStatus");
  sStatus.innerHTML = "";
  for (const st of state.statuses) {
    els.filterStatus.insertAdjacentHTML(
      "beforeend",
      `<option value="${escapeHtml(st)}">${escapeHtml(st)}</option>`
    );
    sStatus.insertAdjacentHTML(
      "beforeend",
      `<option value="${escapeHtml(st)}">${escapeHtml(st)}</option>`
    );
  }
  els.filterStatus.value = prevStatusFilter;
}

function renderBarList(containerId, entries, total) {
  const box = document.getElementById(containerId);
  if (!box) return;
  const maxVal = Math.max(1, total);
  box.innerHTML = entries
    .map(([label, count]) => {
      const pct = Math.round((count / maxVal) * 100);
      return `
        <div>
          <div style="display:flex;justify-content:space-between;font-size:12.5px;margin-bottom:4px;">
            <span>${escapeHtml(label)}</span>
            <strong>${count} (${pct}%)</strong>
          </div>
          <div class="progress-bar" style="margin-bottom:0;">
            <div class="progress-fill" style="width:${pct}%"></div>
          </div>
        </div>
      `;
    })
    .join("");
}

function renderStats(stats) {
  els.statTotalStudents.textContent = stats.total_students;
  els.statTotalGroups.textContent = stats.total_groups;
  els.statActive.textContent = stats.by_status["активный"] || 0;
  const other =
    (stats.by_status["академический отпуск"] || 0) +
    (stats.by_status["выпускник"] || 0);
  els.statOther.textContent = other;

  const courseEntries = Object.entries(stats.by_course || {}).map(([c, n]) => [`${c} курс`, n]);
  const statusEntries = Object.entries(stats.by_status || {});
  renderBarList("courseBars", courseEntries, stats.total_students);
  renderBarList("statusBars", statusEntries, stats.total_students);
}

function renderStudents() {
  els.studentsCount.textContent = state.students.length;
  if (!state.students.length) {
    els.studentsTableBody.innerHTML =
      '<tr><td colspan="9" style="text-align:center;color:#64748b;">Записи не найдены</td></tr>';
    return;
  }

  els.studentsTableBody.innerHTML = state.students
    .map((s) => {
      const contacts = [s.phone, s.email].filter(Boolean).join("<br>") || "—";
      return `
        <tr>
          <td><strong>#${s.id}</strong></td>
          <td><strong>${escapeHtml(s.full_name)}</strong></td>
          <td>${s.birth_year}</td>
          <td>${escapeHtml(s.group_name)}</td>
          <td>${s.course}</td>
          <td>${escapeHtml(s.specialty)}</td>
          <td><span class="badge ${statusBadgeClass(s.status)}">${escapeHtml(s.status)}</span></td>
          <td>${contacts}</td>
          <td class="actions-cell">
            <button class="btn btn-ghost btn-sm" onclick="openEditModal(${s.id})">Изменить</button>
            <button class="btn btn-ghost btn-sm" onclick="openTransferModal(${s.id})">Перевести</button>
            <button class="btn btn-danger btn-sm" onclick="deleteStudent(${s.id})">Удалить</button>
          </td>
        </tr>
      `;
    })
    .join("");
}

function renderGroups() {
  if (!state.groups.length) {
    els.groupsGrid.innerHTML = "<p>Групп пока нет.</p>";
    return;
  }

  els.groupsGrid.innerHTML = state.groups
    .map((g) => {
      const pct = Math.min(100, Math.round((g.current_count / g.max_students) * 100));
      const safeName = escapeHtml(g.name);
      return `
        <div class="group-card">
          <div>
            <h3>${safeName} (${g.course} курс)</h3>
            <div class="group-meta">
              ${escapeHtml(g.specialty)}<br>
              Куратор: ${escapeHtml(g.curator)}<br>
              Заполненность: <strong>${g.current_count} / ${g.max_students}</strong>
            </div>
            <div class="progress-bar">
              <div class="progress-fill" style="width:${pct}%"></div>
            </div>
          </div>
          <div class="group-actions">
            <button class="btn btn-ghost btn-sm" data-action="view" data-group="${safeName}">Состав</button>
            <button class="btn btn-ghost btn-sm" data-action="edit" data-group="${safeName}">Изменить</button>
            <button class="btn btn-danger btn-sm" data-action="delete" data-group="${safeName}">Удалить</button>
          </div>
        </div>
      `;
    })
    .join("");

  els.groupsGrid.querySelectorAll("[data-action]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const action = btn.dataset.action;
      const groupName = btn.dataset.group;
      if (action === "view") openGroupRoster(groupName);
      if (action === "edit") openEditGroupModal(groupName);
      if (action === "delete") deleteGroup(groupName);
    });
  });
}

function openGroupRoster(groupName) {
  els.filterGroup.value = groupName;
  if (typeof window.switchTab === "function") {
    window.switchTab("tab-students");
  }
  loadAll();
}

function openCreateGroupModal() {
  document.getElementById("groupModalTitle").textContent = "Новая учебная группа";
  document.getElementById("editingGroupName").value = "";
  document.getElementById("groupForm").reset();
  document.getElementById("gName").disabled = false;
  document.getElementById("gCourse").value = "2";
  document.getElementById("gMax").value = "25";
  showError("groupFormError", "");
  openModal("groupModal");
}

function openEditGroupModal(groupName) {
  const g = state.groups.find((item) => item.name === groupName);
  if (!g) return;
  document.getElementById("groupModalTitle").textContent = `Редактирование ${g.name}`;
  document.getElementById("editingGroupName").value = g.name;
  document.getElementById("gName").value = g.name;
  document.getElementById("gName").disabled = false;
  document.getElementById("gCourse").value = g.course;
  document.getElementById("gSpecialty").value = g.specialty;
  document.getElementById("gCurator").value = g.curator;
  document.getElementById("gMax").value = g.max_students;
  showError("groupFormError", "");
  openModal("groupModal");
}

async function deleteGroup(groupName) {
  if (!confirm(`Удалить учебную группу «${groupName}»?`)) return;
  try {
    await apiRequest(`/api/groups/${encodeURIComponent(groupName)}`, { method: "DELETE" });
    showToast(`Группа «${groupName}» удалена`);
    if (els.filterGroup.value === groupName) {
      els.filterGroup.value = "";
    }
    await loadAll();
  } catch (err) {
    alert(err.message);
  }
}

function openCreateModal() {
  document.getElementById("studentModalTitle").textContent = "Добавить студента";
  document.getElementById("studentId").value = "";
  document.getElementById("studentForm").reset();
  document.getElementById("sBirthYear").value = "2008";
  document.getElementById("groupSelectWrap").classList.remove("hidden");
  showError("studentFormError", "");
  openModal("studentModal");
}

window.openEditModal = function (id) {
  const s = state.students.find((item) => item.id === id);
  if (!s) return;
  document.getElementById("studentModalTitle").textContent = `Редактирование #${s.id}`;
  document.getElementById("studentId").value = String(s.id);
  document.getElementById("sFullName").value = s.full_name;
  document.getElementById("sBirthYear").value = s.birth_year;
  document.getElementById("sStatus").value = s.status;
  document.getElementById("sPhone").value = s.phone || "";
  document.getElementById("sEmail").value = s.email || "";
  document.getElementById("groupSelectWrap").classList.add("hidden");
  showError("studentFormError", "");
  openModal("studentModal");
};

window.openTransferModal = function (id) {
  const s = state.students.find((item) => item.id === id);
  if (!s) return;
  document.getElementById("transferStudentId").value = String(s.id);
  document.getElementById("transferStudentInfo").textContent =
    `${s.full_name} (текущая группа: ${s.group_name})`;
  showError("transferFormError", "");
  openModal("transferModal");
};

window.deleteStudent = async function (id) {
  const s = state.students.find((item) => item.id === id);
  if (!s || !confirm(`Удалить студента «${s.full_name}»?`)) return;
  try {
    await apiRequest(`/api/students/${id}`, { method: "DELETE" });
    showToast("Студент удалён");
    await loadAll();
  } catch (err) {
    alert(err.message);
  }
};

document.getElementById("studentForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  showError("studentFormError", "");
  const id = document.getElementById("studentId").value;
  const payload = {
    full_name: document.getElementById("sFullName").value,
    birth_year: Number(document.getElementById("sBirthYear").value),
    status: document.getElementById("sStatus").value,
    phone: document.getElementById("sPhone").value,
    email: document.getElementById("sEmail").value,
  };

  try {
    if (id) {
      await apiRequest(`/api/students/${id}`, {
        method: "PUT",
        body: JSON.stringify(payload),
      });
      showToast("Данные студента обновлены");
    } else {
      payload.group_name = document.getElementById("sGroup").value;
      await apiRequest("/api/students", {
        method: "POST",
        body: JSON.stringify(payload),
      });
      showToast("Студент добавлен");
    }
    closeModal("studentModal");
    await loadAll();
  } catch (err) {
    showError("studentFormError", err.message);
  }
});

document.getElementById("transferForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  showError("transferFormError", "");
  const id = document.getElementById("transferStudentId").value;
  const target_group = document.getElementById("targetGroupSelect").value;
  try {
    await apiRequest(`/api/students/${id}/transfer`, {
      method: "POST",
      body: JSON.stringify({ target_group }),
    });
    closeModal("transferModal");
    showToast("Студент переведён в новую группу");
    await loadAll();
  } catch (err) {
    showError("transferFormError", err.message);
  }
});

document.getElementById("groupForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  showError("groupFormError", "");
  const editingName = document.getElementById("editingGroupName").value;
  const payload = {
    name: document.getElementById("gName").value,
    course: Number(document.getElementById("gCourse").value),
    specialty: document.getElementById("gSpecialty").value,
    curator: document.getElementById("gCurator").value,
    max_students: Number(document.getElementById("gMax").value),
  };
  try {
    if (editingName) {
      await apiRequest(`/api/groups/${encodeURIComponent(editingName)}`, {
        method: "PUT",
        body: JSON.stringify(payload),
      });
      showToast(`Группа «${editingName}» обновлена`);
    } else {
      payload.name = document.getElementById("gName").value;
      await apiRequest("/api/groups", {
        method: "POST",
        body: JSON.stringify(payload),
      });
      showToast("Учебная группа создана");
    }
    closeModal("groupModal");
    document.getElementById("groupForm").reset();
    await loadAll();
  } catch (err) {
    showError("groupFormError", err.message);
  }
});

document.getElementById("btnAddStudent").addEventListener("click", openCreateModal);
document.getElementById("btnAddGroup").addEventListener("click", openCreateGroupModal);

document.getElementById("btnResetFilters").addEventListener("click", () => {
  els.searchInput.value = "";
  els.filterGroup.value = "";
  els.filterStatus.value = "";
  els.sortBy.value = "id";
  loadAll();
});

document.querySelectorAll("[data-close]").forEach((btn) => {
  btn.addEventListener("click", () => closeModal(btn.dataset.close));
});

[els.searchInput, els.filterGroup, els.filterStatus, els.sortBy].forEach((ctrl) => {
  ctrl.addEventListener("input", loadAll);
  ctrl.addEventListener("change", loadAll);
});

loadAll().catch((err) => alert("Ошибка загрузки данных: " + err.message));
