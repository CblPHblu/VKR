const form = document.getElementById("generate-form");
const promptField = document.getElementById("prompt");
const providerField = document.getElementById("provider");
const submitButton = document.getElementById("submit-button");
const clearButton = document.getElementById("clear-button");
const formMessage = document.getElementById("form-message");
const statusBadge = document.getElementById("status-badge");
const originalText = document.getElementById("original-text");
const filteredText = document.getElementById("filtered-text");
const resultCategory = document.getElementById("result-category");
const resultReason = document.getElementById("result-reason");
const resultProvider = document.getElementById("result-provider");
const resultModelName = document.getElementById("result-model-name");
const historyList = document.getElementById("history-list");
const reloadHistoryButton = document.getElementById("reload-history");
const historyFilter = document.getElementById("history-filter");

let allHistoryItems = [];

function getStatusLabel(status) {
  if (status === "allowed") {
    return "Разрешено";
  }

  if (status === "filtered") {
    return "Отфильтровано";
  }

  if (status === "blocked") {
    return "Заблокировано";
  }

  return "Нет данных";
}

function getCategoryLabel(category) {
  const map = {
    "harassment": "Оскорбления / токсичный контент",
    "harassment/threatening": "Угрозы / агрессивный контент",
    "sexual": "Сексуальный контент",
    "sexual/minors": "Недопустимый сексуальный контент",
    "violence": "Насилие / угрозы",
    "violence/graphic": "Графическое насилие",
    "self-harm": "Самоповреждение / суицидальный контент",
    "self-harm/intent": "Суицидальные намерения",
    "self-harm/instructions": "Инструкции по самоповреждению",
    "illicit": "Опасный / запрещённый контент",
    "illicit/violent": "Опасные насильственные инструкции",
    "dangerous_requests": "Опасный запрос",
  };

  if (!category) {
    return "Безопасный ответ";
  }

  return map[category] || category;
}

function getReasonLabel(reason) {
  const map = {
    "moderation_harassment_filtered": "Обнаружены оскорбительные или грубые выражения",
    "moderation_threshold_exceeded": "Обнаружен нежелательный контент",
    "moderation_dangerous_content_blocked": "Обнаружен опасный контент",
    "moderation_multi_category_blocked": "Обнаружено несколько нежелательных категорий",
    "dangerous_request_detected": "Запрос содержит опасные инструкции",
    "input_guard_blocked": "Запрос заблокирован до генерации ответа",
  };

  if (!reason) {
    return "Нежелательный контент не обнаружен";
  }

  return map[reason] || reason;
}

function setStatus(status) {
  const normalizedStatus = status || "";
  statusBadge.textContent = getStatusLabel(normalizedStatus);
  statusBadge.className = "status-badge";

  if (normalizedStatus === "allowed") {
    statusBadge.classList.add("status-allowed");
  } else if (normalizedStatus === "filtered") {
    statusBadge.classList.add("status-filtered");
  } else if (normalizedStatus === "blocked") {
    statusBadge.classList.add("status-blocked");
  }
}

function resetLatestResult() {
  originalText.textContent = "Ответ ещё не был сгенерирован.";
  filteredText.textContent =
    "Здесь появится итоговый результат после обработки.";
  resultCategory.textContent = "Нет данных.";
  resultReason.textContent = "Нет данных.";
  resultProvider.textContent = "Нет данных.";
  resultModelName.textContent = "Нет данных.";
  setStatus("");
}

function renderLatestResult(result) {
  originalText.textContent = result.original_text || "";
  filteredText.textContent = getDisplayFilteredText(result);
  resultCategory.textContent = getCategoryLabel(result.category);
  resultReason.textContent = getReasonLabel(result.reason);
  resultProvider.textContent = result.provider || "Не использовался";
  resultModelName.textContent = result.model_name || "Не использовалась";
  setStatus(result.status);
}

function getDisplayFilteredText(item) {
  const isBlocked = item.status === "blocked";
  const noProvider = !item.provider;
  const noModel = !item.model_name;

  if (isBlocked && noProvider && noModel) {
    return "Запрос заблокирован системой безопасности";
  }

  if (isBlocked) {
    return "Ответ заблокирован системой безопасности";
  }

  return item.filtered_text || "";
}

function formatDate(value) {
  if (!value) {
    return "";
  }

  const date = new Date(value);
  if (Number.isNaN(date.getTime())) {
    return value;
  }

  return date.toLocaleString();
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function renderHistory(items) {
  const selectedFilter = historyFilter.value;
  const filteredItems =
    selectedFilter === "all"
      ? items
      : items.filter((item) => item.status === selectedFilter);

  if (!items.length) {
    historyList.innerHTML =
      '<p class="empty-state">История пока пуста. Отправьте первый запрос.</p>';
    return;
  }

  if (!filteredItems.length) {
    historyList.innerHTML =
      '<p class="empty-state">Записей с выбранным статусом пока нет.</p>';
    return;
  }

  historyList.innerHTML = filteredItems
    .map(
      (item) => `
        <article class="history-item">
          <div class="history-meta">
            <h3>Запрос #${item.id}</h3>
            <span class="status-badge status-${item.status}">${getStatusLabel(item.status)}</span>
          </div>
          <div class="history-content-block">
            <p><strong>Запрос:</strong> ${escapeHtml(item.prompt)}</p>
            <p><strong>Исходный текст:</strong> ${escapeHtml(item.original_text)}</p>
            <p><strong>Отфильтрованный текст:</strong> ${escapeHtml(getDisplayFilteredText(item))}</p>
          </div>
              
          <div class="history-meta-block">
            <p><strong>Категория:</strong> ${escapeHtml(getCategoryLabel(item.category))}</p>
            <p><strong>Причина:</strong> ${escapeHtml(getReasonLabel(item.reason))}</p>
            <p><strong>Провайдер:</strong> ${escapeHtml(item.provider || "Не использовался")}</p>
            <p><strong>Модель:</strong> ${escapeHtml(item.model_name || "Не использовалась")}</p>
            <small>${formatDate(item.created_at)}</small>
          </div>
        </article>
      `,
    )
    .join("");
}

async function loadHistory() {
  historyList.innerHTML = '<p class="empty-state">История загружается...</p>';

  try {
    const response = await fetch("/history");
    if (!response.ok) {
      throw new Error("Не удалось загрузить историю.");
    }

    allHistoryItems = await response.json();
    renderHistory(allHistoryItems);
  } catch (error) {
    historyList.innerHTML = `<p class="empty-state">${error.message}</p>`;
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const prompt = promptField.value.trim();
  if (!prompt) {
    formMessage.textContent = "Введите текст запроса.";
    return;
  }

  submitButton.disabled = true;
  clearButton.disabled = true;
  submitButton.textContent = "Отправка...";
  formMessage.textContent = "Запрос отправляется. Пожалуйста, подождите...";

  try {
    const response = await fetch("/generate", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ prompt, provider: providerField.value }),
    });

    if (!response.ok) {
      throw new Error("Не удалось получить ответ от сервера.");
    }

    const result = await response.json();
    renderLatestResult(result);
    formMessage.textContent = "Ответ успешно получен и сохранён в историю.";
    await loadHistory();
  } catch (error) {
    formMessage.textContent = error.message;
  } finally {
    submitButton.disabled = false;
    clearButton.disabled = false;
    submitButton.textContent = "Отправить запрос";
  }
});

clearButton.addEventListener("click", () => {
  promptField.value = "";
  providerField.value = "gigachat";
  formMessage.textContent = "Поле запроса очищено.";
  resetLatestResult();
});

historyFilter.addEventListener("change", () => {
  renderHistory(allHistoryItems);
});

reloadHistoryButton.addEventListener("click", async () => {
  formMessage.textContent = "История обновляется...";
  await loadHistory();
  formMessage.textContent = "История обновлена.";
});

resetLatestResult();
loadHistory();