let translations;
let lang = window.APP_LANGUAGE;
let lastPasswords = [];

async function loadTranslations() {
  const response = await fetch(`/api/translations/${lang}`);
  translations = await response.json();
  document.documentElement.lang = lang === "pt_BR" ? "pt-BR" : lang;
}

function selectedCharset() {
  const result = { upper: false, lower: false, digits: false, symbols: false };
  document.querySelectorAll('input[name="charset"]:checked').forEach((input) => {
    result[input.value] = true;
  });
  return result;
}

function setPreset(preset) {
  const checks = {
    upper: false,
    lower: false,
    digits: false,
    symbols: false,
  };
  if (preset === "upper") checks.upper = true;
  if (preset === "lower") checks.lower = true;
  if (preset === "letters") { checks.upper = true; checks.lower = true; }
  if (preset === "alphanumeric") { checks.upper = true; checks.lower = true; checks.digits = true; }
  if (preset === "all") { checks.upper = true; checks.lower = true; checks.digits = true; checks.symbols = true; }
  document.querySelectorAll('input[name="charset"]').forEach((input) => {
    input.checked = checks[input.value];
  });
  updateWarnings();
}

function updateWarnings() {
  const length = Number(document.getElementById("length").value);
  const charset = selectedCharset();
  document.getElementById("length-warning").hidden = length >= 12;
  const singleCase = (charset.upper && !charset.lower && !charset.digits && !charset.symbols)
    || (charset.lower && !charset.upper && !charset.digits && !charset.symbols);
  document.getElementById("case-warning").hidden = !singleCase;
  document.getElementById("pin-warning").hidden =
    document.getElementById("method").value !== "pin";
}

async function generate() {
  const count = Number(document.getElementById("count").value);
  const length = Number(document.getElementById("length").value);
  if (!Number.isInteger(count) || count < 1 || count > 50) {
    alert(lang === "en" ? "Count must be from 1 to 50." : lang === "pt_BR"
      ? "A quantidade deve ser de 1 a 50." : "La cantidad debe ser de 1 a 50.");
    return;
  }
  if (!Number.isInteger(length) || length < 8 || length > 64) {
    alert(lang === "en" ? "Length must be from 8 to 64." : lang === "pt_BR"
      ? "O comprimento deve ser de 8 a 64." : "La longitud debe ser de 8 a 64.");
    return;
  }
  const response = await fetch("/api/generate", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      count,
      length,
      method: document.getElementById("method").value,
      charset: selectedCharset(),
      exclude_ambiguous: document.getElementById("exclude").checked,
      lang,
    }),
  });
  const data = await response.json();
  if (!response.ok) {
    alert(data.error);
    return;
  }
  lastPasswords = data.passwords.map((item) => item.value);
  renderResults(data.passwords);
}

function strengthWidth(strength) {
  return { muy_debil: 20, debil: 40, media: 60, fuerte: 80, muy_fuerte: 100 }[strength] || 20;
}

function renderResults(passwords) {
  const container = document.getElementById("results");
  container.innerHTML = "";
  passwords.forEach((item) => {
    const row = document.createElement("article");
    row.className = "result";
    const strengthLabel = translations.strength_levels[item.strength];
    row.innerHTML = `
      <code class="password-value"></code>
      <div class="strength">
        <strong>${strengthLabel}</strong>
        <div class="strength-bar"><span class="${item.strength}" style="width:${strengthWidth(item.strength)}%"></span></div>
        <small>${translations.entropy}: ≈ ${item.entropy_bits} bits</small>
      </div>
      <div class="crack">
        <strong>${item.crack_time.default.label}</strong>
        <small>${translations.crack}</small>
      </div>
      <button type="button" class="copy-button">${translations.copy}</button>
      <details>
        <summary>${translations.details}</summary>
        <div><span>${translations.used_method}: ${translations.methods[item.method] || item.method}</span></div>
        <div>${translations.online}: ${item.crack_time.scenarios.online.label}</div>
        <div>${translations.offline_slow}: ${item.crack_time.scenarios.offline_slow.label}</div>
        <div>${translations.offline_fast}: ${item.crack_time.scenarios.offline_fast.label}</div>
      </details>`;
    row.querySelector(".password-value").textContent = item.value;
    row.querySelector(".copy-button").addEventListener("click", () => copyPassword(item.value, row));
    container.appendChild(row);
  });
  document.getElementById("results-section").hidden = false;
  document.getElementById("results-section").scrollIntoView({ behavior: "smooth" });
}

async function copyPassword(value, row) {
  try {
    await navigator.clipboard.writeText(value);
    const button = row?.querySelector(".copy-button");
    if (button) {
      button.textContent = translations.copied;
      setTimeout(() => { button.textContent = translations.copy; }, 1500);
    }
    setTimeout(() => {
      navigator.clipboard.writeText("").catch(() => {});
    }, 45000);
  } catch {
    alert(translations.clipboard_error);
  }
}

async function copyAll() {
  try {
    await navigator.clipboard.writeText(lastPasswords.join("\n"));
  } catch {
    alert(translations.clipboard_error);
  }
  setTimeout(() => navigator.clipboard.writeText("").catch(() => {}), 45000);
}

function downloadPasswords() {
  const blob = new Blob([lastPasswords.join("\n")], { type: "text/plain;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = "passwords.txt";
  anchor.click();
  URL.revokeObjectURL(url);
}

document.getElementById("language").addEventListener("change", (event) => {
  lang = event.target.value;
  document.cookie = `lang=${lang}; Max-Age=31536000; Path=/; SameSite=Lax`;
  location.href = `/?lang=${lang}`;
});
document.querySelectorAll("[data-preset]").forEach((button) => {
  button.addEventListener("click", () => setPreset(button.dataset.preset));
});
document.getElementById("length").addEventListener("input", updateWarnings);
document.getElementById("method").addEventListener("change", updateWarnings);
document.querySelectorAll('input[name="charset"]').forEach((input) => input.addEventListener("change", updateWarnings));
document.getElementById("generate").addEventListener("click", generate);
document.getElementById("copy-all").addEventListener("click", copyAll);
document.getElementById("download").addEventListener("click", downloadPasswords);

loadTranslations().then(updateWarnings);
