const STATUS = {1:"В наличии",2:"Выдано",3:"На ремонте",4:"Списано"};
const CONDITION = {1:"Новое",2:"Рабочее",3:"Есть дефекты",4:"Неисправное"};
let allEquipment = [];

const $ = (id) => document.getElementById(id);
const escapeHTML = (value) => String(value ?? "").replace(/[&<>"']/g, c => ({
  "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"
}[c]));

function showToast(message, error = false) {
  const toast = $("toast");
  toast.textContent = message;
  toast.classList.toggle("toast-error", error);
  toast.classList.add("show");
  window.clearTimeout(showToast.timer);
  showToast.timer = window.setTimeout(() => toast.classList.remove("show"), 3200);
}

function statusBadge(id) {
  const className = ({1:"success",2:"info",3:"warning",4:"muted"})[id] || "muted";
  return `<span class="status-badge ${className}"><i></i>${escapeHTML(STATUS[id] || "Неизвестно")}</span>`;
}

function renderEquipment(items) {
  const table = $("equipmentTable");
  $("visibleCount").textContent = `${items.length} ${items.length === 1 ? "запись" : "записей"}`;
  $("tableSummary").textContent = `Показано ${items.length} из ${allEquipment.length} записей`;
  if (!items.length) {
    table.innerHTML = `<tr><td colspan="6" class="empty-state">Ничего не найдено. Измените параметры поиска или добавьте оборудование.</td></tr>`;
    return;
  }
  table.innerHTML = items.map(item => `
    <tr>
      <td><div class="equipment-name"><span class="equipment-icon">▣</span><span><b>${escapeHTML(item.name)}</b><small>ID: ${escapeHTML(item.id)}</small></span></div></td>
      <td><span class="inventory-code">${escapeHTML(item.inventory_number)}</span></td>
      <td>${escapeHTML(item.category || "—")}</td>
      <td>${statusBadge(item.current_status_id)}</td>
      <td>${escapeHTML(CONDITION[item.current_condition_id] || "—")}</td>
      <td>${escapeHTML(item.purchase_date || "—")}</td>
    </tr>`).join("");
}

function applyFilters() {
  const query = $("searchInput").value.trim().toLocaleLowerCase("ru");
  const status = $("statusFilter").value;
  const filtered = allEquipment.filter(item => {
    const matchesText = [item.name, item.inventory_number, item.category || ""]
      .join(" ").toLocaleLowerCase("ru").includes(query);
    return matchesText && (!status || String(item.current_status_id) === status);
  });
  renderEquipment(filtered);
}

function updateStats() {
  $("totalEquipment").textContent = allEquipment.length;
  $("availableEquipment").textContent = allEquipment.filter(x => x.current_status_id === 1).length;
  $("issuedEquipment").textContent = allEquipment.filter(x => x.current_status_id === 2).length;
  $("repairEquipment").textContent = allEquipment.filter(x => x.current_status_id === 3).length;
}

async function loadDashboard() {
  $("equipmentTable").innerHTML = `<tr><td colspan="6" class="empty-state">Загружаем реестр...</td></tr>`;
  try {
    allEquipment = await getEquipment();
    updateStats();
    applyFilters();
    $("connectionLabel").textContent = "Сервер подключён";
    document.querySelector(".system-pill").classList.add("connected");
  } catch (error) {
    $("equipmentTable").innerHTML = `<tr><td colspan="6" class="empty-state error-state">Не удалось загрузить данные: ${escapeHTML(error.message)}. Проверьте запуск FastAPI и подключение к базе данных.</td></tr>`;
    $("connectionLabel").textContent = "Нет соединения";
    document.querySelector(".system-pill").classList.remove("connected");
    ["totalEquipment","availableEquipment","issuedEquipment","repairEquipment"].forEach(id => $(id).textContent = "—");
    $("visibleCount").textContent = "0 записей";
    $("tableSummary").textContent = "Данные недоступны";
  }
}

function openModal() {
  $("createModal").hidden = false;
  $("formError").textContent = "";
  $("createForm").elements.name.focus();
}
function closeModal() {
  $("createModal").hidden = true;
  $("createForm").reset();
  $("formError").textContent = "";
}

$("openCreate").addEventListener("click", openModal);
["closeCreate","cancelCreate"].forEach(id => $(id).addEventListener("click", closeModal));
$("createModal").addEventListener("click", e => { if (e.target === $("createModal")) closeModal(); });
document.addEventListener("keydown", e => { if (e.key === "Escape" && !$("createModal").hidden) closeModal(); });
$("searchInput").addEventListener("input", applyFilters);
$("statusFilter").addEventListener("change", applyFilters);
$("refreshButton").addEventListener("click", loadDashboard);

$("createForm").addEventListener("submit", async event => {
  event.preventDefault();
  const form = event.currentTarget;
  const data = new FormData(form);
  const payload = {
    name: String(data.get("name")).trim(),
    inventory_number: String(data.get("inventory_number")).trim(),
    category: String(data.get("category")).trim() || null,
    purchase_date: String(data.get("purchase_date")) || null,
    current_status_id: Number(data.get("current_status_id")),
    current_condition_id: Number(data.get("current_condition_id"))
  };
  const button = $("saveEquipment");
  button.disabled = true;
  button.textContent = "Сохранение...";
  $("formError").textContent = "";
  try {
    await createEquipment(payload);
    closeModal();
    await loadDashboard();
    showToast("Оборудование добавлено в реестр");
  } catch (error) {
    $("formError").textContent = error.message;
  } finally {
    button.disabled = false;
    button.textContent = "Сохранить запись";
  }
});

loadDashboard();
