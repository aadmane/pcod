(function () {
  const state = {
    lang: localStorage.getItem("pcos_lang") || "mr",
    token: localStorage.getItem("pcos_token") || "",
    user: null,
    view: "landing",
    chatHistory: [],
    articles: [],
    faqs: [],
    breathTimer: null,
  };

  const SYMPTOM_TYPES = [
    "acne",
    "hair_fall",
    "facial_hair",
    "weight_changes",
    "bloating",
    "fatigue",
    "mood_changes",
    "sleep_problems",
    "headaches",
    "period_irregularities",
    "other",
  ];

  function t(key) {
    const dict = window.I18N[state.lang] || window.I18N.mr;
    if (key.includes(".")) {
      const val = key.split(".").reduce((acc, k) => (acc ? acc[k] : null), dict);
      if (val !== null && val !== undefined) return val;
      return key.split(".").reduce((acc, k) => (acc ? acc[k] : null), window.I18N.en) || key;
    }
    return dict[key] || window.I18N.en[key] || key;
  }

  function toast(msg, type = "info") {
    const c = document.getElementById("toast-container");
    const el = document.createElement("div");
    el.className = `toast ${type}`;
    el.textContent = msg;
    c.appendChild(el);
    setTimeout(() => el.remove(), 3600);
  }

  async function api(path, options = {}) {
    const headers = options.headers || {};
    if (state.token) headers["Authorization"] = `Bearer ${state.token}`;
    if (!(options.body instanceof FormData) && !headers["Content-Type"]) {
      headers["Content-Type"] = "application/json";
    }
    const res = await fetch(path, { ...options, headers });
    if (res.status === 401 && state.token) {
      logout();
      throw new Error("Session expired");
    }
    const contentType = res.headers.get("content-type") || "";
    if (!res.ok) {
      const errData = contentType.includes("application/json") ? await res.json() : { detail: await res.text() };
      throw new Error(errData.detail || "Request failed");
    }
    return contentType.includes("application/json") ? res.json() : res;
  }

  function setLanguage(lang) {
    state.lang = lang;
    localStorage.setItem("pcos_lang", lang);
    document.querySelectorAll(".lang-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.lang === lang);
    });
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      el.textContent = t(el.dataset.i18n);
    });
    if (state.user && state.token) {
      api("/api/profile", { method: "PUT", body: JSON.stringify({ language: lang }) }).catch(() => { });
    }
    updateShellVisibility();
    renderCurrentView();
  }

  function openModal(html) {
    const backdrop = document.getElementById("modal-backdrop");
    document.getElementById("modal-card").innerHTML = html;
    backdrop.classList.remove("hidden");
  }

  function closeModal() {
    document.getElementById("modal-backdrop").classList.add("hidden");
  }

  document.getElementById("modal-backdrop").addEventListener("click", (e) => {
    if (e.target.id === "modal-backdrop") closeModal();
  });

  function logout() {
    state.token = "";
    state.user = null;
    localStorage.removeItem("pcos_token");
    state.view = "landing";
    updateShellVisibility();
    renderCurrentView();
  }

  function updateShellVisibility() {
    const loggedIn = Boolean(state.user && state.token);
    document.getElementById("public-header").classList.toggle("hidden", loggedIn);
    document.getElementById("public-main").classList.toggle("hidden", loggedIn);
    document.getElementById("app-shell").classList.toggle("hidden", !loggedIn);
    if (loggedIn) {
      document.getElementById("user-greeting").textContent = `${state.user.full_name}`;
      renderSidebar();
    }
  }

  function renderSidebar() {
    const navEl = document.getElementById("sidebar-nav");
    const items = [
      ["dashboard", "🏠", "मुख्य पान"],
      ["cycles", "🗓️", "पाळीची तारीख"],
      ["symptoms", "🩺", "त्रास / लक्षणे"],
      ["assistant", "🤖", "ताईला विचारा"],
      ["nutrition", "🥗", "घरगुती जेवण"],
      ["fitness", "🚶‍♀️", "चालणे व व्यायाम"],
      ["progress", "📈", "प्रगती व डॉक्टरांचा कागद"],
      ["records", "📄", "दवाखान्याचे रिपोर्ट्स"],
      ["settings", "⚙️", "माझी माहिती"],
    ];
    if (state.user && state.user.role === "admin") {
      items.push(["admin", "🛡️", "अ‍ॅडमिन"]);
    }
    navEl.innerHTML = items
      .map(
        ([id, icon, label]) => `
      <button type="button" class="nav-item ${state.view === id ? "active" : ""}" data-view="${id}">
        <span>${icon}</span> <span>${state.lang === "mr" ? label : t("nav." + id)}</span>
      </button>`
      )
      .join("");

    navEl.querySelectorAll(".nav-item").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.view = btn.dataset.view;
        document.getElementById("sidebar").classList.remove("open");
        renderSidebar();
        renderCurrentView();
      });
    });
  }

  function showLoginModal() {
    openModal(`
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
        <h2 style="margin:0">${t("loginBtn")}</h2>
        <button class="icon-btn" id="close-modal">✕</button>
      </div>
      <form id="login-form">
        <div class="form-group">
          <label>${t("emailLabel")}</label>
          <input type="email" name="email" required placeholder="asha@pcoscare.in" />
        </div>
        <div class="form-group">
          <label>${t("passwordLabel")}</label>
          <input type="password" name="password" required />
        </div>
        <button type="submit" class="btn btn-primary full-width">${t("loginBtn")}</button>
      </form>
      <div style="margin-top:12px;display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap;">
        <button type="button" class="btn btn-ghost btn-sm" id="btn-forgot-pw">पासवर्ड विसरलात?</button>
        <button type="button" class="btn btn-secondary btn-sm" id="btn-demo-login">${t("heroCtaDemo")}</button>
      </div>
    `);
    document.getElementById("close-modal").onclick = closeModal;
    document.getElementById("btn-demo-login").onclick = () => loginWith("asha@pcoscare.in", "AshaCare@2026");
    document.getElementById("btn-forgot-pw").onclick = showForgotPasswordModal;
    document.getElementById("login-form").onsubmit = async (e) => {
      e.preventDefault();
      const fd = new FormData(e.target);
      await loginWith(fd.get("email"), fd.get("password"));
    };
  }

  function showForgotPasswordModal() {
    openModal(`
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
        <h2 style="margin:0">नवीन पासवर्ड ठेवा</h2>
        <button class="icon-btn" id="close-modal">✕</button>
      </div>
      <form id="forgot-form">
        <div class="form-group"><label>${t("emailLabel")}</label><input type="email" name="email" required /></div>
        <button type="submit" class="btn btn-primary full-width">पुढे जा</button>
      </form>
      <div id="reset-step-2" class="hidden" style="margin-top:14px;">
        <p class="notice-box" id="reset-token-msg"></p>
        <form id="reset-form">
          <div class="form-group"><label>कोड (Token)</label><input type="text" name="token" id="reset-token-input" required /></div>
          <div class="form-group"><label>नवीन पासवर्ड (किमान ८ अक्षरे)</label><input type="password" name="new_password" minlength="8" required /></div>
          <button type="submit" class="btn btn-accent full-width">पासवर्ड बदला</button>
        </form>
      </div>
    `);
    document.getElementById("close-modal").onclick = closeModal;
    document.getElementById("forgot-form").onsubmit = async (e) => {
      e.preventDefault();
      try {
        const res = await api("/api/auth/forgot-password", {
          method: "POST",
          body: JSON.stringify({ email: e.target.email.value }),
        });
        document.getElementById("reset-step-2").classList.remove("hidden");
        document.getElementById("reset-token-msg").textContent = res.demo_reset_token || res.message;
        if (res.demo_reset_token) document.getElementById("reset-token-input").value = res.demo_reset_token;
      } catch (err) {
        toast(err.message, "error");
      }
    };
    document.getElementById("reset-form").onsubmit = async (e) => {
      e.preventDefault();
      try {
        await api("/api/auth/reset-password", {
          method: "POST",
          body: JSON.stringify({ token: e.target.token.value, new_password: e.target.new_password.value }),
        });
        toast("पासवर्ड बदलला!", "success");
        showLoginModal();
      } catch (err) {
        toast(err.message, "error");
      }
    };
  }

  function showSignupModal() {
    openModal(`
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
        <h2 style="margin:0">${t("signupBtn")}</h2>
        <button class="icon-btn" id="close-modal">✕</button>
      </div>
      <form id="signup-form">
        <div class="form-group"><label>${t("fullNameLabel")}</label><input type="text" name="full_name" required minlength="2" /></div>
        <div class="form-group"><label>${t("emailLabel")}</label><input type="email" name="email" required /></div>
        <div class="form-group"><label>${t("passwordLabel")} (किमान ८ अक्षरे)</label><input type="password" name="password" required minlength="8" /></div>
        <div class="grid-2">
          <div class="form-group">
            <label>भाषा निवडा</label>
            <select name="language">
              <option value="mr" ${state.lang === "mr" ? "selected" : ""}>मराठी</option>
              <option value="hi" ${state.lang === "hi" ? "selected" : ""}>हिंदी</option>
              <option value="en" ${state.lang === "en" ? "selected" : ""}>English</option>
            </select>
          </div>
          <div class="form-group">
            <label>वय (१८+)</label>
            <select name="age_group">
              <option value="18-24">18–24</option>
              <option value="25-34" selected>25–34</option>
              <option value="35-44">35–44</option>
              <option value="45+">45+</option>
            </select>
          </div>
        </div>
        <div class="form-group checkbox-row">
          <input type="checkbox" name="is_adult_confirmed" id="chk-adult" required />
          <label for="chk-adult" style="font-weight:500;">माझे वय १८ वर्षे किंवा त्यापेक्षा जास्त आहे.</label>
        </div>
        <div class="form-group checkbox-row">
          <input type="checkbox" name="consent_health_data" id="chk-consent" required />
          <label for="chk-consent" style="font-weight:500;">माझ्या आरोग्याच्या नोंदी येथे सुरक्षित ठेवण्यास माझी संमती आहे.</label>
        </div>
        <button type="submit" class="btn btn-primary full-width">${t("signupBtn")}</button>
      </form>
    `);
    document.getElementById("close-modal").onclick = closeModal;
    document.getElementById("signup-form").onsubmit = async (e) => {
      e.preventDefault();
      const fd = new FormData(e.target);
      try {
        const res = await api("/api/auth/signup", {
          method: "POST",
          body: JSON.stringify({
            full_name: fd.get("full_name"),
            email: fd.get("email"),
            password: fd.get("password"),
            language: fd.get("language"),
            age_group: fd.get("age_group"),
            is_adult_confirmed: Boolean(fd.get("is_adult_confirmed")),
            consent_health_data: Boolean(fd.get("consent_health_data")),
          }),
        });
        state.token = res.access_token;
        state.user = res.user;
        localStorage.setItem("pcos_token", res.access_token);
        closeModal();
        toast("स्वागत आहे!", "success");
        state.view = res.user.onboarding_completed ? "dashboard" : "onboarding";
        updateShellVisibility();
        renderCurrentView();
      } catch (err) {
        toast(err.message, "error");
      }
    };
  }

  async function loginWith(email, password) {
    try {
      const res = await api("/api/auth/login", { method: "POST", body: JSON.stringify({ email, password }) });
      state.token = res.access_token;
      state.user = res.user;
      localStorage.setItem("pcos_token", res.access_token);
      closeModal();
      toast(`नमस्कार, ${res.user.full_name}!`, "success");
      state.view = res.user.onboarding_completed ? "dashboard" : "onboarding";
      updateShellVisibility();
      renderCurrentView();
    } catch (err) {
      toast(err.message, "error");
    }
  }

  async function renderLanding() {
    const main = document.getElementById("public-main");
    if (!state.faqs.length) {
      state.faqs = await api("/api/learn/faqs").catch(() => []);
    }
    const faqHtml = state.faqs
      .map(
        (f) => `
      <details class="card" style="margin-bottom:10px;cursor:pointer;">
        <summary style="font-weight:600;">${f["question_" + state.lang] || f.question_mr}</summary>
        <p class="muted" style="margin:10px 0 0;">${f["answer_" + state.lang] || f.answer_mr}</p>
      </details>`
      )
      .join("");

    const bullets = (t("builtForIndiaList") || []).map((item) => `<li>${item}</li>`).join("");

    const quickGuide = {
      cycle: {
        title: "पाळी अनियमित / उशिरा येणे",
        food: "बाजरी/ज्वारीची भाकरी + तूर वरण + पालेभाजी + ताक",
        yoga: "बद्धकोणासन (फुलपाखरू आसन) — रोज १० मिनिटे",
        pose: "baddha_konasana",
      },
      fatigue: {
        title: "खूप थकवा जाणवणे",
        food: "शेंगदाणे व लिंबू घालून कांदा पोहे + १ ताजे फळ",
        yoga: "सेतुबंधासन (पूल आसन) — रोज ८ मिनिटे",
        pose: "setu_bandhasana",
      },
      bloating: {
        title: "पोट फुगणे / अपचन",
        food: "मूग डाळीची खिचडी + काकडी कोशिंबीर + जिरे ताक",
        yoga: "पवनमुक्तासन — रोज ८ मिनिटे",
        pose: "pawanmuktasana",
      },
      acne: {
        title: "मुरुम / केस गळणे",
        food: "मूग डाळीचे धिरडे + मेथी/पालक भाजी (साखर कमी)",
        yoga: "भुजंगासन (नाग आसन) — रोज १० मिनिटे",
        pose: "bhujangasana",
      },
      sleep: {
        title: "झोप न लागणे / ताण",
        food: "दुधी भाजी + १ पोळी + कोमट हळद दूध",
        yoga: "बालासन (बाळ आसन) — रोज ८ मिनिटे",
        pose: "balasana",
      },
    };

    main.innerHTML = `
      <section class="hero">
        <div class="container hero-grid">
          <div>
            <span class="pill pill-accent">${t("heroPill")}</span>
            <h1>${t("heroTitle")}</h1>
            <p>${t("heroSubtitle")}</p>
            <div class="hero-actions">
              <button class="btn btn-primary" id="hero-demo">${t("heroCtaDemo")}</button>
              <button class="btn btn-secondary" id="hero-signup">${t("heroCtaPrimary")}</button>
            </div>
            <div style="margin-top:18px;">
              <img src="/static/images/village_women_hero.jpg" alt="गावातील महिलांसाठी सोपा PCOS आरोग्य सोबती" style="width:100%;height:auto;display:block;border-radius:16px;border:2px solid var(--secondary);box-shadow:var(--shadow);" />
            </div>
          </div>
          <div class="interactive-preview card-3d">
            <span class="tag tag-accent">${t("freeBadge")} • 3D इंटरअ‍ॅक्टिव्ह</span>
            <h3 style="margin:8px 0 4px;">PCOS बरे होण्याचे ५ स्तंभ (बोटाने फिरवून पहा)</h3>
            <div class="canvas-3d-wrap">
              <canvas id="pcos-3d-canvas"></canvas>
              <div id="scene3d-tip" class="notice-box" style="margin:8px 0 0;text-align:left;">👆 वरील 3D गोलावर बोटाने फिरवा किंवा कोणत्याही गोलावर क्लिक करा!</div>
            </div>
            <h4 style="margin:14px 0 6px;">तुम्हाला कोणता त्रास होतोय? निवडा:</h4>
            <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px;" id="landing-sym-pills">
              <button type="button" class="sym-pill active" data-key="cycle">🗓️ पाळी अनियमित</button>
              <button type="button" class="sym-pill" data-key="fatigue">😴 थकवा</button>
              <button type="button" class="sym-pill" data-key="bloating">🫧 पोट फुगणे</button>
              <button type="button" class="sym-pill" data-key="acne">✨ मुरुम / केस</button>
              <button type="button" class="sym-pill" data-key="sleep">😟 झोप / ताण</button>
            </div>
            <div id="landing-sym-result"></div>
          </div>
        </div>
      </section>

      <section class="section">
        <div class="container">
          <div class="card card-3d" style="margin-bottom:24px;">
            <h2 class="section-title" style="font-size:1.4rem;">✨ नियमित काळजी घेतल्यानंतरचा फरक (आधी आणि नंतर)</h2>
            <p class="muted" style="margin:0 0 12px;">योग्य घरगुती आहार, रोज चालणे आणि डॉक्टरांच्या मार्गदर्शनाने महिलांच्या आरोग्यात कसा सकारात्मक बदल दिसतो:</p>
            <div class="before-after-wrap">
              <img src="/static/images/before_after_progress.jpg" alt="आधी आणि नंतरचा आरोग्य फरक" class="before-after-img" />
              <div class="before-after-captions">
                <div class="notice-box" style="margin:0;border-left-color:var(--warning);background:#FFF9EC;">
                  <strong>⬅️ आधी (काळजी घेण्यापूर्वी):</strong> खूप थकवा, अनियमित पाळी, ताण आणि काय खावे याचा गोंधळ.
                </div>
                <div class="notice-box" style="margin:0;border-left-color:var(--accent);background:var(--accent-soft);">
                  <strong>➡️ नंतर (नियमित काळजीनंतर):</strong> ताजेतवाने वाटणे, भाकरी-उसळ संतुलित जेवण, रोज सकाळचे चालणे आणि शांत मन!
                </div>
              </div>
            </div>
          </div>

          <div class="grid-2" style="align-items:start;">
            <div class="card">
              <h2 class="section-title" style="font-size:1.35rem;">🤖 मराठी AI ताईला विचारून पहा</h2>
              <p class="muted">खालीलपैकी एका प्रश्नावर क्लिक करा:</p>
              <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px;">
                <button type="button" class="btn btn-secondary btn-sm lp-ai-q" data-ans="PCOS ही महिलांमध्ये आढळणारी सामान्य हार्मोनल स्थिती आहे. घरगुती आहार (भाकरी, उसळ, भाजी), रोज ३० मिनिटे चालणे आणि डॉक्टरांच्या सल्ल्याने ती छान नियंत्रणात राहते.">PCOS म्हणजे काय?</button>
                <button type="button" class="btn btn-secondary btn-sm lp-ai-q" data-ans="पाळी नियमित होण्यासाठी साखर व तळलेले पदार्थ कमी करा, रोज ३० मिनिटे चाला, बद्धकोणासन करा आणि तुमच्या नोंदींचा PDF कागद डॉक्टरांना दाखवा.">पाळी नियमित होण्यासाठी काय करू?</button>
                <button type="button" class="btn btn-secondary btn-sm lp-ai-q" data-ans="होय! ज्वारी-बाजरी भाकरी, मूग-मटकी उसळ, पालेभाजी आणि ताक यामुळे रक्तातील साखर स्थिर राहते आणि PCOS मध्ये खूप फायदा होतो.">घरगुती जेवण कसे मदत करते?</button>
              </div>
              <div id="lp-ai-answer" class="notice-box" style="margin:0;">वरील बटणावर क्लिक करून उत्तर पहा! 👆</div>
            </div>

            <div class="card">
              <h2 class="section-title" style="font-size:1.35rem;">💡 गैरसमज की सत्य? (क्लिक करून पहा)</h2>
              <div style="display:grid;gap:10px;">
                <div class="card myth-card" data-fact="सत्य: बारीक शरीरयष्टी असलेल्या महिलांनाही PCOS होऊ शकतो. प्रत्येकीसाठी संतुलित आहार व डॉक्टरांचा सल्ला महत्त्वाचा असतो.">
                  <strong style="color:var(--danger);">गैरसमज:</strong> फक्त वजन जास्त असलेल्या महिलांनाच PCOS होतो का?
                  <div class="muted myth-ans" style="margin-top:6px;"><em>(उत्तर पाहण्यासाठी येथे क्लिक करा)</em></div>
                </div>
                <div class="card myth-card" data-fact="सत्य: PCOS असलेल्या बहुतांश महिला नैसर्गिकरीत्या किंवा डॉक्टरांच्या साध्या मार्गदर्शनाने आई होऊ शकतात.">
                  <strong style="color:var(--danger);">गैरसमज:</strong> PCOS असल्यास कधीही गर्भधारणा होत नाही का?
                  <div class="muted myth-ans" style="margin-top:6px;"><em>(उत्तर पाहण्यासाठी येथे क्लिक करा)</em></div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section class="section" style="background:#fff;border-top:1px solid var(--border);border-bottom:1px solid var(--border);">
        <div class="container">
          <h2 class="section-title">${t("whatIsPcosTitle")}</h2>
          <p class="section-sub">${t("whatIsPcosBody")}</p>
          <div class="grid-3">
            <div class="card"><h3>${t("step1Title")}</h3><p class="muted">${t("step1Body")}</p></div>
            <div class="card"><h3>${t("step2Title")}</h3><p class="muted">${t("step2Body")}</p></div>
            <div class="card"><h3>${t("step3Title")}</h3><p class="muted">${t("step3Body")}</p></div>
          </div>
        </div>
      </section>

      <section class="section" id="faq-section">
        <div class="container">
          <h2 class="section-title">${t("faqTitle")}</h2>
          ${faqHtml}
        </div>
      </section>
    `;

    function showQuickSym(key) {
      const item = quickGuide[key] || quickGuide.cycle;
      const svg = (window.YOGA_POSES && window.YOGA_POSES[item.pose]) || "";
      document.getElementById("landing-sym-result").innerHTML = `
        <div style="display:grid;grid-template-columns:1fr 130px;gap:12px;align-items:center;">
          <div>
            <div style="margin-bottom:6px;"><strong>🥗 काय खावे:</strong> <span class="muted">${item.food}</span></div>
            <div><strong>🧘‍♀️ कोणता योगा:</strong> <span class="muted">${item.yoga}</span></div>
          </div>
          <div>${svg}</div>
        </div>
      `;
    }
    showQuickSym("cycle");
    if (window.PCOSScene3D) {
      window.PCOSScene3D.mount("pcos-3d-canvas", (node) => {
        const tipBox = document.getElementById("scene3d-tip");
        if (tipBox) tipBox.innerHTML = `<strong>${node.label}:</strong> ${node.tip}`;
      });
    }

    document.querySelectorAll("#landing-sym-pills .sym-pill").forEach((btn) => {
      btn.onclick = () => {
        document.querySelectorAll("#landing-sym-pills .sym-pill").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        showQuickSym(btn.dataset.key);
      };
    });

    document.querySelectorAll(".lp-ai-q").forEach((btn) => {
      btn.onclick = () => {
        const ansEl = document.getElementById("lp-ai-answer");
        ansEl.innerHTML = `<strong>🤖 ताईचे उत्तर:</strong> ${btn.dataset.ans}`;
      };
    });

    document.querySelectorAll(".myth-card").forEach((card) => {
      card.onclick = () => {
        const ans = card.querySelector(".myth-ans");
        ans.innerHTML = `<span style="color:var(--accent);font-weight:600;">${card.dataset.fact}</span>`;
      };
    });

    document.getElementById("hero-signup").onclick = showSignupModal;
    document.getElementById("hero-demo").onclick = () => loginWith("asha@pcoscare.in", "AshaCare@2026");
  }

  async function renderOnboarding() {
    document.getElementById("page-title").textContent = "सुरुवातीची माहिती";
    const hp = state.user.health_profile || {};
    document.getElementById("app-content").innerHTML = `
      <div class="card" style="max-width:680px;margin:0 auto;">
        <h2>तुमच्याबद्दल थोडी माहिती भरा</h2>
        <p class="muted">यामुळे तुम्हाला योग्य घरगुती आहार आणि वेळेची माहिती देता येईल.</p>
        <form id="onboarding-form">
          <div class="grid-3">
            <div class="form-group">
              <label>तुमचे वय (वर्षे)</label>
              <input type="number" name="age" value="${hp.age || 24}" min="18" max="100" required />
            </div>
            <div class="form-group">
              <label>सध्याचे वजन (kg)</label>
              <input type="number" step="0.5" name="weight_kg" value="${hp.weight_kg || 56}" min="25" max="250" required />
            </div>
            <div class="form-group">
              <label>पाळी साधारण किती दिवसांनी येते?</label>
              <input type="number" name="average_cycle_length" value="${hp.average_cycle_length || 30}" min="15" max="120" />
            </div>
          </div>
          <div class="grid-2">
            <div class="form-group">
              <label>जेवणाची आवड</label>
              <select name="dietary_preference">
                <option value="veg" ${hp.dietary_preference === "veg" ? "selected" : ""}>${t("nutrition.veg")}</option>
                <option value="non_veg" ${hp.dietary_preference === "non_veg" ? "selected" : ""}>${t("nutrition.nonVeg")}</option>
              </select>
            </div>
            <div class="form-group">
              <label>चालणे / व्यायाम</label>
              <select name="activity_level">
                <option value="beginner">नवीन सुरुवात</option>
                <option value="moderate">आठवड्यातून २–४ दिवस</option>
                <option value="active">दररोज नियमित</option>
              </select>
            </div>
          </div>
          <div class="form-group">
            <label>मुख्य ध्येय</label>
            <input type="text" name="primary_goals" value="${hp.primary_goals || "पाळीची नोंद, घरगुती आहार, शांत झोप"}" />
          </div>
          <button type="submit" class="btn btn-primary">${t("saveBtn")}</button>
        </form>
      </div>
    `;
    document.getElementById("onboarding-form").onsubmit = async (e) => {
      e.preventDefault();
      const fd = new FormData(e.target);
      const res = await api("/api/profile", {
        method: "PUT",
        body: JSON.stringify({
          onboarding_completed: true,
          age: Number(fd.get("age")),
          weight_kg: Number(fd.get("weight_kg")),
          average_cycle_length: Number(fd.get("average_cycle_length")),
          dietary_preference: fd.get("dietary_preference"),
          activity_level: fd.get("activity_level"),
          primary_goals: fd.get("primary_goals"),
        }),
      });
      state.user = res.user;
      state.view = "dashboard";
      renderSidebar();
      renderCurrentView();
    };
  }

  async function renderDashboard() {
    document.getElementById("page-title").textContent = t("nav.dashboard");
    const data = await api("/api/dashboard/summary");
    const go = (v) => { state.view = v; renderSidebar(); renderCurrentView(); };

    const checkinsDone = Math.min(data.weekly_checkins_count || 0, 7);
    const checkinsPct = Math.round((checkinsDone / 7) * 100);
    const walkMins = data.weekly_activity_minutes || 0;
    const walkPct = Math.min(100, Math.round((walkMins / 150) * 100));

    document.getElementById("app-content").innerHTML = `
      <div class="card" style="margin-bottom:18px;background:linear-gradient(135deg,#F3EEFC 0%,#FFFFFF 100%);">
        <h2 style="margin:0 0 6px;">नमस्कार, ${state.user.full_name}! 🙏</h2>
        <p class="muted" style="margin:0;font-size:0.98rem;">
          ${data.cycle_status.cycle_day
        ? `तुमच्या पाळीचा आज <strong>${data.cycle_status.cycle_day} वा दिवस</strong> आहे.`
        : "तुमच्या आरोग्याची नोंद ठेवण्यासाठी खालीलपैकी एक पर्याय निवडा."}
        </p>
      </div>

      <div class="card" style="margin-bottom:18px;">
        <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:10px;">
          <h3 style="margin:0;">📈 तुमची या आठवड्याची प्रगती</h3>
          <button type="button" class="btn btn-secondary btn-sm" id="qa-progress-link">संपूर्ण प्रगती पहा →</button>
        </div>
        <div class="grid-2">
          <div>
            <div style="display:flex;justify-content:space-between;font-size:0.9rem;margin-bottom:4px;">
              <span><strong>रोजची काळजी (नोंद):</strong></span>
              <span>${checkinsDone} / 7 दिवस</span>
            </div>
            <div style="background:var(--border);border-radius:999px;height:14px;overflow:hidden;">
              <div style="background:var(--accent);width:${checkinsPct}%;height:100%;border-radius:999px;transition:width 0.3s;"></div>
            </div>
          </div>
          <div>
            <div style="display:flex;justify-content:space-between;font-size:0.9rem;margin-bottom:4px;">
              <span><strong>चालणे व व्यायाम:</strong></span>
              <span>${walkMins} / 150 मिनिटे</span>
            </div>
            <div style="background:var(--border);border-radius:999px;height:14px;overflow:hidden;">
              <div style="background:var(--primary);width:${walkPct}%;height:100%;border-radius:999px;transition:width 0.3s;"></div>
            </div>
          </div>
        </div>
        <p class="muted" style="margin:10px 0 0;font-size:0.86rem;">
          ${checkinsDone >= 4 ? "🌟 खूप छान ताई! तुम्ही नियमित काळजी घेत आहात." : "🌱 छान सुरुवात! रोज थोडे चालून आणि नोंद करून तुमची प्रगती वाढवा."}
        </p>
      </div>

      <h3 style="margin:0 0 12px;">आज तुम्हाला काय करायचे आहे?</h3>
      <div class="grid-2" style="margin-bottom:20px;">
        <button type="button" class="choice-card" id="qa-cycle">
          <span class="choice-icon">🗓️</span>
          <span class="choice-title">पाळीची तारीख लिहा</span>
          <span class="choice-sub">पाळी कधी आली ते येथे नोंदवा</span>
        </button>
        <button type="button" class="choice-card" id="qa-sym">
          <span class="choice-icon">🩺</span>
          <span class="choice-title">त्रास किंवा लक्षणे लिहा</span>
          <span class="choice-sub">पोटदुखी, थकवा, मुरुम किंवा केस गळणे</span>
        </button>
        <button type="button" class="choice-card" id="qa-ai">
          <span class="choice-icon">🤖</span>
          <span class="choice-title">ताईला प्रश्न विचारा</span>
          <span class="choice-sub">काहीही शंका असल्यास सोप्या मराठीत विचारा</span>
        </button>
        <button type="button" class="choice-card" id="qa-food">
          <span class="choice-icon">🥗</span>
          <span class="choice-title">घरगुती जेवण पहा</span>
          <span class="choice-sub">भाकरी, उसळ, पोहे, वरण याचे सोपे नियोजन</span>
        </button>
      </div>

      <div class="card" style="margin-bottom:18px;border-left:5px solid var(--accent);">
        <h3 style="margin:0 0 8px;">🌿 PCOD / PCOS कमी करण्यासाठी आजचे ५ सोपे नियम</h3>
        <p class="muted" style="margin:0 0 12px;">योग्य जीवनशैली आणि डॉक्टरांच्या सल्ल्याने त्रास हळूहळू कमी होतो. आज तुम्ही काय केले त्यावर टिक करा:</p>
        <div style="display:grid;gap:8px;">
          <label class="checkbox-row"><input type="checkbox" class="rec-habit" /> <span>🥗 <strong>घरगुती पौष्टिक जेवण:</strong> भाकरी, उसळ, डाळ, भाजी खाल्ली (साखर व तळलेले टाळले)</span></label>
          <label class="checkbox-row"><input type="checkbox" class="rec-habit" /> <span>🚶‍♀️ <strong>३० मिनिटे चालणे किंवा योगा:</strong> शरीराची हालचाल केली</span></label>
          <label class="checkbox-row"><input type="checkbox" class="rec-habit" /> <span>💧 <strong>भरपूर पाणी व ताक:</strong> दिवसभरात ७–८ ग्लास पाणी प्यायले</span></label>
          <label class="checkbox-row"><input type="checkbox" class="rec-habit" /> <span>😴 <strong>वेळेवर झोप व शांत मन:</strong> ७–८ तास झोप व ५ मिनिटे दीर्घ श्वसन</span></label>
        </div>
        <div style="margin-top:12px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;">
          <small class="muted">👩‍⚕️ <strong>नियम ५:</strong> दर ३ महिन्यांनी तुमचा PDF कागद डॉक्टरांना दाखवा.</small>
          <button type="button" class="btn btn-accent btn-sm" id="btn-save-habits">आजचे नियम पूर्ण केले ✓</button>
        </div>
      </div>

      <div class="card" style="margin-bottom:18px;">
        <h3 style="margin:0 0 6px;">आज तुम्हाला कसे वाटत आहे?</h3>
        <p class="muted" style="margin:0 0 12px;">फक्त एका बटणावर दाबा:</p>
        <div style="display:flex;gap:10px;flex-wrap:wrap;">
          <button type="button" class="mood-btn" data-mood="5" data-energy="4" data-stress="1">😊 छान वाटते</button>
          <button type="button" class="mood-btn" data-mood="3" data-energy="3" data-stress="3">😐 ठीक आहे</button>
          <button type="button" class="mood-btn" data-mood="2" data-energy="2" data-stress="4">😔 थोडा त्रास होतोय</button>
        </div>
      </div>

      <div class="card" style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;">
        <div>
          <strong>तुमच्या संपूर्ण आरोग्याचा सारांश रिपोर्ट हवा आहे का?</strong>
          <div class="muted">तुमचे वय, वजन व सर्व नोंदी एका पानावर (PDF) मिळवा.</div>
        </div>
        <button type="button" class="btn btn-accent" id="qa-pdf">📄 आरोग्य सारांश रिपोर्ट घ्या</button>
      </div>
    `;

    document.getElementById("qa-cycle").onclick = () => go("cycles");
    document.getElementById("qa-sym").onclick = () => go("symptoms");
    document.getElementById("qa-ai").onclick = () => go("assistant");
    document.getElementById("qa-food").onclick = () => go("nutrition");
    document.getElementById("qa-pdf").onclick = () => go("progress");
    document.getElementById("qa-progress-link").onclick = () => go("progress");
    document.getElementById("btn-save-habits").onclick = async () => {
      const count = document.querySelectorAll(".rec-habit:checked").length;
      await api("/api/checkins", {
        method: "POST",
        body: JSON.stringify({
          mood_score: count >= 3 ? 5 : 3,
          energy_score: count >= 3 ? 4 : 3,
          stress_score: 2,
          sleep_hours: 7.5,
          water_glasses: count >= 3 ? 8 : 5,
          activity_minutes: count >= 2 ? 30 : 10,
          notes: `PCOS नियम पूर्ण: ${count}/4`,
        }),
      });
      toast(`छान ताई! आज ${count}/4 सवयी पूर्ण केल्या 👍`, "success");
      renderDashboard();
    };

    document.querySelectorAll(".mood-btn").forEach((btn) => {
      btn.onclick = async () => {
        await api("/api/checkins", {
          method: "POST",
          body: JSON.stringify({
            mood_score: Number(btn.dataset.mood),
            energy_score: Number(btn.dataset.energy),
            stress_score: Number(btn.dataset.stress),
            sleep_hours: 7.5,
            water_glasses: 7,
            activity_minutes: 20,
            notes: btn.textContent.trim(),
          }),
        });
        toast("आजची नोंद जतन झाली! 👍", "success");
      };
    });
  }

  async function renderCycles() {
    document.getElementById("page-title").textContent = t("nav.cycles");
    const data = await api("/api/cycles");
    const predHtml = data.prediction
      ? `<div class="notice-box">
          <strong>${t("cycles.estWindow")}</strong> ${data.prediction.window_start} ते ${data.prediction.window_end} (सरासरी: ${data.prediction.average_cycle_length} दिवस)<br/>
          <small>${t("cycles.needTwo")}</small>
        </div>`
      : `<div class="disclaimer-box">${t("cycles.needTwo")}</div>`;

    let selectedFlow = "moderate";
    let selectedCramps = 2;

    document.getElementById("app-content").innerHTML = `
      ${predHtml}
      <div class="grid-2">
        <div class="card">
          <h3>${t("cycles.logTitle")}</h3>
          <form id="cycle-form">
            <div class="grid-2">
              <div class="form-group"><label>${t("cycles.startDate")}</label><input type="date" name="start_date" id="cyc-start-input" required /></div>
              <div class="form-group"><label>${t("cycles.endDate")} <small class="muted">(आपोआप ४ दिवस)</small></label><input type="date" name="end_date" id="cyc-end-input" /></div>
            </div>
            <div class="form-group">
              <label>${t("cycles.flowLevel")}</label>
              <div class="pill-row" id="flow-pills">
                <button type="button" class="sev-pill" data-flow="spotting">${t("cycles.flowSpotting")}</button>
                <button type="button" class="sev-pill" data-flow="light">${t("cycles.flowLight")}</button>
                <button type="button" class="sev-pill active" data-flow="moderate">${t("cycles.flowModerate")}</button>
                <button type="button" class="sev-pill" data-flow="heavy">${t("cycles.flowHeavy")}</button>
              </div>
            </div>
            <div class="form-group">
              <label>पोटदुखी / त्रास किती आहे?</label>
              <div class="pill-row" id="cramp-pills">
                <button type="button" class="sev-pill" data-cramps="0">अजिबात नाही</button>
                <button type="button" class="sev-pill active" data-cramps="2">थोडा</button>
                <button type="button" class="sev-pill" data-cramps="3">मध्यम</button>
                <button type="button" class="sev-pill" data-cramps="5">खूप जास्त</button>
              </div>
            </div>
            <div class="form-group"><label>${t("dash.notesLabel")}</label><input type="text" name="pain_notes" placeholder="${t("cycles.notesPh")}" /></div>
            <button type="submit" class="btn btn-primary full-width">${t("cycles.saveCycle")}</button>
          </form>
        </div>
        <div class="card">
          <h3>${t("cycles.calTitle")}</h3>
          <div id="cycle-calendar"></div>
        </div>
      </div>
      <div class="grid-2" style="margin-top:18px;">
        <div class="card"><h3>${t("cycles.chartTitle")}</h3><div id="cycle-length-chart"></div></div>
        <div class="card">
          <h3>${t("cycles.historyTitle")}</h3>
          <div class="table-wrap">
            <table>
              <thead><tr><th>सुरुवात</th><th>शेवट</th><th>प्रवाह</th><th>वेदना</th><th>अंतर</th><th></th></tr></thead>
              <tbody>
                ${data.cycles.map((c) => `
                  <tr>
                    <td>${c.start_date}</td>
                    <td>${c.end_date || "—"}</td>
                    <td>${c.flow_level}</td>
                    <td>${c.cramps_severity}/5</td>
                    <td>${c.cycle_length_days ? `${c.cycle_length_days}` : "—"}</td>
                    <td><button class="btn btn-danger btn-sm del-cycle" data-id="${c.id}">✕</button></td>
                  </tr>
                `).join("")}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    `;

    window.PCOSCharts.renderPeriodCalendar("cycle-calendar", data.cycles, data.prediction);
    const chartItems = data.cycles.filter((c) => c.cycle_length_days).slice(0, 8).reverse().map((c) => ({ label: c.start_date.slice(5), value: c.cycle_length_days }));
    window.PCOSCharts.renderBarChart("cycle-length-chart", chartItems, "#D93848", " दिवस", "अंतर (दिवस)", "पाळीची तारीख");

    const startInp = document.getElementById("cyc-start-input");
    const endInp = document.getElementById("cyc-end-input");
    startInp.addEventListener("change", () => {
      if (!startInp.value) return;
      const d = new Date(startInp.value + "T00:00:00");
      d.setDate(d.getDate() + 4);
      endInp.value = d.toISOString().slice(0, 10);
    });

    document.querySelectorAll("#flow-pills .sev-pill").forEach((b) => {
      b.onclick = () => {
        document.querySelectorAll("#flow-pills .sev-pill").forEach((x) => x.classList.remove("active"));
        b.classList.add("active");
        selectedFlow = b.dataset.flow;
      };
    });
    document.querySelectorAll("#cramp-pills .sev-pill").forEach((b) => {
      b.onclick = () => {
        document.querySelectorAll("#cramp-pills .sev-pill").forEach((x) => x.classList.remove("active"));
        b.classList.add("active");
        selectedCramps = Number(b.dataset.cramps);
      };
    });

    document.getElementById("cycle-form").onsubmit = async (e) => {
      e.preventDefault();
      const fd = new FormData(e.target);
      try {
        await api("/api/cycles", {
          method: "POST",
          body: JSON.stringify({
            start_date: fd.get("start_date"),
            end_date: fd.get("end_date") || null,
            flow_level: selectedFlow,
            cramps_severity: selectedCramps,
            pain_notes: fd.get("pain_notes"),
          }),
        });
        toast("पाळीची नोंद झाली!", "success");
        renderCycles();
      } catch (err) {
        toast(err.message, "error");
      }
    };
    document.querySelectorAll(".del-cycle").forEach((b) => {
      b.onclick = async () => {
        await api(`/api/cycles/${b.dataset.id}`, { method: "DELETE" });
        renderCycles();
      };
    });
  }

  async function renderSymptoms() {
    document.getElementById("page-title").textContent = t("nav.symptoms");
    const logs = await api("/api/symptoms");
    const SYM_ICONS = {
      acne: "✨", hair_fall: "💇‍♀️", facial_hair: "🌸", weight_changes: "⚖️",
      bloating: "🫧", fatigue: "😴", mood_changes: "💭", sleep_problems: "🌙",
      headaches: "🤕", period_irregularities: "🗓️", other: "➕",
    };
    let chosenSeverity = 3;

    document.getElementById("app-content").innerHTML = `
      <div class="card" style="margin-bottom:18px;">
        <h3 style="margin:0 0 6px;">फक्त एका क्लिकवर तुमचा त्रास (लक्षण) नोंदवा</h3>
        <p class="muted" style="margin:0 0 10px;">१. आधी त्रास किती आहे ते निवडा, आणि २. खालीलपैकी कोणत्याही एका बॉक्सवर क्लिक करा — लगेच नोंद होईल:</p>
        <div class="pill-row" id="sym-sev-pills">
          <button type="button" class="sev-pill" data-sev="2">थोडा त्रास</button>
          <button type="button" class="sev-pill active" data-sev="3">मध्यम त्रास</button>
          <button type="button" class="sev-pill" data-sev="5">खूप जास्त त्रास</button>
        </div>
        <div class="tap-grid" id="sym-block-grid">
          ${SYMPTOM_TYPES.map((s) => `
            <button type="button" class="tap-block sym-tap-btn" data-type="${s}">
              <span class="tap-block-icon">${SYM_ICONS[s] || "🩺"}</span>
              <span>${t("symptoms.labels." + s)}</span>
            </button>
          `).join("")}
        </div>
        <div id="custom-sym-bar" class="hidden" style="margin-top:12px;display:flex;gap:8px;">
          <input type="text" id="custom-sym-input" placeholder="इतर त्रासाचे नाव लिहा..." />
          <button type="button" class="btn btn-primary" id="btn-save-custom-sym">${t("saveBtn")}</button>
        </div>
        <div style="margin-top:14px;display:flex;gap:8px;flex-wrap:wrap;">
          <button type="button" class="btn btn-accent" id="btn-sym-to-diet">🥗 या त्रासानुसार काय खावे?</button>
          <button type="button" class="btn btn-secondary" id="btn-sym-to-yoga">🧘‍♀️ योगा फोटो पहा</button>
        </div>
      </div>

      <div class="grid-2">
        <div class="card"><h3>${t("symptoms.chartTitle")}</h3><div id="symptom-trend-chart"></div></div>
        <div class="card">
          <h3>${t("symptoms.timelineTitle")}</h3>
          <div class="table-wrap">
            <table>
              <thead><tr><th>तारीख</th><th>लक्षण</th><th>तीव्रता</th><th></th></tr></thead>
              <tbody>
                ${logs.slice(0, 8).map((s) => `
                  <tr>
                    <td>${s.log_date}</td>
                    <td><span class="tag">${s.custom_label || t("symptoms.labels." + s.symptom_type) || s.symptom_type}</span></td>
                    <td>${s.severity}/5</td>
                    <td><button class="btn btn-danger btn-sm del-sym" data-id="${s.id}">✕</button></td>
                  </tr>
                `).join("")}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    `;

    document.querySelectorAll("#sym-sev-pills .sev-pill").forEach((b) => {
      b.onclick = () => {
        document.querySelectorAll("#sym-sev-pills .sev-pill").forEach((x) => x.classList.remove("active"));
        b.classList.add("active");
        chosenSeverity = Number(b.dataset.sev);
      };
    });

    async function saveSymBlock(type, customLabel = "") {
      const res = await api("/api/symptoms", {
        method: "POST",
        body: JSON.stringify({
          symptom_type: type,
          custom_label: customLabel,
          severity: chosenSeverity,
          notes: "ब्लॉक क्लिक नोंद",
        }),
      });
      toast(`नोंद झाली! आहारात "${res.suggested_dish}" जोडले 🥗`, "success");
      renderSymptoms();
    }

    document.querySelectorAll(".sym-tap-btn").forEach((b) => {
      b.onclick = () => {
        const stype = b.dataset.type;
        if (stype === "other") {
          const bar = document.getElementById("custom-sym-bar");
          bar.classList.remove("hidden");
          document.getElementById("custom-sym-input").focus();
        } else {
          saveSymBlock(stype);
        }
      };
    });
    document.getElementById("btn-save-custom-sym").onclick = () => {
      const val = document.getElementById("custom-sym-input").value.trim();
      if (val) saveSymBlock("other", val);
    };

    document.getElementById("btn-sym-to-diet").onclick = () => { state.view = "nutrition"; renderSidebar(); renderCurrentView(); };
    document.getElementById("btn-sym-to-yoga").onclick = () => { state.view = "fitness"; renderSidebar(); renderCurrentView(); };

    const pts = logs.slice(0, 10).reverse().map((s) => ({ label: s.log_date.slice(5), value: s.severity }));
    window.PCOSCharts.renderTrendLine("symptom-trend-chart", pts, "#7656C8", 5);

    document.querySelectorAll(".del-sym").forEach((b) => {
      b.onclick = async () => {
        await api(`/api/symptoms/${b.dataset.id}`, { method: "DELETE" });
        renderSymptoms();
      };
    });
  }

  async function renderAssistant() {
    document.getElementById("page-title").textContent = t("nav.assistant");
    const starters = {
      mr: [
        "PCOS म्हणजे काय?",
        "PCOD आणि PCOS मध्ये काय फरक आहे?",
        "पाळी अनियमित का होते?",
        "PCOS कमी कसा करावा?",
        "महाराष्ट्रीयन जेवण कसे असावे?",
        "दवाखान्यात कधी जावे?"
      ],
      hi: ["PCOS क्या है?", "PCOD और PCOS में क्या अंतर है?", "पीरियड्स अनियमित क्यों होते हैं?", "PCOS कम कैसे करें?", "भारतीय भोजन कैसा होना चाहिए?", "डॉक्टर के पास कब जाएं?"],
      en: ["What is PCOS?", "Difference between PCOD and PCOS", "Why are periods irregular?", "How to manage PCOS?", "Suggest Maharashtrian meals", "When should I visit a clinic?"],
    }[state.lang];

    document.getElementById("app-content").innerHTML = `
      <div class="disclaimer-box">${t("globalDisclaimer")}</div>
      <div class="grid-2">
        <div class="card">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;gap:8px;flex-wrap:wrap;">
            <h3 style="margin:0;">${t("ai.title")}</h3>
            <label class="checkbox-row" style="margin:0;font-size:0.82rem;">
              <input type="checkbox" id="chk-ai-ctx" checked /> ${t("ai.useContext")}
            </label>
          </div>
          <div class="tap-grid" style="grid-template-columns:repeat(auto-fill,minmax(160px,1fr));margin-bottom:12px;">
            ${starters.map((q) => `<button type="button" class="tap-block starter-q" style="padding:10px;font-size:0.86rem;">💬 ${q}</button>`).join("")}
          </div>
          <div class="chat-box" id="ai-chat-box">
            ${state.chatHistory.length ? state.chatHistory.map((m) => `<div class="chat-msg ${m.role}">${m.html}</div>`).join("") : `<div class="chat-msg ai">${t("ai.welcome")}</div>`}
          </div>
          <form id="ai-chat-form" style="display:flex;gap:8px;margin-top:10px;">
            <input type="text" id="ai-input" required placeholder="${t("ai.inputPh")}" />
            <button type="submit" class="btn btn-primary">${t("askBtn")}</button>
          </form>
        </div>

        <div class="card">
          <h3>माझा वैयक्तिक आरोग्य सारांश</h3>
          <p class="muted">तुमच्या नोंदवलेल्या पाळी, लक्षणे आणि पुढच्या भेटीसाठीचे प्रश्न येथे पहा.</p>
          <button class="btn btn-accent" id="btn-gen-doc-prep">आरोग्य सारांश तयार करा</button>
          <div id="doc-prep-output" style="margin-top:14px;"></div>
        </div>
      </div>
    `;

    async function sendQuestion(text) {
      state.chatHistory.push({ role: "user", html: text });
      renderAssistant();
      try {
        const res = await api("/api/ai/chat", {
          method: "POST",
          body: JSON.stringify({
            message: text,
            language: state.lang,
            include_personal_context: document.getElementById("chk-ai-ctx")?.checked ?? true,
          }),
        });
        const html = `
          <div>${res.reply.replace(/\n\n/g, "<br/><br/>")}</div>
          ${res.personal_context ? `<div class="notice-box" style="margin:8px 0;">${res.personal_context}</div>` : ""}
          <div class="muted" style="font-size:0.78rem;margin-top:6px;">${res.sources.join(" • ")}</div>
          <div class="muted" style="font-size:0.78rem;margin-top:4px;"><em>${res.disclaimer}</em></div>
        `;
        state.chatHistory.push({ role: "ai", html });
        renderAssistant();
        const box = document.getElementById("ai-chat-box");
        if (box) box.scrollTop = box.scrollHeight;
      } catch (err) {
        toast(err.message, "error");
      }
    }

    document.querySelectorAll(".starter-q").forEach((b) => { b.onclick = () => sendQuestion(b.textContent.replace(/^💬\s*/, "")); });
    document.getElementById("ai-chat-form").onsubmit = (e) => {
      e.preventDefault();
      const val = document.getElementById("ai-input").value.trim();
      if (val) sendQuestion(val);
    };
    document.getElementById("btn-gen-doc-prep").onclick = async () => {
      const res = await api("/api/ai/doctor-prep", {
        method: "POST",
        body: JSON.stringify({ language: state.lang, visit_reason: "PCOS Follow-up" }),
      });
      document.getElementById("doc-prep-output").innerHTML = `
        <div class="notice-box">
          <strong>${t("cycles.historyTitle")}:</strong><br/>${res.cycle_summary.join("<br/>") || "—"}<br/><br/>
          <strong>${t("symptoms.timelineTitle")}:</strong><br/>${res.symptom_summary.join("<br/>") || "—"}<br/><br/>
          <ul style="margin:6px 0;padding-left:18px;">${res.questions_for_doctor.map((q) => `<li>${q}</li>`).join("")}</ul>
        </div>
      `;
    };
  }

  async function renderNutrition() {
    document.getElementById("page-title").textContent = t("nav.nutrition");
    const [recDiet, catalog, planner, grocery] = await Promise.all([
      api("/api/nutrition/recommended"),
      api("/api/nutrition/catalog"),
      api("/api/nutrition/planner"),
      api("/api/nutrition/grocery-list"),
    ]);

    document.getElementById("app-content").innerHTML = `
      <div class="card" style="margin-bottom:18px;border-left:5px solid var(--primary);background:linear-gradient(135deg,#F3EEFC 0%,#FFFFFF 100%);">
        <h3 style="margin:0 0 6px;">🍲 तुमच्या त्रासानुसार खास सुचवलेला आहार</h3>
        <p class="muted" style="margin:0 0 12px;">तुमच्या नोंदवलेल्या लक्षणांवरून (${recDiet.based_on_symptoms.join(", ")}):</p>
        <div class="grid-2">
          ${recDiet.recommendations.map((r) => `
            <div class="card" style="box-shadow:none;">
              <span class="tag">${r.symptom_mr}</span>
              <h4 style="margin:8px 0 4px;">${r.meal.dish_mr}</h4>
              <p class="muted" style="margin:0 0 8px;">${r["tip_" + state.lang] || r.tip_mr}</p>
              <button class="btn btn-secondary btn-sm add-cat-meal" data-dish="${r.meal.dish_mr}" data-slot="${r.meal.slot}" data-diet="veg">${t("nutrition.addMonday")}</button>
            </div>
          `).join("")}
        </div>
        <small class="muted" style="display:block;margin-top:8px;">${recDiet.note_mr}</small>
      </div>
      <div class="notice-box">${t("nutrition.banner")}</div>
      <div class="grid-2">
        <div class="card">
          <h3>${t("nutrition.plannerTitle")}</h3>
          <form id="meal-form">
            <div class="grid-2">
              <div class="form-group">
                <label>${t("nutrition.day")}</label>
                <select name="day_of_week">${["सोमवार", "मंगळवार", "बुधवार", "गुरुवार", "शुक्रवार", "शनिवार", "रविवार"].map((d) => `<option>${d}</option>`).join("")}</select>
              </div>
              <div class="form-group">
                <label>${t("nutrition.slot")}</label>
                <select name="meal_slot">
                  <option value="breakfast">${t("nutrition.breakfast")}</option>
                  <option value="lunch">${t("nutrition.lunch")}</option>
                  <option value="snack">${t("nutrition.snack")}</option>
                  <option value="dinner">${t("nutrition.dinner")}</option>
                </select>
              </div>
            </div>
            <div class="grid-2">
              <div class="form-group"><label>${t("nutrition.dish")}</label><input type="text" name="dish_name" required placeholder="${t("nutrition.dishPh")}" /></div>
              <div class="form-group"><label>${t("records.type")}</label><select name="diet_type"><option value="veg">${t("nutrition.veg")}</option><option value="non_veg">${t("nutrition.nonVeg")}</option></select></div>
            </div>
            <button type="submit" class="btn btn-primary">${t("addBtn")}</button>
          </form>
          <div style="margin-top:14px;">
            ${planner.map((m) => `<div style="display:flex;justify-content:space-between;padding:7px 0;border-bottom:1px solid var(--border);"><span><strong>${m.day_of_week} (${m.meal_slot}):</strong> ${m.dish_name}</span><button class="btn btn-danger btn-sm del-meal" data-id="${m.id}">✕</button></div>`).join("")}
          </div>
        </div>

        <div class="card">
          <h3>${t("nutrition.groceryTitle")}</h3>
          <ul style="padding-left:18px;columns:2;">${grocery.items.map((i) => `<li>${i}</li>`).join("")}</ul>
          <hr style="border:none;border-top:1px solid var(--border);margin:14px 0;" />
          <h4>${t("nutrition.hydrationTitle")}</h4>
          <p class="muted">${t("nutrition.hydrationDesc")}</p>
        </div>
      </div>

      <div class="card" style="margin-top:18px;">
        <h3>${t("nutrition.catalogTitle")}</h3>
        <div class="grid-3" style="margin-top:10px;">
          ${catalog.map((c) => `
            <div class="card" style="box-shadow:none;">
              <div style="display:flex;justify-content:space-between;gap:6px;">
                <span class="tag">${c.slot}</span>
                <span class="tag tag-accent">${c.diet_type === "veg" ? t("nutrition.veg") : t("nutrition.nonVeg")}</span>
              </div>
              <h4 style="margin:8px 0 4px;">${c.dish}</h4>
              <p class="muted" style="margin:0 0 8px;">${c.note}</p>
              <button class="btn btn-secondary btn-sm add-cat-meal" data-dish="${c.dish}" data-slot="${c.slot}" data-diet="${c.diet_type}">${t("nutrition.addMonday")}</button>
            </div>
          `).join("")}
        </div>
      </div>
    `;

    document.getElementById("meal-form").onsubmit = async (e) => {
      e.preventDefault();
      const fd = new FormData(e.target);
      await api("/api/nutrition/planner", {
        method: "POST",
        body: JSON.stringify({ day_of_week: fd.get("day_of_week"), meal_slot: fd.get("meal_slot"), dish_name: fd.get("dish_name"), diet_type: fd.get("diet_type") }),
      });
      toast("जेवण जोडले!", "success");
      renderNutrition();
    };
    document.querySelectorAll(".add-cat-meal").forEach((b) => {
      b.onclick = async () => {
        await api("/api/nutrition/planner", {
          method: "POST",
          body: JSON.stringify({ day_of_week: "सोमवार", meal_slot: b.dataset.slot, dish_name: b.dataset.dish, diet_type: b.dataset.diet }),
        });
        toast("यादीत जोडले!", "success");
        renderNutrition();
      };
    });
    document.querySelectorAll(".del-meal").forEach((b) => {
      b.onclick = async () => { await api(`/api/nutrition/planner/${b.dataset.id}`, { method: "DELETE" }); renderNutrition(); };
    });
  }

  async function renderFitness() {
    document.getElementById("page-title").textContent = t("nav.fitness");
    const [recYoga, plans, workouts] = await Promise.all([
      api("/api/fitness/recommended"),
      api("/api/fitness/plans"),
      api("/api/fitness/workouts"),
    ]);
    document.getElementById("app-content").innerHTML = `
      <div class="card" style="margin-bottom:18px;border-left:5px solid var(--accent);">
        <h3 style="margin:0 0 6px;">🧘‍♀️ तुमच्या त्रासानुसार खास योगासने (फोटोसह)</h3>
        <p class="muted" style="margin:0 0 12px;">खालील फोटो पाहून रोज फक्त १०–१५ मिनिटे हळूहळू करा:</p>
        <div class="grid-2">
          ${recYoga.yoga_recommendations.map((y) => `
            <div class="card" style="box-shadow:none;">
              <span class="tag">${y.symptom_mr}</span>
              <div style="margin:10px 0;">${(window.YOGA_POSES && window.YOGA_POSES[y.pose_key]) || ""}</div>
              <h4 style="margin:4px 0;">${y.asana_mr}</h4>
              <p class="muted" style="margin:0 0 6px;"><strong>कसे करावे:</strong> ${y.steps_mr}</p>
              <p class="muted" style="margin:0 0 10px;color:var(--accent);"><strong>फायदा:</strong> ${y.benefit_mr}</p>
              <button type="button" class="btn btn-accent btn-sm log-yoga-done" data-title="${y.asana_mr}" data-mins="${y.duration_mins}">मी आज हा योगा केला ✓ (${y.duration_mins} मिनिटे)</button>
            </div>
          `).join("")}
        </div>
      </div>

      <div class="grid-4" style="margin-bottom:18px;">
        ${plans.map((p) => `
          <div class="card">
            <span class="tag">${p.level}</span>
            <h4 style="margin:8px 0 4px;">${p.title}</h4>
            <p class="muted" style="margin:0 0 6px;">${p.schedule}</p>
            <p class="muted" style="font-size:0.82rem;margin:0;">${p.description}</p>
          </div>
        `).join("")}
      </div>
      <div class="grid-2">
        <div class="card">
          <h3>${t("fitness.logTitle")}</h3>
          <form id="workout-form">
            <div class="grid-2">
              <div class="form-group">
                <label>${t("fitness.category")}</label>
                <select name="category">
                  <option value="walking">${t("fitness.walking")}</option>
                  <option value="yoga">${t("fitness.yoga")}</option>
                  <option value="home_workout">${t("fitness.home_workout")}</option>
                  <option value="strength">${t("fitness.strength")}</option>
                </select>
              </div>
              <div class="form-group"><label>${t("symptoms.date")}</label><input type="date" name="workout_date" value="${new Date().toISOString().slice(0, 10)}" /></div>
            </div>
            <div class="form-group"><label>${t("fitness.title")}</label><input type="text" name="title" required placeholder="${t("fitness.titlePh")}" /></div>
            <div class="grid-2">
              <div class="form-group"><label>${t("fitness.duration")}</label><input type="number" name="duration_minutes" min="5" max="240" value="30" /></div>
              <div class="form-group"><label>${t("fitness.intensity")}</label><select name="intensity"><option value="gentle">${t("fitness.gentle")}</option><option value="moderate">${t("fitness.moderate")}</option><option value="vigorous">${t("fitness.vigorous")}</option></select></div>
            </div>
            <button type="submit" class="btn btn-primary">${t("fitness.saveWorkout")}</button>
          </form>
        </div>
        <div class="card">
          <h3>${t("fitness.chartTitle")}</h3>
          <div id="workout-chart"></div>
          <div style="margin-top:12px;">
            ${workouts.slice(0, 6).map((w) => `<div style="padding:6px 0;border-bottom:1px solid var(--border);display:flex;justify-content:space-between;"><span>${w.workout_date} • <strong>${w.title}</strong></span><span class="tag tag-accent">${w.duration_minutes}m</span></div>`).join("")}
          </div>
        </div>
      </div>
    `;
    const items = workouts.slice(0, 7).reverse().map((w) => ({ label: w.workout_date.slice(5), value: w.duration_minutes }));
    window.PCOSCharts.renderBarChart("workout-chart", items, "#2C9C8A", "m");
    document.querySelectorAll(".log-yoga-done").forEach((b) => {
      b.onclick = async () => {
        await api("/api/fitness/workouts", {
          method: "POST",
          body: JSON.stringify({ category: "yoga", title: b.dataset.title, duration_minutes: Number(b.dataset.mins), intensity: "gentle" }),
        });
        toast("छान ताई! योगाची नोंद झाली 👍", "success");
        renderFitness();
      };
    });
    document.getElementById("workout-form").onsubmit = async (e) => {
      e.preventDefault();
      const fd = new FormData(e.target);
      await api("/api/fitness/workouts", {
        method: "POST",
        body: JSON.stringify({ workout_date: fd.get("workout_date"), category: fd.get("category"), title: fd.get("title"), duration_minutes: Number(fd.get("duration_minutes")), intensity: fd.get("intensity") }),
      });
      toast("नोंद जतन झाली!", "success");
      renderFitness();
    };
  }

  async function renderWellness() {
    document.getElementById("page-title").textContent = t("nav.wellness");
    const entries = await api("/api/wellness/journal");
    document.getElementById("app-content").innerHTML = `
      <div class="grid-2">
        <div class="card">
          <h3>${t("wellness.journalTitle")}</h3>
          <form id="journal-form">
            <div class="grid-3">
              <div class="form-group"><label>${t("wellness.mood")}</label><select name="mood"><option value="calm">शांत</option><option value="hopeful">आनंदी</option><option value="tired">दमलेली</option><option value="anxious">काळजी</option></select></div>
              <div class="form-group"><label>${t("wellness.stress")}</label><input type="number" name="stress_level" min="1" max="5" value="2" /></div>
              <div class="form-group"><label>${t("wellness.sleep")}</label><input type="number" step="0.5" name="sleep_hours" value="7.5" /></div>
            </div>
            <div class="form-group"><label>${t("wellness.title")}</label><input type="text" name="title" /></div>
            <div class="form-group"><label>${t("wellness.content")}</label><textarea name="content" rows="3" required></textarea></div>
            <button type="submit" class="btn btn-primary">${t("wellness.saveEntry")}</button>
          </form>
        </div>

        <div class="card" style="text-align:center;">
          <h3>${t("wellness.breathTitle")}</h3>
          <p class="muted">${t("wellness.breathDesc")}</p>
          <div class="breath-circle" id="breath-circle">तयार</div>
          <button type="button" class="btn btn-accent" id="btn-toggle-breath">${t("wellness.startBreath")}</button>
        </div>
      </div>

      <div class="card" style="margin-top:18px;">
        <h3>${t("wellness.recentTitle")}</h3>
        ${entries.map((j) => `
          <div style="padding:10px 0;border-bottom:1px solid var(--border);">
            <div style="display:flex;justify-content:space-between;"><strong>${j.title}</strong><span class="tag">${j.entry_date}</span></div>
            <p class="muted" style="margin:6px 0 0;">${j.content}</p>
          </div>
        `).join("")}
      </div>
    `;

    document.getElementById("journal-form").onsubmit = async (e) => {
      e.preventDefault();
      const fd = new FormData(e.target);
      await api("/api/wellness/journal", {
        method: "POST",
        body: JSON.stringify({ mood: fd.get("mood"), stress_level: Number(fd.get("stress_level")), sleep_hours: Number(fd.get("sleep_hours")), title: fd.get("title") || "डायरी", content: fd.get("content") }),
      });
      toast("नोंद जतन झाली!", "success");
      renderWellness();
    };

    const circle = document.getElementById("breath-circle");
    const btn = document.getElementById("btn-toggle-breath");
    let running = false;
    btn.onclick = () => {
      if (running) {
        clearInterval(state.breathTimer);
        running = false;
        circle.className = "breath-circle";
        circle.textContent = "तयार";
        btn.textContent = t("wellness.startBreath");
        return;
      }
      running = true;
      btn.textContent = t("wellness.stopBreath");
      let phase = 0;
      const runPhase = () => {
        if (phase === 0) { circle.className = "breath-circle inhale"; circle.textContent = "श्वास घ्या (4s)"; }
        else if (phase === 1) { circle.className = "breath-circle inhale"; circle.textContent = "रोखा (7s)"; }
        else { circle.className = "breath-circle exhale"; circle.textContent = "हळू सोडा (8s)"; }
        phase = (phase + 1) % 3;
      };
      runPhase();
      state.breathTimer = setInterval(runPhase, 4000);
    };
  }

  async function renderRecords() {
    document.getElementById("page-title").textContent = t("nav.records");
    const records = await api("/api/records");
    document.getElementById("app-content").innerHTML = `
      <div class="notice-box">${t("records.banner")}</div>
      <div class="grid-2">
        <div class="card">
          <h3>${t("records.uploadTitle")}</h3>
          <form id="record-form">
            <div class="grid-2">
              <div class="form-group">
                <label>${t("records.type")}</label>
                <select name="report_type">
                  <option value="hormone">${t("records.hormone")}</option>
                  <option value="blood">${t("records.blood")}</option>
                  <option value="ultrasound">${t("records.ultrasound")}</option>
                  <option value="other">${t("records.other")}</option>
                </select>
              </div>
              <div class="form-group"><label>${t("records.date")}</label><input type="date" name="report_date" required value="${new Date().toISOString().slice(0, 10)}" /></div>
            </div>
            <div class="form-group"><label>${t("records.title")}</label><input type="text" name="title" required placeholder="${t("records.titlePh")}" /></div>
            <div class="form-group"><label>${t("records.obs")}</label><textarea name="observations" rows="2" placeholder="${t("records.obsPh")}"></textarea></div>
            <div class="form-group"><label>${t("records.file")}</label><input type="file" name="file" accept=".pdf,.png,.jpg,.jpeg" /></div>
            <button type="submit" class="btn btn-primary">${t("records.saveRec")}</button>
          </form>
        </div>

        <div class="card">
          <h3>${t("records.listTitle")}</h3>
          ${records.length ? records.map((r) => `
            <div style="padding:10px 0;border-bottom:1px solid var(--border);">
              <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;">
                <div><strong>${r.title}</strong> <span class="tag">${r.report_type}</span><br/><small class="muted">${r.report_date}</small></div>
                <div style="display:flex;gap:6px;">
                  <button class="btn btn-secondary btn-sm sum-rec" data-id="${r.id}">${t("records.aiSum")}</button>
                  ${r.has_file ? `<button class="btn btn-ghost btn-sm dl-rec" data-id="${r.id}" data-name="${r.file_name}">${t("records.download")}</button>` : ""}
                  <button class="btn btn-danger btn-sm del-rec" data-id="${r.id}">✕</button>
                </div>
              </div>
              <p class="muted" style="margin:6px 0 0;">${r.observations || "—"}</p>
            </div>
          `).join("") : `<p class="muted">—</p>`}
          <div id="rec-ai-summary" style="margin-top:12px;"></div>
        </div>
      </div>
    `;

    document.getElementById("record-form").onsubmit = async (e) => {
      e.preventDefault();
      await api("/api/records", { method: "POST", body: new FormData(e.target) });
      toast("रिपोर्ट सुरक्षित जतन झाला!", "success");
      renderRecords();
    };
    document.querySelectorAll(".sum-rec").forEach((b) => {
      b.onclick = async () => {
        const res = await api(`/api/ai/summarize-record/${b.dataset.id}?language=${state.lang}`, { method: "POST" });
        document.getElementById("rec-ai-summary").innerHTML = `<div class="notice-box">${res.summary}<br/><small>${res.disclaimer}</small></div>`;
      };
    });
    document.querySelectorAll(".dl-rec").forEach((b) => {
      b.onclick = async () => {
        const res = await api(`/api/records/${b.dataset.id}/download`);
        const blob = await res.blob();
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a"); a.href = url; a.download = b.dataset.name || "report"; a.click();
        URL.revokeObjectURL(url);
      };
    });
    document.querySelectorAll(".del-rec").forEach((b) => {
      b.onclick = async () => { await api(`/api/records/${b.dataset.id}`, { method: "DELETE" }); renderRecords(); };
    });
  }

  async function renderProgress() {
    document.getElementById("page-title").textContent = t("nav.progress");
    const [tl, goals, symptoms, cyclesData] = await Promise.all([
      api("/api/progress/timeline"),
      api("/api/goals"),
      api("/api/symptoms"),
      api("/api/cycles"),
    ]);

    const symPts = symptoms.slice(0, 10).reverse().map((s) => ({ label: s.log_date.slice(5), value: s.severity }));
    const cycItems = (cyclesData.cycles || []).filter((c) => c.cycle_length_days).slice(0, 6).reverse().map((c) => ({ label: c.start_date.slice(5), value: c.cycle_length_days }));

    const hp = (state.user && state.user.health_profile) || {};
    document.getElementById("app-content").innerHTML = `
      <div class="card" style="margin-bottom:18px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;">
        <div>
          <h3 style="margin:0;">${t("progress.bannerTitle")}</h3>
          <p class="muted" style="margin:4px 0 0;">${t("progress.bannerDesc")}</p>
          <div style="margin-top:8px;display:flex;gap:10px;flex-wrap:wrap;">
            <span class="tag">👤 नाव: ${state.user ? state.user.full_name : ""}</span>
            <span class="tag tag-accent">🎂 वय: ${hp.age ? hp.age + " वर्षे" : "नोंदलेले नाही"}</span>
            <span class="tag tag-accent">⚖️ वजन: ${hp.weight_kg ? hp.weight_kg + " kg" : "नोंदलेले नाही"}</span>
          </div>
        </div>
        <button class="btn btn-primary" id="btn-download-pdf">${t("progress.downloadPdf")}</button>
      </div>

      <div class="card" style="margin-bottom:18px;">
        <h3 style="margin:0 0 10px;">✨ तुमचा प्रगती प्रवास (आधी आणि नंतर)</h3>
        <div class="before-after-wrap">
          <img src="/static/images/before_after_progress.jpg" alt="आधी आणि नंतरचा आरोग्य प्रवास" class="before-after-img" />
          <div class="before-after-captions">
            <div class="notice-box" style="margin:0;border-left-color:var(--warning);background:#FFF9EC;">
              <strong>⬅️ आधी:</strong> थकवा, अनियमित पाळी आणि ताण.
            </div>
            <div class="notice-box" style="margin:0;border-left-color:var(--accent);background:var(--accent-soft);">
              <strong>➡️ नंतर:</strong> संतुलित घरगुती जेवण, चालणे आणि शांत मन!
            </div>
          </div>
        </div>
      </div>

      <div class="grid-2" style="margin-bottom:18px;">
        <div class="card">
          <h3>📉 त्रास / लक्षणे कमी होत आहेत का?</h3>
          <p class="muted" style="margin:0 0 8px;">रेषा खाली जात असेल तर त्रास कमी होत आहे.</p>
          <div id="prog-sym-chart"></div>
        </div>
        <div class="card">
          <h3>🗓️ पाळीतील अंतर (दिवस)</h3>
          <p class="muted" style="margin:0 0 8px;">दर महिन्याला पाळी किती दिवसांनी येते ते पहा.</p>
          <div id="prog-cyc-chart"></div>
        </div>
      </div>

      <div class="grid-2">
        <div class="card">
          <h3>${t("progress.goalsTitle")}</h3>
          <form id="goal-form" style="display:flex;gap:8px;margin-bottom:12px;">
            <input type="text" name="title" required placeholder="${t("progress.goalPh")}" />
            <input type="text" name="target_value" placeholder="${t("progress.targetPh")}" style="max-width:120px;" />
            <button type="submit" class="btn btn-accent">${t("addBtn")}</button>
          </form>
          ${goals.map((g) => `
            <div style="display:flex;justify-content:space-between;align-items:center;padding:8px 0;border-bottom:1px solid var(--border);">
              <span><strong>${g.title}</strong> <small class="muted">(${g.target_value || ""})</small></span>
              <button class="btn btn-sm ${g.status === "achieved" ? "btn-accent" : "btn-ghost"} toggle-goal" data-id="${g.id}" data-status="${g.status}">
                ${g.status === "achieved" ? t("progress.achieved") : t("progress.markDone")}
              </button>
            </div>
          `).join("")}
        </div>

        <div class="card">
          <h3>${t("progress.timelineTitle")}</h3>
          ${tl.timeline.map((ev) => `
            <div style="padding:8px 0;border-bottom:1px solid var(--border);">
              <span class="tag">${ev.date}</span>
              <div style="margin-top:4px;"><strong>${ev.title}</strong></div>
              <div class="muted">${ev.detail}</div>
            </div>
          `).join("")}
        </div>
      </div>
    `;
    document.getElementById("btn-download-pdf").onclick = async () => {
      const res = await api("/api/progress/report.pdf");
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a"); a.href = url; a.download = "PCOS_CARE_Health_Summary.pdf"; a.click();
      URL.revokeObjectURL(url);
    };
    window.PCOSCharts.renderTrendLine("prog-sym-chart", symPts, "#2C9C8A", 5);
    window.PCOSCharts.renderBarChart("prog-cyc-chart", cycItems, "#7656C8", " दिवस", "अंतर (दिवस)", "पाळीची तारीख");
    document.getElementById("goal-form").onsubmit = async (e) => {
      e.preventDefault();
      const fd = new FormData(e.target);
      await api("/api/goals", { method: "POST", body: JSON.stringify({ title: fd.get("title"), target_value: fd.get("target_value") }) });
      renderProgress();
    };
    document.querySelectorAll(".toggle-goal").forEach((b) => {
      b.onclick = async () => {
        const next = b.dataset.status === "achieved" ? "active" : "achieved";
        await api(`/api/goals/${b.dataset.id}`, { method: "PATCH", body: JSON.stringify({ status: next }) });
        renderProgress();
      };
    });
  }

  async function renderLearn() {
    document.getElementById("page-title").textContent = t("nav.learn");
    const articles = await api("/api/learn/articles");
    const myths = articles.filter((a) => a.is_myth_fact);
    const guides = articles.filter((a) => !a.is_myth_fact);

    document.getElementById("app-content").innerHTML = `
      <div class="card" style="margin-bottom:18px;">
        <h3>गैरसमज आणि सत्य (Myths vs Facts)</h3>
        <div class="grid-2" style="margin-top:10px;">
          ${myths.map((m) => `
            <div class="card" style="box-shadow:none;background:var(--bg);">
              <p style="margin:0 0 6px;color:var(--danger);"><strong>गैरसमज:</strong> ${m["myth_" + state.lang] || m.myth_mr}</p>
              <p style="margin:0;color:var(--accent);"><strong>सत्य:</strong> ${m["fact_" + state.lang] || m.fact_mr}</p>
              <small class="muted">${m.reviewed_by} (${m.reviewed_at})</small>
            </div>
          `).join("")}
        </div>
      </div>

      <div class="grid-2">
        ${guides.map((a) => `
          <div class="card">
            <h3 style="margin-top:0;">${a["title_" + state.lang] || a.title_mr}</h3>
            <p class="muted">${a["body_" + state.lang] || a.body_mr}</p>
            <small class="muted">✓ ${a.reviewed_by} • ${a.reviewed_at}</small>
          </div>
        `).join("")}
      </div>
    `;
  }

  async function renderReminders() {
    document.getElementById("page-title").textContent = t("nav.reminders");
    const items = await api("/api/reminders");
    document.getElementById("app-content").innerHTML = `
      <div class="disclaimer-box">${t("reminders.banner")}</div>
      <div class="grid-2">
        <div class="card">
          <h3>${t("reminders.createTitle")}</h3>
          <form id="reminder-form">
            <div class="grid-2">
              <div class="form-group">
                <label>${t("reminders.type")}</label>
                <select name="reminder_type">
                  <option value="period">${t("nav.cycles")}</option>
                  <option value="checkin">${t("dash.checkinTitle")}</option>
                  <option value="water">पाणी</option>
                  <option value="exercise">${t("nav.fitness")}</option>
                  <option value="medicine">डॉक्टरांचे औषध</option>
                  <option value="appointment">डॉक्टरांची भेट</option>
                </select>
              </div>
              <div class="form-group"><label>${t("reminders.time")}</label><input type="time" name="schedule_time" value="09:00" /></div>
            </div>
            <div class="form-group"><label>${t("reminders.title")}</label><input type="text" name="title" required placeholder="${t("reminders.titlePh")}" /></div>
            <div class="form-group"><label>${t("reminders.freq")}</label><select name="frequency"><option value="daily">${t("reminders.daily")}</option><option value="weekly">${t("reminders.weekly")}</option><option value="monthly">${t("reminders.monthly")}</option><option value="once">${t("reminders.once")}</option></select></div>
            <button type="submit" class="btn btn-primary">${t("saveBtn")}</button>
          </form>
        </div>
        <div class="card">
          <h3>${t("reminders.listTitle")}</h3>
          ${items.map((r) => `
            <div style="display:flex;justify-content:space-between;align-items:center;padding:8px 0;border-bottom:1px solid var(--border);">
              <div><strong>${r.title}</strong><br/><small class="muted">${r.schedule_time} (${r.frequency})</small></div>
              <div style="display:flex;gap:6px;">
                <button class="btn btn-sm ${r.is_active ? "btn-accent" : "btn-ghost"} toggle-rem" data-id="${r.id}" data-active="${r.is_active}">${r.is_active ? "चालू" : "बंद"}</button>
                <button class="btn btn-danger btn-sm del-rem" data-id="${r.id}">✕</button>
              </div>
            </div>
          `).join("")}
        </div>
      </div>
    `;
    document.getElementById("reminder-form").onsubmit = async (e) => {
      e.preventDefault();
      const fd = new FormData(e.target);
      await api("/api/reminders", {
        method: "POST",
        body: JSON.stringify({ reminder_type: fd.get("reminder_type"), title: fd.get("title"), schedule_time: fd.get("schedule_time"), frequency: fd.get("frequency") }),
      });
      toast("रिमाइंडर जतन झाला!", "success");
      renderReminders();
    };
    document.querySelectorAll(".toggle-rem").forEach((b) => {
      b.onclick = async () => { await api(`/api/reminders/${b.dataset.id}`, { method: "PATCH", body: JSON.stringify({ is_active: b.dataset.active !== "true" }) }); renderReminders(); };
    });
    document.querySelectorAll(".del-rem").forEach((b) => {
      b.onclick = async () => { await api(`/api/reminders/${b.dataset.id}`, { method: "DELETE" }); renderReminders(); };
    });
  }

  async function renderSettings() {
    document.getElementById("page-title").textContent = t("nav.settings");
    const u = state.user;
    const hp = u.health_profile || {};
    document.getElementById("app-content").innerHTML = `
      <div class="grid-2">
        <div class="card">
          <h3>${t("settings.profileTitle")}</h3>
          <form id="settings-form">
            <div class="form-group"><label>${t("fullNameLabel")}</label><input type="text" name="full_name" value="${u.full_name}" required /></div>
            <div class="grid-2">
              <div class="form-group"><label>वय (वर्षे)</label><input type="number" name="age" value="${hp.age || ""}" min="18" max="100" placeholder="उदा. 25" /></div>
              <div class="form-group"><label>वजन (kg)</label><input type="number" step="0.5" name="weight_kg" value="${hp.weight_kg || ""}" min="25" max="250" placeholder="उदा. 58" /></div>
            </div>
            <div class="form-group">
              <label>भाषा</label>
              <select name="language">
                <option value="mr" ${u.language === "mr" ? "selected" : ""}>मराठी</option>
                <option value="hi" ${u.language === "hi" ? "selected" : ""}>हिंदी</option>
                <option value="en" ${u.language === "en" ? "selected" : ""}>English</option>
              </select>
            </div>
            <button type="submit" class="btn btn-primary">${t("saveBtn")}</button>
          </form>
        </div>

        <div class="card">
          <h3>${t("settings.privacyTitle")}</h3>
          <div class="form-group checkbox-row">
            <input type="checkbox" id="set-consent-ai" ${u.consent_ai_context ? "checked" : ""} />
            <label for="set-consent-ai" style="font-weight:500;">${t("settings.aiConsent")}</label>
          </div>
          <div style="display:flex;gap:10px;flex-wrap:wrap;margin-top:14px;">
            <button class="btn btn-secondary" id="btn-export-json">${t("settings.exportJson")}</button>
            <button class="btn btn-danger" id="btn-delete-account">${t("settings.deleteAcc")}</button>
          </div>
        </div>
      </div>
    `;
    document.getElementById("settings-form").onsubmit = async (e) => {
      e.preventDefault();
      const fd = new FormData(e.target);
      const body = { full_name: fd.get("full_name"), language: fd.get("language") };
      if (fd.get("age")) body.age = Number(fd.get("age"));
      if (fd.get("weight_kg")) body.weight_kg = Number(fd.get("weight_kg"));
      const res = await api("/api/profile", { method: "PUT", body: JSON.stringify(body) });
      state.user = res.user;
      setLanguage(res.user.language);
      toast("माहिती अद्ययावत झाली!", "success");
    };
    document.getElementById("set-consent-ai").onchange = async (e) => {
      const res = await api("/api/profile/consent", { method: "PUT", body: JSON.stringify({ consent_health_data: true, consent_ai_context: e.target.checked }) });
      state.user = res.user;
      toast("संमती जतन झाली", "success");
    };
    document.getElementById("btn-export-json").onclick = async () => {
      const data = await api("/api/profile/export");
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a"); a.href = url; a.download = "pcos_care_personal_data.json"; a.click();
      URL.revokeObjectURL(url);
    };
    document.getElementById("btn-delete-account").onclick = async () => {
      if (!confirm("खाते कायमचे बंद करायचे का?")) return;
      await api("/api/profile", { method: "DELETE" });
      toast("खाते बंद केले.", "info");
      logout();
    };
  }

  async function renderAdmin() {
    document.getElementById("page-title").textContent = t("nav.admin");
    const [analytics, support, articles] = await Promise.all([
      api("/api/admin/analytics"),
      api("/api/admin/support"),
      api("/api/admin/articles"),
    ]);
    const langs = analytics.users_by_language || {};
    document.getElementById("app-content").innerHTML = `
      <div class="notice-box">🛡️ ${analytics.privacy_notice}</div>
      <div class="grid-4" style="margin-bottom:18px;">
        <div class="card"><span class="muted">एकूण युजर्स</span><div class="stat-value">${analytics.total_registered_users}</div><small class="muted">MR: ${langs.mr || 0} • HI: ${langs.hi || 0} • EN: ${langs.en || 0}</small></div>
        <div class="card"><span class="muted">नोंदी / पाळ्या</span><div class="stat-value">${analytics.total_daily_checkins} / ${analytics.total_cycles_logged}</div></div>
        <div class="card"><span class="muted">प्रकाशित लेख</span><div class="stat-value">${analytics.published_articles}</div></div>
        <div class="card"><span class="muted">सपोर्ट संदेश</span><div class="stat-value">${analytics.open_support_requests}</div></div>
      </div>

      <div class="grid-2" style="margin-bottom:18px;">
        <div class="card">
          <h3>नवीन लेख जोडा (EN / MR / HI)</h3>
          <form id="admin-article-form">
            <div class="grid-2">
              <div class="form-group"><label>Slug</label><input type="text" name="slug" required placeholder="sleep-and-pcos" /></div>
              <div class="form-group"><label>Category</label><select name="category"><option value="understanding_pcos">Understanding PCOS</option><option value="nutrition">Nutrition</option><option value="exercise">Exercise</option></select></div>
            </div>
            <div class="form-group"><label>Title (English)</label><input type="text" name="title_en" required /></div>
            <div class="grid-2">
              <div class="form-group"><label>शीर्षक (मराठी)</label><input type="text" name="title_mr" required /></div>
              <div class="form-group"><label>शीर्षक (हिंदी)</label><input type="text" name="title_hi" required /></div>
            </div>
            <div class="form-group"><label>Body (English)</label><textarea name="body_en" rows="2" required></textarea></div>
            <div class="grid-2">
              <div class="form-group"><label>मजकूर (मराठी)</label><textarea name="body_mr" rows="2" required></textarea></div>
              <div class="form-group"><label>विवरण (हिंदी)</label><textarea name="body_hi" rows="2" required></textarea></div>
            </div>
            <button type="submit" class="btn btn-primary">लेख प्रकाशित करा</button>
          </form>
        </div>

        <div class="card">
          <h3>युजर सपोर्ट संदेश</h3>
          ${support.length ? support.map((s) => `
            <div style="padding:8px 0;border-bottom:1px solid var(--border);display:flex;justify-content:space-between;align-items:center;">
              <div><strong>${s.subject}</strong> (${s.email})<br/><small class="muted">${s.message}</small></div>
              ${s.status === "open" ? `<button class="btn btn-accent btn-sm resolve-sup" data-id="${s.id}">पूर्ण</button>` : `<span class="tag tag-accent">पूर्ण</span>`}
            </div>
          `).join("") : `<p class="muted">कोणताही नवीन संदेश नाही.</p>`}
        </div>
      </div>

      <div class="card">
        <h3>प्रकाशित लेख व तपासणी तारीख</h3>
        <div class="table-wrap">
          <table>
            <thead><tr><th>शीर्षक</th><th>तपासणी</th><th>तारीख</th><th></th></tr></thead>
            <tbody>
              ${articles.map((a) => `
                <tr>
                  <td><strong>${a.title_mr || a.title_en}</strong></td>
                  <td>${a.reviewed_by}</td>
                  <td>${a.reviewed_at}</td>
                  <td><button class="btn btn-secondary btn-sm review-today" data-id="${a.id}">आज तपासले</button></td>
                </tr>
              `).join("")}
            </tbody>
          </table>
        </div>
      </div>
    `;
    document.getElementById("admin-article-form").onsubmit = async (e) => {
      e.preventDefault();
      const fd = new FormData(e.target);
      await api("/api/admin/articles", {
        method: "POST",
        body: JSON.stringify({
          slug: fd.get("slug"),
          category: fd.get("category"),
          title_en: fd.get("title_en"),
          title_mr: fd.get("title_mr"),
          title_hi: fd.get("title_hi"),
          summary_en: fd.get("body_en").slice(0, 140),
          summary_mr: fd.get("body_mr").slice(0, 140),
          summary_hi: fd.get("body_hi").slice(0, 140),
          body_en: fd.get("body_en"),
          body_mr: fd.get("body_mr"),
          body_hi: fd.get("body_hi"),
        }),
      });
      toast("लेख प्रकाशित झाला!", "success");
      renderAdmin();
    };
    document.querySelectorAll(".review-today").forEach((b) => {
      b.onclick = async () => {
        const today = new Date().toISOString().slice(0, 10);
        await api(`/api/admin/articles/${b.dataset.id}?reviewed_at=${today}`, { method: "PATCH" });
        renderAdmin();
      };
    });
    document.querySelectorAll(".resolve-sup").forEach((b) => {
      b.onclick = async () => { await api(`/api/admin/support/${b.dataset.id}`, { method: "PATCH" }); renderAdmin(); };
    });
  }

  async function renderCurrentView() {
    clearInterval(state.breathTimer);
    if (!state.user || !state.token) {
      await renderLanding();
      return;
    }
    const routes = {
      onboarding: renderOnboarding,
      dashboard: renderDashboard,
      cycles: renderCycles,
      symptoms: renderSymptoms,
      assistant: renderAssistant,
      nutrition: renderNutrition,
      fitness: renderFitness,
      wellness: renderWellness,
      records: renderRecords,
      progress: renderProgress,
      learn: renderLearn,
      reminders: renderReminders,
      settings: renderSettings,
      admin: renderAdmin,
    };
    const fn = routes[state.view] || renderDashboard;
    try {
      await fn();
      if (state.view !== "dashboard" && state.view !== "onboarding") {
        const content = document.getElementById("app-content");
        const backBtn = document.createElement("button");
        backBtn.type = "button";
        backBtn.className = "btn btn-ghost btn-sm";
        backBtn.style.marginBottom = "12px";
        backBtn.textContent = "← मुख्य पानावर परत जा";
        backBtn.onclick = () => { state.view = "dashboard"; renderSidebar(); renderCurrentView(); };
        content.prepend(backBtn);
      }
    } catch (err) {
      toast(err.message, "error");
    }
  }

  document.querySelectorAll(".lang-btn").forEach((btn) => {
    btn.addEventListener("click", () => setLanguage(btn.dataset.lang));
  });
  document.getElementById("btn-open-login").onclick = showLoginModal;
  document.getElementById("btn-open-signup").onclick = showSignupModal;
  document.getElementById("btn-logout").onclick = logout;
  document.getElementById("btn-open-sidebar").onclick = () => document.getElementById("sidebar").classList.add("open");
  document.getElementById("btn-close-sidebar").onclick = () => document.getElementById("sidebar").classList.remove("open");

  async function init() {
    if (window.PCOSScene3D && window.PCOSScene3D.mountBackground) {
      window.PCOSScene3D.mountBackground("bg-interactive-canvas");
    }
    setLanguage(state.lang);
    if (state.token) {
      try {
        const res = await api("/api/auth/me");
        state.user = res.user;
        state.view = res.user.onboarding_completed ? "dashboard" : "onboarding";
      } catch {
        state.token = "";
        localStorage.removeItem("pcos_token");
      }
    }
    updateShellVisibility();
    renderCurrentView();
  }

  init();
})();
