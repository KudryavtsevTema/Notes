// === Глобальная обработка ошибок авторизации ===
function handleAuthError() {
  localStorage.removeItem("access_token"); // Удаляем истекший токен
  alert("Сессия истекла. Пожалуйста, войдите снова.");
  window.location.href = "/"; // Перенаправляем на страницу логина
}

// === Функция выхода ===
function logout() {
  localStorage.removeItem("access_token");
  alert("Вы вышли из системы.");
  window.location.href = "/";
}

// Функция для проверки ответа на ошибки авторизации
function checkAuthResponse(response) {
  if (response.status === 401) {
    handleAuthError();
    return false; // Сигнал, что нужно прервать выполнение
  }
  return true; // Продолжаем выполнение
}

// === Регистрация ===
async function register() {
  const username = document.getElementById("reg-username").value;
  const password = document.getElementById("reg-password").value;

  const response = await fetch("/user", {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify({ username, password })
  });

  const data = await response.json();

  if (response.ok) {
    alert("User created!");
  } else {
    alert("Registration failed: " + data.detail);
  }
}


// === Логин ===
async function login() {
  const username = document.getElementById("login-username").value;
  const password = document.getElementById("login-password").value;

  const formData = new URLSearchParams();
  formData.append("username", username);
  formData.append("password", password);

  try {
    const response = await fetch("/login", {
      method: "POST",
      headers: {
        "Content-Type": "application/x-www-form-urlencoded"
      },
      body: formData
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Login failed");
    }

    localStorage.setItem("access_token", data.access_token);
    alert("Login successful!");

    // например, перенаправим пользователя:
    window.location.href = "/static/welcome.html";
  } catch (err) {
    alert("Login failed: " + err.message);
  }
}


let selectedDate = null;
let saveTimeout = null;

function autoSaveHandler() {
  if (saveTimeout) clearTimeout(saveTimeout);
  saveTimeout = setTimeout(saveNote, 1000);
}

function setupAutoSave() {
  const editor = document.getElementById("note-editor");
  editor.removeEventListener("input", autoSaveHandler);
  editor.addEventListener("input", autoSaveHandler);
  console.log("AutoSave enabled");
}

async function saveNote() {
  if (!selectedDate) return;
  const noteContent = document.getElementById("note-editor").value;
  const response = await fetchWithAuth(`/notes/${selectedDate}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ note: noteContent })
  });
  if (!checkAuthResponse(response)) return;
  if (response.ok) {
    document.getElementById("save-status").innerText = "Saved!";
    console.log("Note saved");
  } else {
    console.error("Save failed:", await response.text());
  }
}

async function showNoteForDate(dateStr) {
  selectedDate = dateStr;
  document.getElementById("note-title").innerText = `Note for ${dateStr}`;
  document.getElementById("note-editor").value = "";
  document.getElementById("save-status").innerText = "";
  const response = await fetchWithAuth(`/notes/${dateStr}`);
  if (!checkAuthResponse(response)) return;
  if (response.ok) {
    const result = await response.json();
    document.getElementById("note-editor").value = result.note;
    setupAutoSave();
  } else {
    console.error("Load failed:", await response.text());
  }
}

async function loadNotes() {
  const notesPane = document.getElementById("notes-pane");
  notesPane.innerHTML = "";

  const today = new Date();
  for (let i = 0; i < 14; i++) {
    const date = new Date(today);
    date.setDate(today.getDate() - i);
    const dateStr = date.toISOString().slice(0, 10);

    const btn = document.createElement("button");
    btn.textContent = dateStr;
    btn.onclick = () => showNoteForDate(dateStr);
    notesPane.appendChild(btn);
  }

  showNoteForDate(today.toISOString().slice(0, 10));
}

async function loadWelcome() {
  const welcomeEl = document.getElementById("user-display");
  const response = await fetchWithAuth("/welcome");
  if (!checkAuthResponse(response)) return;
  const result = await response.json();
  if (response.ok) {
    welcomeEl.innerText = `Welcome, ${result.username}!`;
  } else {
    welcomeEl.innerText = "Failed to load user.";
  }
}

async function searchNotes() {
  const query = document.getElementById("search-query").value.trim();
  const token = localStorage.getItem("access_token");
  const resultsDiv = document.getElementById("search-results");
  resultsDiv.innerHTML = "";

  if (!query) {
    resultsDiv.innerText = "Введите поисковый запрос.";
    return;
  }

  const response = await fetchWithAuth(`/notes/search?query=${encodeURIComponent(query)}`);

  // Проверяем на ошибку авторизации
  if (!checkAuthResponse(response)) return;

  if (!response.ok) {
    resultsDiv.innerText = "Ошибка поиска.";
    return;
  }

  const results = await response.json();
  if (!results.length) {
    resultsDiv.innerText = "Ничего не найдено.";
    return;
  }

  // Выводим результаты
  resultsDiv.innerHTML = "<h3>Результаты поиска:</h3>";
  results.forEach(note => {
    const div = document.createElement("div");
    div.className = "search-result";
    div.innerHTML = `
      <b>${note.date}</b> (сходство: ${note.similarity})<br>
      <pre>${note.content}</pre>
      <hr>
    `;
    div.onclick = () => showNoteForDate(note.date);
    resultsDiv.appendChild(div);
  });
}

// Универсальная функция для запросов с автоматическим обновлением access_token
async function fetchWithAuth(url, options = {}, retry = true) {
  let token = localStorage.getItem("access_token");
  options.headers = options.headers || {};
  if (token) {
    options.headers["Authorization"] = `Bearer ${token}`;
  }
  let response = await fetch(url, options);
  if (response.status === 401 && retry) {
    // Пытаемся обновить access_token через /refresh
    const refreshResp = await fetch("/refresh", { method: "POST", credentials: "include" });
    if (refreshResp.ok) {
      const data = await refreshResp.json();
      if (data.access_token) {
        localStorage.setItem("access_token", data.access_token);
        // Повторяем исходный запрос с новым токеном
        options.headers["Authorization"] = `Bearer ${data.access_token}`;
        response = await fetch(url, options);
      }
    } else {
      handleAuthError();
      return response;
    }
  }
  return response;
}

if (window.location.pathname.endsWith("welcome.html")) {
  document.addEventListener("DOMContentLoaded", () => {
    // Проверяем, есть ли токен при загрузке страницы
    const token = localStorage.getItem("access_token");
    if (!token) {
      alert("Пожалуйста, войдите в систему.");
      window.location.href = "/";
      return;
    }
    
    loadWelcome();
    loadNotes();
  });
}
