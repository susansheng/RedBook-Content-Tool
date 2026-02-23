// 小红书运动器材带货工具 - 前端交互

// HTML 转义，防止 XSS
function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str;
  return div.innerHTML;
}

// Toast 提示
function showToast(msg, type = "success") {
  let container = document.querySelector(".toast-container");
  if (!container) {
    container = document.createElement("div");
    container.className = "toast-container";
    document.body.appendChild(container);
  }
  const toast = document.createElement("div");
  toast.className = `toast ${type}`;
  toast.textContent = msg;
  container.appendChild(toast);
  setTimeout(() => toast.remove(), 3000);
}

// 通用 fetch 封装
async function api(url, method = "GET", body = null) {
  const opts = {
    method,
    headers: { "Content-Type": "application/json" },
  };
  if (body) opts.body = JSON.stringify(body);
  const res = await fetch(url, opts);
  return res.json();
}

// 复制文本到剪贴板
function copyText(text) {
  navigator.clipboard.writeText(text).then(
    () => showToast("已复制到剪贴板"),
    () => {
      const ta = document.createElement("textarea");
      ta.value = text;
      document.body.appendChild(ta);
      ta.select();
      document.execCommand("copy");
      ta.remove();
      showToast("已复制到剪贴板");
    }
  );
}

// 模态框
function openModal(id) {
  document.getElementById(id).classList.add("active");
}

function closeModal(id) {
  document.getElementById(id).classList.remove("active");
}

document.addEventListener("click", (e) => {
  if (e.target.classList.contains("modal-overlay")) {
    e.target.classList.remove("active");
  }
});

// ==== 产品管理 ====

async function addProduct() {
  const form = document.getElementById("productForm");
  if (!form) return;

  const data = {
    name: form.querySelector('[name="name"]').value.trim(),
    brand: form.querySelector('[name="brand"]').value.trim(),
    price: parseFloat(form.querySelector('[name="price"]').value) || 0,
    features: form.querySelector('[name="features"]').value.trim(),
    target_audience: form.querySelector('[name="target_audience"]').value.trim(),
    use_scenario: form.querySelector('[name="use_scenario"]').value.trim(),
    category: form.querySelector('[name="category"]').value.trim(),
  };

  if (!data.name) {
    showToast("请输入产品名称", "error");
    return;
  }

  await api("/api/products", "POST", data);
  showToast("产品添加成功");
  setTimeout(() => location.reload(), 500);
}

async function deleteProduct(id) {
  if (!confirm("确定删除该产品？关联的文案也会被删除。")) return;
  await api(`/api/products/${id}`, "DELETE");
  showToast("产品已删除");
  setTimeout(() => location.reload(), 500);
}

// ==== 内容生成 ====

let currentResults = [];
let currentProductId = null;

async function generateContent(templateType) {
  const productId = document.getElementById("productSelect")?.value;
  if (!productId) {
    showToast("请先选择产品", "error");
    return;
  }

  currentProductId = parseInt(productId);
  const body = { product_id: currentProductId };
  if (templateType) body.template_type = templateType;

  const data = await api("/api/generate", "POST", body);
  if (data.error) {
    showToast(data.error, "error");
    return;
  }

  currentResults = data.results;
  renderResults(data.results);
}

function renderResults(results) {
  const container = document.getElementById("generateResults");
  if (!container) return;
  container.textContent = "";

  if (!results || results.length === 0) {
    const empty = document.createElement("div");
    empty.className = "empty-state";
    empty.textContent = "暂无生成结果";
    container.appendChild(empty);
    return;
  }

  results.forEach((r, idx) => {
    const card = document.createElement("div");
    card.className = "card";
    card.id = `result-${idx}`;

    // 头部：标签 + 按钮
    const header = document.createElement("div");
    header.style.cssText =
      "display:flex;justify-content:space-between;align-items:center;margin-bottom:12px";

    const left = document.createElement("div");
    const badge = document.createElement("span");
    badge.className = "badge badge-primary";
    badge.textContent = r.template_type;
    const desc = document.createElement("span");
    desc.style.cssText =
      "font-size:12px;color:var(--text-secondary);margin-left:8px";
    desc.textContent = r.description;
    left.appendChild(badge);
    left.appendChild(desc);

    const btnGroup = document.createElement("div");
    btnGroup.className = "btn-group";
    const copyBtn = document.createElement("button");
    copyBtn.className = "btn btn-sm";
    copyBtn.textContent = "复制全文";
    copyBtn.addEventListener("click", () => copyText(buildFullText(idx)));
    const saveBtn = document.createElement("button");
    saveBtn.className = "btn btn-sm btn-primary";
    saveBtn.textContent = "保存";
    saveBtn.addEventListener("click", () => saveContent(idx));
    btnGroup.appendChild(copyBtn);
    btnGroup.appendChild(saveBtn);

    header.appendChild(left);
    header.appendChild(btnGroup);
    card.appendChild(header);

    // 标题列表
    const titleSection = document.createElement("div");
    titleSection.style.marginBottom = "12px";
    const titleLabel = document.createElement("label");
    titleLabel.style.cssText =
      "font-size:12px;color:var(--text-secondary);margin-bottom:6px;display:block";
    titleLabel.textContent = "选择标题（点击切换）";
    titleSection.appendChild(titleLabel);

    const titleList = document.createElement("ul");
    titleList.className = "title-list";
    r.titles.forEach((t, ti) => {
      const li = document.createElement("li");
      li.textContent = t;
      if (ti === 0) li.classList.add("active");
      li.addEventListener("click", () => {
        titleList.querySelectorAll("li").forEach((l) => l.classList.remove("active"));
        li.classList.add("active");
        currentResults[idx].selected_title = t;
      });
      titleList.appendChild(li);
    });
    titleSection.appendChild(titleList);
    card.appendChild(titleSection);

    // 内容预览
    const preview = document.createElement("div");
    preview.className = "content-preview";
    preview.id = `preview-${idx}`;
    preview.textContent = r.content;
    card.appendChild(preview);

    container.appendChild(card);
  });
}

function buildFullText(resultIdx) {
  const r = currentResults[resultIdx];
  return r.selected_title + "\n\n" + r.content;
}

async function saveContent(resultIdx) {
  const r = currentResults[resultIdx];
  const data = {
    product_id: currentProductId,
    template_type: r.template_type,
    title: r.selected_title,
    content: r.content,
  };

  await api("/api/contents", "POST", data);
  showToast("文案已保存");
}

async function toggleFavorite(id, btn) {
  await api(`/api/contents/${id}/favorite`, "POST");
  btn.classList.toggle("active");
  showToast("收藏状态已更新");
}

async function deleteContent(id) {
  if (!confirm("确定删除该文案？")) return;
  await api(`/api/contents/${id}`, "DELETE");
  showToast("文案已删除");
  setTimeout(() => location.reload(), 500);
}

function viewContent(title, content) {
  const modal = document.getElementById("viewContentModal");
  if (!modal) return;
  document.getElementById("viewContentTitle").textContent = title;
  document.getElementById("viewContentBody").textContent = content;
  openModal("viewContentModal");
}

// ==== 选品分析 ====

async function addCategory() {
  const form = document.getElementById("categoryForm");
  if (!form) return;

  const data = {
    category_name: form.querySelector('[name="category_name"]').value.trim(),
    heat_score:
      parseInt(form.querySelector('[name="heat_score"]').value) || 0,
    search_volume:
      parseInt(form.querySelector('[name="search_volume"]').value) || 0,
    competition: form.querySelector('[name="competition"]').value,
    trend: form.querySelector('[name="trend"]').value,
    recommendation: form
      .querySelector('[name="recommendation"]')
      .value.trim(),
    recommend_index:
      parseFloat(form.querySelector('[name="recommend_index"]').value) || 0,
  };

  if (!data.category_name) {
    showToast("请输入品类名称", "error");
    return;
  }

  await api("/api/categories", "POST", data);
  showToast("品类添加成功");
  setTimeout(() => location.reload(), 500);
}

async function deleteCategory(id) {
  if (!confirm("确定删除该品类？")) return;
  await api(`/api/categories/${id}`, "DELETE");
  showToast("品类已删除");
  setTimeout(() => location.reload(), 500);
}

// ==== 内容日历 ====

async function addCalendarEvent() {
  const form = document.getElementById("calendarForm");
  if (!form) return;

  const data = {
    title: form.querySelector('[name="title"]').value.trim(),
    scheduled_date: form.querySelector('[name="scheduled_date"]').value,
    product_id:
      parseInt(form.querySelector('[name="product_id"]').value) || null,
    content_id:
      parseInt(form.querySelector('[name="content_id"]').value) || null,
    status: form.querySelector('[name="status"]').value,
    notes: form.querySelector('[name="notes"]').value.trim(),
  };

  if (!data.title || !data.scheduled_date) {
    showToast("请输入标题和日期", "error");
    return;
  }

  await api("/api/calendar", "POST", data);
  showToast("排期添加成功");
  closeModal("addEventModal");
  setTimeout(() => location.reload(), 500);
}

async function updateEventStatus(id, status) {
  await api(`/api/calendar/${id}`, "PUT", { status });
  showToast(`状态已更新为：${status}`);
  setTimeout(() => location.reload(), 500);
}

async function deleteEvent(id) {
  if (!confirm("确定删除该排期？")) return;
  await api(`/api/calendar/${id}`, "DELETE");
  showToast("排期已删除");
  setTimeout(() => location.reload(), 500);
}

function openAddEvent(date) {
  const form = document.getElementById("calendarForm");
  if (form && date) {
    form.querySelector('[name="scheduled_date"]').value = date;
  }
  openModal("addEventModal");
}
