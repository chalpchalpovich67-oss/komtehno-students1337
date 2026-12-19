"use strict";

const state = {
  students: [],
  groups: [],
  statuses: [],
  subjects: [],
  attendanceRecords: [],
  gradeRecords: [],
  gradeTypes: [],
  activeModule: "1",
  maxPerModule: 10,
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
  attSubject: document.getElementById("attSubject"),
  attGroup: document.getElementById("attGroup"),
  attDate: document.getElementById("attDate"),
  attBannerSubject: document.getElementById("attBannerSubject"),
  attBannerTeacher: document.getElementById("attBannerTeacher"),
  attSummaryBadges: document.getElementById("attSummaryBadges"),
  attendanceTableBody: document.getElementById("attendanceTableBody"),
  subjectsGrid: document.getElementById("subjectsGrid"),
  gradeSubject: document.getElementById("gradeSubject"),
  gradeGroup: document.getElementById("gradeGroup"),
  gradeBannerSubject: document.getElementById("gradeBannerSubject"),
  gradeBannerTeacher: document.getElementById("gradeBannerTeacher"),
  gradeSummaryBadges: document.getElementById("gradeSummaryBadges"),
  gradesTableHead: document.getElementById("gradesTableHead"),
  gradesTableBody: document.getElementById("gradesTableBody"),
  gradeSubjectsGrid: document.getElementById("gradeSubjectsGrid"),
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

  const [studentsRes, groupsRes, statsRes, subjectsRes] = await Promise.all([
    apiRequest(`/api/students?${params.toString()}`),
    apiRequest("/api/groups"),
    apiRequest("/api/stats"),
    apiRequest("/api/subjects"),
  ]);

  state.students = studentsRes.students;
  state.statuses = studentsRes.statuses;
  state.groups = groupsRes.groups;
  state.subjects = subjectsRes.subjects || [];

  renderSelectOptions();
  renderStats(statsRes);
  renderStudents();
  renderGroups();
  renderSubjectsControls();
  renderGradeControls();
  await Promise.all([loadAttendance(), loadGrades()]);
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


function todayIso() {
  const now = new Date();
  const y = now.getFullYear();
  const m = String(now.getMonth() + 1).padStart(2, "0");
  const d = String(now.getDate()).padStart(2, "0");
  return `${y}-${m}-${d}`;
}

function renderSubjectsControls() {
  if (!els.attSubject || !els.attGroup || !els.attDate) return;
  if (!els.attDate.value) {
    els.attDate.value = todayIso();
  }

  const prevSubj = els.attSubject.value;
  els.attSubject.innerHTML = state.subjects
    .map(
      (s) =>
        `<option value="${escapeHtml(s.name)}">${escapeHtml(s.name)} — ${escapeHtml(s.teacher)}</option>`
    )
    .join("");
  if (prevSubj && state.subjects.some((s) => s.name === prevSubj)) {
    els.attSubject.value = prevSubj;
  }

  const prevGrp = els.attGroup.value;
  els.attGroup.innerHTML = state.groups
    .map((g) => `<option value="${escapeHtml(g.name)}">${escapeHtml(g.name)}</option>`)
    .join("");
  if (prevGrp && state.groups.some((g) => g.name === prevGrp)) {
    els.attGroup.value = prevGrp;
  }

  const selectedSubj = els.attSubject.value;
  els.subjectsGrid.innerHTML = state.subjects
    .map(
      (s) => `
        <div class="subject-card ${s.name === selectedSubj ? "selected" : ""}" data-subject="${escapeHtml(s.name)}">
          <h4>${escapeHtml(s.name)}</h4>
          <p>${escapeHtml(s.teacher)}</p>
        </div>
      `
    )
    .join("");

  els.subjectsGrid.querySelectorAll(".subject-card").forEach((card) => {
    card.addEventListener("click", () => {
      els.attSubject.value = card.dataset.subject;
      renderSubjectsControls();
      loadAttendance();
    });
  });
}

async function loadAttendance() {
  if (!els.attSubject || !els.attGroup || !els.attDate) return;
  const subjectName = els.attSubject.value;
  const groupName = els.attGroup.value;
  const dateVal = els.attDate.value || todayIso();

  const subjObj = state.subjects.find((s) => s.name === subjectName);
  els.attBannerSubject.textContent = subjObj ? subjObj.name : "Выберите предмет";
  els.attBannerTeacher.textContent = subjObj
    ? `Преподаватель: ${subjObj.teacher}`
    : "Преподаватель: —";

  if (!subjectName || !groupName) {
    els.attendanceTableBody.innerHTML =
      '<tr><td colspan="5" style="text-align:center;color:#64748b;">Нет групп или предметов</td></tr>';
    els.attSummaryBadges.innerHTML = "";
    return;
  }

  const params = new URLSearchParams({
    group: groupName,
    subject: subjectName,
    date: dateVal,
  });
  const res = await apiRequest(`/api/attendance?${params.toString()}`);
  state.attendanceRecords = res.records || [];
  renderAttendanceTable();
}

function attBtnClass(current, target) {
  if (current !== target) return "att-btn";
  if (target === "присутствовал") return "att-btn active-present";
  if (target === "отсутствовал") return "att-btn active-absent";
  if (target === "опоздал") return "att-btn active-late";
  return "att-btn active-excused";
}

function renderAttendanceTable() {
  const rows = state.attendanceRecords;
  const counts = { "присутствовал": 0, "отсутствовал": 0, "опоздал": 0, "уважительная": 0 };
  for (const r of rows) {
    if (r.status && r.status in counts) counts[r.status]++;
  }
  els.attSummaryBadges.innerHTML = `
    <span class="badge badge-active">Был: ${counts["присутствовал"]}</span>
    <span class="badge badge-expelled">Н: ${counts["отсутствовал"]}</span>
    <span class="badge badge-leave">Опоздал: ${counts["опоздал"]}</span>
    <span class="badge badge-grad">Уваж.: ${counts["уважительная"]}</span>
  `;

  if (!rows.length) {
    els.attendanceTableBody.innerHTML =
      '<tr><td colspan="5" style="text-align:center;color:#64748b;">В этой группе пока нет студентов</td></tr>';
    return;
  }

  els.attendanceTableBody.innerHTML = rows
    .map(
      (r) => `
        <tr>
          <td><strong>#${r.student_id}</strong></td>
          <td><strong>${escapeHtml(r.full_name)}</strong></td>
          <td>${escapeHtml(r.group_name)}</td>
          <td>
            <div class="att-group">
              <button class="${attBtnClass(r.status, "присутствовал")}" data-att-id="${r.student_id}" data-att-status="присутствовал">Был</button>
              <button class="${attBtnClass(r.status, "отсутствовал")}" data-att-id="${r.student_id}" data-att-status="отсутствовал">Н</button>
              <button class="${attBtnClass(r.status, "опоздал")}" data-att-id="${r.student_id}" data-att-status="опоздал">Оп</button>
              <button class="${attBtnClass(r.status, "уважительная")}" data-att-id="${r.student_id}" data-att-status="уважительная">Ув</button>
            </div>
          </td>
          <td>
            <div style="display:flex;align-items:center;gap:8px;">
              <div class="progress-bar" style="width:90px;margin:0;">
                <div class="progress-fill" style="width:${r.attendance_rate}%"></div>
              </div>
              <strong style="font-size:12.5px;">${r.attendance_rate}%</strong>
            </div>
          </td>
        </tr>
      `
    )
    .join("");

  els.attendanceTableBody.querySelectorAll("[data-att-id]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const student_id = Number(btn.dataset.attId);
      const status = btn.dataset.attStatus;
      try {
        await apiRequest("/api/attendance", {
          method: "POST",
          body: JSON.stringify({
            student_id,
            subject_name: els.attSubject.value,
            date: els.attDate.value || todayIso(),
            status,
          }),
        });
        await loadAttendance();
      } catch (err) {
        alert(err.message);
      }
    });
  });
}

if (els.attSubject) {
  [els.attSubject, els.attGroup, els.attDate].forEach((ctrl) => {
    ctrl.addEventListener("change", () => {
      renderSubjectsControls();
      loadAttendance();
    });
  });
}

const btnMarkAllPresent = document.getElementById("btnMarkAllPresent");
if (btnMarkAllPresent) {
  btnMarkAllPresent.addEventListener("click", async () => {
    if (!state.attendanceRecords.length) return;
    try {
      await apiRequest("/api/attendance/bulk", {
        method: "POST",
        body: JSON.stringify({
          subject_name: els.attSubject.value,
          date: els.attDate.value || todayIso(),
          records: state.attendanceRecords.map((r) => ({
            student_id: r.student_id,
            status: "присутствовал",
          })),
        }),
      });
      showToast("Вся группа отмечена: присутствовал");
      await loadAttendance();
    } catch (err) {
      alert(err.message);
    }
  });
}


function renderGradeControls() {
  if (!els.gradeSubject || !els.gradeGroup) return;

  const prevSubj = els.gradeSubject.value;
  els.gradeSubject.innerHTML = state.subjects
    .map(
      (s) =>
        `<option value="${escapeHtml(s.name)}">${escapeHtml(s.name)} — ${escapeHtml(s.teacher)}</option>`
    )
    .join("");
  if (prevSubj && state.subjects.some((s) => s.name === prevSubj)) {
    els.gradeSubject.value = prevSubj;
  }

  const prevGrp = els.gradeGroup.value;
  els.gradeGroup.innerHTML = state.groups
    .map((g) => `<option value="${escapeHtml(g.name)}">${escapeHtml(g.name)}</option>`)
    .join("");
  if (prevGrp && state.groups.some((g) => g.name === prevGrp)) {
    els.gradeGroup.value = prevGrp;
  }

  const selectedSubj = els.gradeSubject.value;
  if (els.gradeSubjectsGrid) {
    els.gradeSubjectsGrid.innerHTML = state.subjects
      .map(
        (s) => `
          <div class="subject-card ${s.name === selectedSubj ? "selected" : ""}" data-grade-subject="${escapeHtml(s.name)}">
            <h4>${escapeHtml(s.name)}</h4>
            <p>${escapeHtml(s.teacher)}</p>
          </div>
        `
      )
      .join("");

    els.gradeSubjectsGrid.querySelectorAll("[data-grade-subject]").forEach((card) => {
      card.addEventListener("click", () => {
        els.gradeSubject.value = card.dataset.gradeSubject;
        renderGradeControls();
        loadGrades();
      });
    });
  }
}

async function loadGrades() {
  if (!els.gradeSubject || !els.gradeGroup) return;
  const subjectName = els.gradeSubject.value;
  const groupName = els.gradeGroup.value;

  const subjObj = state.subjects.find((s) => s.name === subjectName);
  els.gradeBannerSubject.textContent = subjObj ? subjObj.name : "Выберите предмет";
  els.gradeBannerTeacher.textContent = subjObj
    ? `Преподаватель: ${subjObj.teacher}`
    : "Преподаватель: —";

  if (!subjectName || !groupName) {
    els.gradesTableBody.innerHTML =
      '<tr><td colspan="6" style="text-align:center;color:#64748b;">Нет групп или предметов</td></tr>';
    els.gradeSummaryBadges.innerHTML = "";
    return;
  }

  const params = new URLSearchParams({
    group: groupName,
    subject: subjectName,
  });
  if (state.activeModule === "1" || state.activeModule === "2") {
    params.set("module", state.activeModule);
  }
  const res = await apiRequest(`/api/grades?${params.toString()}`);
  state.gradeRecords = res.records || [];
  state.gradeTypes = res.grade_types || ["текущая", "лабораторная", "контрольная", "модуль", "экзамен"];
  state.maxPerModule = res.max_per_module || 10;
  renderGradesTable();
}

function renderGradesTable() {
  const rows = state.gradeRecords;
  const isSummary = state.activeModule === "summary";

  if (isSummary) {
    els.gradesTableHead.innerHTML = `
      <tr>
        <th>ID</th>
        <th>ФИО</th>
        <th>Группа</th>
        <th>Модуль 1</th>
        <th>Модуль 2</th>
        <th>Средний балл</th>
        <th>Итог</th>
      </tr>
    `;
    const finals = rows.map((r) => r.final_avg).filter((v) => v !== null);
    const groupFinalAvg = finals.length
      ? (finals.reduce((a, b) => a + b, 0) / finals.length).toFixed(2)
      : "—";
    els.gradeSummaryBadges.innerHTML = `
      <span class="badge badge-active">Студентов: ${rows.length}</span>
      <span class="badge badge-grad">Итоговый балл группы: ${groupFinalAvg}</span>
    `;
    if (!rows.length) {
      els.gradesTableBody.innerHTML =
        '<tr><td colspan="7" style="text-align:center;color:#64748b;">В этой группе пока нет студентов</td></tr>';
      return;
    }
    els.gradesTableBody.innerHTML = rows
      .map((r) => {
        const m1 = r.module_1_avg !== null ? `<strong>${r.module_1_avg.toFixed(2)}</strong>` : '<span style="color:#9ca3af;">—</span>';
        const m2 = r.module_2_avg !== null ? `<strong>${r.module_2_avg.toFixed(2)}</strong>` : '<span style="color:#9ca3af;">—</span>';
        const favg = r.final_avg !== null ? `<strong>${r.final_avg.toFixed(2)}</strong>` : "—";
        const fchip = r.final_grade !== null
          ? `<span class="grade-chip grade-${r.final_grade}">${r.final_grade}</span>`
          : '<span style="color:#9ca3af;font-size:12.5px;">Нет данных</span>';
        return `
          <tr>
            <td><strong>#${r.student_id}</strong></td>
            <td><strong>${escapeHtml(r.full_name)}</strong></td>
            <td>${escapeHtml(r.group_name)}</td>
            <td>${m1}</td>
            <td>${m2}</td>
            <td>${favg}</td>
            <td>${fchip}</td>
          </tr>
        `;
      })
      .join("");
    return;
  }

  const modLabel = `Модуль ${state.activeModule}`;
  els.gradesTableHead.innerHTML = `
    <tr>
      <th>ID</th>
      <th>ФИО</th>
      <th>Группа</th>
      <th>Оценки (${modLabel})</th>
      <th>Средний балл</th>
      <th>Быстро в ${modLabel}</th>
    </tr>
  `;
  const allGrades = rows.flatMap((r) => r.grades.map((g) => g.grade));
  const groupAvg = allGrades.length
    ? (allGrades.reduce((a, b) => a + b, 0) / allGrades.length).toFixed(2)
    : "—";

  els.gradeSummaryBadges.innerHTML = `
    <span class="badge badge-active">${modLabel} • Оценок: ${allGrades.length} (лимит ${state.maxPerModule}/студ.)</span>
    <span class="badge badge-grad">Средний балл: ${groupAvg}</span>
  `;

  if (!rows.length) {
    els.gradesTableBody.innerHTML =
      '<tr><td colspan="6" style="text-align:center;color:#64748b;">В этой группе пока нет студентов</td></tr>';
    return;
  }

  els.gradesTableBody.innerHTML = rows
    .map((r) => {
      const chips = r.grades.length
        ? r.grades
            .map((g) => {
              const tip = `${g.date} • Модуль ${g.module} • ${g.grade_type}${g.comment ? " • " + g.comment : ""}`;
              return `<span class="grade-chip grade-${g.grade}" data-edit-grade="${g.id}" title="${escapeHtml(tip)} (нажми, чтобы изменить)">${g.grade}<button type="button" data-del-grade="${g.id}" title="Удалить оценку">&times;</button></span>`;
            })
            .join("")
        : '<span style="color:#9ca3af;font-size:12.5px;">Нет оценок</span>';

      const limit = r.max_per_module || state.maxPerModule;
      const isFull = r.count >= limit;
      const counterColor = isFull ? "#b91c1c" : "#6b7280";
      const counterTag = `<span style="font-size:11.5px;font-weight:600;color:${counterColor};margin-left:4px;">${r.count}/${limit}</span>`;
      const avgText = r.average !== null ? `<strong>${r.average.toFixed(2)}</strong>` : "—";
      const quickBtns = isFull
        ? `<span class="badge badge-expelled" title="Достигнут лимит ${limit} оценок в модуле">Лимит ${limit}/${limit}</span>`
        : [5, 4, 3, 2]
            .map(
              (val) =>
                `<button type="button" class="quick-grade-btn" data-quick-sid="${r.student_id}" data-quick-val="${val}" title="Поставить ${val} в ${modLabel}">${val}</button>`
            )
            .join("");

      return `
        <tr>
          <td><strong>#${r.student_id}</strong></td>
          <td><strong>${escapeHtml(r.full_name)}</strong></td>
          <td>${escapeHtml(r.group_name)}</td>
          <td><div class="grade-chips">${chips}${counterTag}</div></td>
          <td>${avgText}</td>
          <td><div style="display:flex;gap:4px;align-items:center;">${quickBtns}</div></td>
        </tr>
      `;
    })
    .join("");

  els.gradesTableBody.querySelectorAll("[data-edit-grade]").forEach((chip) => {
    chip.addEventListener("click", (e) => {
      if (e.target.closest("[data-del-grade]")) return;
      openEditGradeModal(Number(chip.dataset.editGrade));
    });
  });

  els.gradesTableBody.querySelectorAll("[data-del-grade]").forEach((btn) => {
    btn.addEventListener("click", async (e) => {
      e.stopPropagation();
      const gid = Number(btn.dataset.delGrade);
      if (!confirm("Удалить эту оценку?")) return;
      try {
        await apiRequest(`/api/grades/${gid}`, { method: "DELETE" });
        showToast("Оценка удалена");
        await loadGrades();
      } catch (err) {
        alert(err.message);
      }
    });
  });

  els.gradesTableBody.querySelectorAll("[data-quick-sid]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const student_id = Number(btn.dataset.quickSid);
      const grade = Number(btn.dataset.quickVal);
      try {
        await apiRequest("/api/grades", {
          method: "POST",
          body: JSON.stringify({
            student_id,
            subject_name: els.gradeSubject.value,
            date: todayIso(),
            grade,
            grade_type: "текущая",
            comment: "",
            module: Number(state.activeModule) || 1,
          }),
        });
        showToast(`Оценка ${grade} (Модуль ${Number(state.activeModule) || 1})`);
        await loadGrades();
      } catch (err) {
        alert(err.message);
      }
    });
  });
}

function openGradeModal() {
  document.getElementById("gradeModalTitle").textContent = "Поставить оценку";
  document.getElementById("editingGradeId").value = "";
  document.getElementById("btnDeleteGradeInModal").classList.add("hidden");
  document.getElementById("grStudent").disabled = false;
  document.getElementById("grSubject").disabled = false;
  const grStudent = document.getElementById("grStudent");
  const grSubject = document.getElementById("grSubject");
  const grType = document.getElementById("grType");
  const grDate = document.getElementById("grDate");

  const rows = state.gradeRecords;
  grStudent.innerHTML = rows.length
    ? rows.map((r) => `<option value="${r.student_id}">${escapeHtml(r.full_name)} (${escapeHtml(r.group_name)})</option>`).join("")
    : state.students.map((s) => `<option value="${s.id}">${escapeHtml(s.full_name)} (${escapeHtml(s.group_name)})</option>`).join("");

  grSubject.innerHTML = state.subjects
    .map((s) => `<option value="${escapeHtml(s.name)}">${escapeHtml(s.name)}</option>`)
    .join("");
  if (els.gradeSubject && els.gradeSubject.value) {
    grSubject.value = els.gradeSubject.value;
  }

  const types = state.gradeTypes.length
    ? state.gradeTypes
    : ["текущая", "лабораторная", "контрольная", "модуль", "экзамен"];
  grType.innerHTML = types
    .map((t) => `<option value="${escapeHtml(t)}">${escapeHtml(t)}</option>`)
    .join("");

  document.getElementById("grModule").value =
    state.activeModule === "2" ? "2" : "1";
  grDate.value = todayIso();
  document.getElementById("grComment").value = "";
  showError("gradeFormError", "");
  openModal("gradeModal");
}

if (els.gradeSubject && els.gradeGroup) {
  [els.gradeSubject, els.gradeGroup].forEach((ctrl) => {
    ctrl.addEventListener("change", () => {
      renderGradeControls();
      loadGrades();
    });
  });
}

const btnAddGrade = document.getElementById("btnAddGrade");
if (btnAddGrade) {
  btnAddGrade.addEventListener("click", openGradeModal);
}

const gradeForm = document.getElementById("gradeForm");
if (gradeForm) {
  gradeForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    showError("gradeFormError", "");
    const editingGid = document.getElementById("editingGradeId").value;
    try {
      if (editingGid) {
        await apiRequest(`/api/grades/${editingGid}`, {
          method: "PUT",
          body: JSON.stringify({
            grade: Number(document.getElementById("grValue").value),
            grade_type: document.getElementById("grType").value,
            date: document.getElementById("grDate").value || todayIso(),
            comment: document.getElementById("grComment").value,
            module: Number(document.getElementById("grModule").value),
          }),
        });
        showToast("Оценка обновлена");
      } else {
        await apiRequest("/api/grades", {
          method: "POST",
          body: JSON.stringify({
            student_id: Number(document.getElementById("grStudent").value),
            subject_name: document.getElementById("grSubject").value,
            grade: Number(document.getElementById("grValue").value),
            grade_type: document.getElementById("grType").value,
            date: document.getElementById("grDate").value || todayIso(),
            comment: document.getElementById("grComment").value,
            module: Number(document.getElementById("grModule").value),
          }),
        });
        showToast("Оценка сохранена");
      }
      closeModal("gradeModal");
      await loadGrades();
    } catch (err) {
      showError("gradeFormError", err.message);
    }
  });
}


document.querySelectorAll("#moduleSwitch .seg-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    state.activeModule = btn.dataset.module;
    document.querySelectorAll("#moduleSwitch .seg-btn").forEach((b) => {
      b.classList.toggle("active", b === btn);
    });
    loadGrades();
  });
});


function openEditGradeModal(gradeId) {
  let foundGrade = null;
  let foundRow = null;
  for (const r of state.gradeRecords) {
    const g = r.grades.find((item) => item.id === gradeId);
    if (g) {
      foundGrade = g;
      foundRow = r;
      break;
    }
  }
  if (!foundGrade || !foundRow) return;

  openGradeModal();
  document.getElementById("gradeModalTitle").textContent = `Изменить оценку (#${foundGrade.id})`;
  document.getElementById("editingGradeId").value = String(foundGrade.id);
  document.getElementById("grStudent").value = String(foundRow.student_id);
  document.getElementById("grStudent").disabled = true;
  document.getElementById("grSubject").value = foundGrade.subject_name;
  document.getElementById("grSubject").disabled = true;
  document.getElementById("grModule").value = String(foundGrade.module);
  document.getElementById("grValue").value = String(foundGrade.grade);
  document.getElementById("grType").value = foundGrade.grade_type;
  document.getElementById("grDate").value = foundGrade.date;
  document.getElementById("grComment").value = foundGrade.comment || "";
  document.getElementById("btnDeleteGradeInModal").classList.remove("hidden");
}

const btnDeleteGradeInModal = document.getElementById("btnDeleteGradeInModal");
if (btnDeleteGradeInModal) {
  btnDeleteGradeInModal.addEventListener("click", async () => {
    const gid = Number(document.getElementById("editingGradeId").value);
    if (!gid || !confirm("Удалить эту оценку?")) return;
    try {
      await apiRequest(`/api/grades/${gid}`, { method: "DELETE" });
      closeModal("gradeModal");
      showToast("Оценка удалена");
      await loadGrades();
    } catch (err) {
      showError("gradeFormError", err.message);
    }
  });
}

loadAll().catch((err) => alert("Ошибка загрузки данных: " + err.message));
