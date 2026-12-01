window.PCOSScene3D = {
  mount(canvasId, onSelectNode) {
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    const dpr = window.devicePixelRatio || 1;
    const width = canvas.clientWidth || 360;
    const height = canvas.clientHeight || 280;
    canvas.width = width * dpr;
    canvas.height = height * dpr;
    ctx.scale(dpr, dpr);

    const nodes = [
      { label: "🥗 घरगुती आहार", tip: "ज्वारी-बाजरी भाकरी, उसळ, पालेभाजी व ताक घ्या.", lat: 0.35, lon: 0, color: "#2C9C8A" },
      { label: "🧘‍♀️ योगा व चालणे", tip: "रोज ३० मिनिटे चाला व बद्धकोणासन करा.", lat: -0.3, lon: 1.25, color: "#7656C8" },
      { label: "🗓️ पाळीची नोंद", tip: "दर महिन्याची पाळी व त्रास नोंदवा.", lat: 0.45, lon: 2.5, color: "#5D3FA9" },
      { label: "😴 शांत झोप", tip: "रात्री ७–८ तास झोप आणि ५ मिनिटे दीर्घ श्वसन.", lat: -0.35, lon: 3.75, color: "#2C9C8A" },
      { label: "👩‍⚕️ डॉक्टर सल्ला", tip: "तुमच्या नोंदींचा PDF कागद डॉक्टरांना दाखवा.", lat: 0.05, lon: 5.0, color: "#7656C8" },
    ];

    let rotY = 0.4;
    let rotX = 0.2;
    let dragging = false;
    let lastX = 0;
    let lastY = 0;
    let projected = [];

    function project(lat, lon, r) {
      const x0 = r * Math.cos(lat) * Math.sin(lon + rotY);
      const y0 = r * Math.sin(lat);
      const z0 = r * Math.cos(lat) * Math.cos(lon + rotY);

      const y1 = y0 * Math.cos(rotX) - z0 * Math.sin(rotX);
      const z1 = y0 * Math.sin(rotX) + z0 * Math.cos(rotX);

      const fov = 340;
      const scale = fov / (fov - z1);
      return {
        x: width / 2 + x0 * scale,
        y: height / 2 + y1 * scale,
        z: z1,
        scale,
      };
    }

    function draw() {
      ctx.clearRect(0, 0, width, height);
      const cx = width / 2;
      const cy = height / 2;
      const r = Math.min(width, height) * 0.32;

      // Soft 3D Core Sphere
      const grad = ctx.createRadialGradient(cx - r * 0.3, cy - r * 0.3, r * 0.1, cx, cy, r);
      grad.addColorStop(0, "#FFFFFF");
      grad.addColorStop(0.5, "#D9C7FA");
      grad.addColorStop(1, "#7656C8");
      ctx.beginPath();
      ctx.arc(cx, cy, r * 0.62, 0, Math.PI * 2);
      ctx.fillStyle = grad;
      ctx.fill();

      // 3D Latitude / Longitude Wireframe Rings
      ctx.strokeStyle = "rgba(118, 86, 200, 0.22)";
      ctx.lineWidth = 1.2;
      for (let i = 0; i < 4; i++) {
        const ringLon = (i * Math.PI) / 4;
        ctx.beginPath();
        for (let a = 0; a <= Math.PI * 2 + 0.1; a += 0.2) {
          const p = project(a, ringLon, r);
          if (a === 0) ctx.moveTo(p.x, p.y);
          else ctx.lineTo(p.x, p.y);
        }
        ctx.stroke();
      }

      // Project & Sort Nodes by Z-depth
      projected = nodes.map((n, idx) => {
        const p = project(n.lat, n.lon, r * 1.18);
        return { ...n, idx, ...p };
      });
      projected.sort((a, b) => a.z - b.z);

      projected.forEach((p) => {
        const alpha = Math.max(0.35, Math.min(1, (p.z + r) / (2 * r)));
        const radius = 12 * p.scale;

        ctx.save();
        ctx.globalAlpha = alpha;
        ctx.beginPath();
        ctx.moveTo(cx, cy);
        ctx.lineTo(p.x, p.y);
        ctx.strokeStyle = "rgba(118,86,200,0.28)";
        ctx.stroke();

        ctx.beginPath();
        ctx.arc(p.x, p.y, radius, 0, Math.PI * 2);
        ctx.fillStyle = p.color;
        ctx.fill();
        ctx.lineWidth = 2;
        ctx.strokeStyle = "#FFFFFF";
        ctx.stroke();

        ctx.font = `600 ${Math.round(11 * p.scale)}px Inter, "Noto Sans Devanagari", sans-serif`;
        ctx.fillStyle = "#252238";
        ctx.textAlign = "center";
        ctx.fillText(p.label, p.x, p.y - radius - 6);
        ctx.restore();
      });

      if (!dragging) rotY += 0.006;
      requestAnimationFrame(draw);
    }

    canvas.addEventListener("pointerdown", (e) => {
      dragging = true;
      lastX = e.clientX;
      lastY = e.clientY;

      const rect = canvas.getBoundingClientRect();
      const mx = e.clientX - rect.left;
      const my = e.clientY - rect.top;
      for (let i = projected.length - 1; i >= 0; i--) {
        const p = projected[i];
        if (Math.hypot(mx - p.x, my - p.y) <= 22 && onSelectNode) {
          onSelectNode(p);
          break;
        }
      }
    });
    window.addEventListener("pointermove", (e) => {
      if (!dragging) return;
      rotY += (e.clientX - lastX) * 0.01;
      rotX += (e.clientY - lastY) * 0.01;
      lastX = e.clientX;
      lastY = e.clientY;
    });
    window.addEventListener("pointerup", () => { dragging = false; });

    draw();
  },
};

window.PCOSScene3D.mountBackground = function (canvasId) {
  const canvas = document.getElementById(canvasId);
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  let w = 0;
  let h = 0;
  const mouse = { x: -9999, y: -9999 };
  const colors = ["rgba(118, 86, 200, 0.16)", "rgba(217, 199, 250, 0.32)", "rgba(44, 156, 138, 0.16)"];
  const orbs = Array.from({ length: 24 }, (_, i) => ({
    x: Math.random(),
    y: Math.random(),
    r: 10 + (i % 5) * 9,
    vx: (Math.random() - 0.5) * 0.00045,
    vy: (Math.random() - 0.5) * 0.00045,
    color: colors[i % colors.length],
  }));

  function resize() {
    w = window.innerWidth;
    h = window.innerHeight;
    canvas.width = w;
    canvas.height = h;
  }
  resize();
  window.addEventListener("resize", resize);
  window.addEventListener("pointermove", (e) => {
    mouse.x = e.clientX;
    mouse.y = e.clientY;
  });

  function tick() {
    ctx.clearRect(0, 0, w, h);
    const pts = [];
    for (const o of orbs) {
      o.x += o.vx;
      o.y += o.vy;
      if (o.x < 0 || o.x > 1) o.vx *= -1;
      if (o.y < 0 || o.y > 1) o.vy *= -1;
      let px = o.x * w;
      let py = o.y * h;
      const dx = mouse.x - px;
      const dy = mouse.y - py;
      const dist = Math.hypot(dx, dy);
      if (dist < 180 && dist > 1) {
        px -= (dx / dist) * (180 - dist) * 0.12;
        py -= (dy / dist) * (180 - dist) * 0.12;
      }
      pts.push({ px, py, r: o.r, color: o.color });
    }

    // Soft connecting lines near cursor or close orbs
    ctx.lineWidth = 1;
    for (let i = 0; i < pts.length; i++) {
      for (let j = i + 1; j < pts.length; j++) {
        const d = Math.hypot(pts[i].px - pts[j].px, pts[i].py - pts[j].py);
        if (d < 170) {
          ctx.strokeStyle = `rgba(118, 86, 200, ${0.12 * (1 - d / 170)})`;
          ctx.beginPath();
          ctx.moveTo(pts[i].px, pts[i].py);
          ctx.lineTo(pts[j].px, pts[j].py);
          ctx.stroke();
        }
      }
    }

    for (const p of pts) {
      ctx.beginPath();
      ctx.arc(p.px, p.py, p.r, 0, Math.PI * 2);
      ctx.fillStyle = p.color;
      ctx.fill();
    }
    requestAnimationFrame(tick);
  }
  tick();
};
