const byId = (id) => document.getElementById(id);
const words = {
  customers: ["Customers", "Khách hàng"],
  directory: ["Directory", "Danh sách"],
  new: ["+ New customer", "+ Thêm khách hàng"],
  empty: [
    "No customers yet. Enter a name to create the first one.",
    "Chưa có khách hàng. Nhập tên để thêm người đầu tiên.",
  ],
  name: ["Full name", "Họ và tên"],
  limit: ["Up to 80 bytes in UTF-8.", "Tối đa 80 byte theo UTF-8."],
  record: ["Customer ID", "Mã khách hàng"],
  create: ["Create customer", "Thêm khách hàng"],
  edit: ["Edit customer", "Sửa thông tin"],
  save: ["Save changes", "Lưu thay đổi"],
  remove: ["Delete", "Xóa"],
  question: ["Delete customer?", "Xóa khách hàng này?"],
  cancel: ["Cancel", "Hủy"],
  retry: ["Reload customers", "Tải lại danh sách"],
  last: ["Last request", "Yêu cầu gần nhất"],
  loading: ["Loading…", "Đang tải…"],
  saving: ["Saving…", "Đang lưu…"],
  saved: ["Changes saved.", "Đã lưu thay đổi."],
  created: ["Customer created.", "Đã thêm khách hàng."],
  deleted: ["Customer deleted.", "Đã xóa khách hàng."],
  missing: [
    "Customer not found. Choose another entry or create one.",
    "Không tìm thấy khách hàng. Hãy chọn người khác hoặc thêm mới.",
  ],
  invalid: [
    "Enter a name between 1 and 80 UTF-8 bytes.",
    "Nhập tên từ 1 đến 80 byte theo UTF-8.",
  ],
  failed: [
    "Could not confirm the result. Reload the list before trying again.",
    "Chưa xác định được kết quả. Hãy tải lại danh sách trước khi thử lại.",
  ],
};
const language =
  new URLSearchParams(location.search).get("lang") === "vi" ? 1 : 0;
const label = (key) => words[key][language];
document.documentElement.lang = language ? "vi" : "en";
document.title = label("customers") + " · CoAkka";
for (const node of document.querySelectorAll("[data-label]")) {
  node.textContent = label(node.dataset.label);
}
byId("language").textContent = language ? "English" : "Tiếng Việt";
byId("language").lang = language ? "en" : "vi";
byId("language").onclick = () => {
  location.search = language ? "" : "?lang=vi";
};

const editor = byId("editor");
const fields = editor.querySelector("fieldset");
const dialog = document.querySelector("dialog");
const api = "/customers";
const page = (id) =>
  (id ? "/app/customers/" + encodeURIComponent(id) : "/app/") + location.search;
let selected = null;
let customers = [];
let pendingNavigation;
let writing = false;
let navigationDeferred = false;

function notice(key, error = false) {
  byId("status").classList.toggle("error", error);
  byId("status").textContent = key ? label(key) : "";
}

async function request(path, method = "GET", body, signal) {
  const response = await fetch(path, {
    method,
    signal,
    cache: "no-store",
    headers: body ? { "Content-Type": "application/json" } : {},
    body: body ? JSON.stringify(body) : undefined,
  });
  byId("request").textContent = method + " " + path + " → " + response.status;
  if (!response.ok) {
    const key = { 400: "invalid", 404: "missing" }[response.status] || "failed";
    throw new Error(key);
  }
  // DELETE succeeds with no response body.
  return response.status === 204 ? null : response.json();
}

function show(customer, message) {
  selected = customer;
  byId("title").textContent = label(customer ? "edit" : "create");
  byId("save").textContent = label(customer ? "save" : "create");
  byId("remove").hidden = byId("record").hidden = !customer;
  byId("name").value = customer?.name ?? "";
  byId("record").querySelector("code").textContent = customer?.id ?? "";
  byId("count").textContent = customers.length;
  byId("empty").hidden = customers.length > 0;
  const list = byId("list");
  list.replaceChildren();
  for (const item of customers) {
    const link = document.createElement("a");
    link.href = page(item.id);
    link.textContent = item.name;
    link.dataset.initial = Array.from(item.name)[0].toUpperCase();
    if (item.id === customer?.id) link.setAttribute("aria-current", "page");
    link.onclick = (event) => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey)
        return;
      event.preventDefault();
      if (writing || fields.disabled) return;
      history.pushState(null, "", link.href);
      load();
    };
    const row = document.createElement("li");
    row.append(link);
    list.append(row);
  }
  fields.disabled = byId("new").disabled = false;
  byId("retry").hidden = true;
  notice(message);
}

function showFailure(error) {
  const known = error.message === "invalid" || error.message === "missing";
  if (!known) {
    fields.disabled = byId("new").disabled = true;
    byId("retry").hidden = false;
  }
  notice(known ? error.message : "failed", true);
}

async function load() {
  dialog.close();
  if (writing) {
    navigationDeferred = true;
    return;
  }
  // A slow GET must not overwrite the result of a later Back/Forward action.
  pendingNavigation?.abort();
  pendingNavigation = new AbortController();
  const { signal } = pendingNavigation;
  fields.disabled = byId("new").disabled = true;
  byId("retry").hidden = true;
  notice("loading");
  try {
    const rows = await request(api, "GET", undefined, signal);
    if (signal.aborted) return;
    customers = rows;
    const path = location.pathname;
    if (path === "/app/" || path === "/app") return show(null);
    const match = /^\/app\/customers\/([a-f0-9-]+)$/.exec(path);
    if (!match) throw new Error("missing");
    const customer = await request(
      api + "/" + match[1],
      "GET",
      undefined,
      signal,
    );
    if (!signal.aborted) show(customer);
  } catch (error) {
    if (signal.aborted) return;
    show(null);
    showFailure(error.message === "invalid" ? new Error("missing") : error);
  }
}

async function save(method, body) {
  if (writing || fields.disabled) return;
  navigationDeferred = false;
  writing = fields.disabled = byId("new").disabled = true;
  byId("language").disabled = true;
  notice("saving");
  try {
    const path = selected ? api + "/" + selected.id : api;
    const result = await request(path, method, body);
    if (navigationDeferred) return;
    customers = customers.filter((item) => item.id !== selected?.id);
    if (result) customers.unshift(result);
    if (method !== "PUT") history.replaceState(null, "", page(result?.id));
    show(result, { POST: "created", PUT: "saved", DELETE: "deleted" }[method]);
  } catch (error) {
    fields.disabled = byId("new").disabled = false;
    if (error.message === "missing") {
      customers = customers.filter((item) => item.id !== selected?.id);
      show(null);
    }
    showFailure(error);
  } finally {
    writing = byId("language").disabled = false;
    if (navigationDeferred) load();
  }
}

editor.onsubmit = (event) => {
  event.preventDefault();
  const name = byId("name").value.trim();
  if (!name || new TextEncoder().encode(name).length > 80) {
    notice("invalid", true);
    byId("name").focus();
    return;
  }
  save(selected ? "PUT" : "POST", { name });
};
byId("new").onclick = () => {
  history.pushState(null, "", page());
  show(null);
  byId("name").focus();
};
byId("remove").onclick = () => {
  byId("deleting").textContent = selected.name;
  dialog.showModal();
};
byId("cancel").onclick = () => dialog.close();
byId("confirm").onclick = () => {
  dialog.close();
  save("DELETE");
};
byId("retry").onclick = load;
window.addEventListener("popstate", load);
load();
