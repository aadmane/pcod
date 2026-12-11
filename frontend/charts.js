window.PCOSCharts = {
  renderBarChart(containerId, items, color = "#7656C8", unit = "", yLabel = "", xLabel = "") {
    const el = document.getElementById(containerId);
    if (!el) return;
    if (!items || !items.length) {
      el.innerHTML = `<p class="muted">तक्ता पाहण्यासाठी किमान २ नोंदी करा.</p>`;
      return;
    }
    const maxVal = Math.max(...items.map((i) => i.value), 1);
    const width = 480;
    const height = 225;
    const padLeft = 48;
    const padRight = 18;
    const topY = 30;
    const baseY = 166;
    const chartH = baseY - topY;
    const usableW = width - padLeft - padRight;
    const stepW = usableW / items.length;
    const barW = Math.min(60, Math.max(24, stepW * 0.54));
    const gradId = `barGrad-${containerId}`;

    const midVal = Math.round(maxVal / 2);
    const gridLines = [0, midVal, maxVal]
      .map((v) => {
        const y = baseY - (v / maxVal) * chartH;
        return `
          <line x1="${padLeft}" y1="${y}" x2="${width - padRight}" y2="${y}" stroke="#E7E2F3" stroke-dasharray="4 4" />
          <text x="${padLeft - 8}" y="${y + 4}" text-anchor="end" font-size="10.5" fill="#5C5775">${v}</text>
        `;
      })
      .join("");

    const bars = items
      .map((item, idx) => {
        const h = Math.max(8, Math.round((item.value / maxVal) * chartH));
        const x = padLeft + idx * stepW + (stepW - barW) / 2;
        const y = baseY - h;
        return `
          <g class="chart-bar-group" data-label="${item.label}" data-val="${item.value}${unit}" style="cursor:pointer;">
            <rect class="chart-bar" x="${x}" y="${y}" width="${barW}" height="${h}" rx="8" fill="url(#${gradId})"></rect>
            <text x="${x + barW / 2}" y="${y - 7}" text-anchor="middle" font-size="11.5" fill="#252238" font-weight="700">${item.value}${unit}</text>
            <text x="${x + barW / 2}" y="${baseY + 17}" text-anchor="middle" font-size="10.5" fill="#5C5775" font-weight="600">${item.label}</text>
          </g>
        `;
      })
      .join("");

    const yAxisTitle = yLabel
      ? `<text x="14" y="${(topY + baseY) / 2}" text-anchor="middle" font-size="11" font-weight="700" fill="#252238" transform="rotate(-90 14 ${(topY + baseY) / 2})">${yLabel}</text>`
      : "";
    const xAxisTitle = xLabel
      ? `<text x="${padLeft + usableW / 2}" y="${height - 8}" text-anchor="middle" font-size="11" font-weight="700" fill="#252238">${xLabel}</text>`
      : "";

    el.innerHTML = `
      <div class="chart-interactive-wrap">
        <div class="chart-tooltip" id="${containerId}-tip">👆 माहिती पाहण्यासाठी कोणत्याही बारवर स्पर्श करा किंवा माऊस न्या</div>
        <svg viewBox="0 0 ${width} ${height}" width="100%" height="225" role="img" aria-label="Interactive bar chart">
          <defs>
            <linearGradient id="${gradId}" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="${color}" stop-opacity="1"/>
              <stop offset="100%" stop-color="${color}" stop-opacity="0.58"/>
            </linearGradient>
          </defs>
          ${gridLines}
          <line x1="${padLeft}" y1="${topY}" x2="${padLeft}" y2="${baseY}" stroke="#B8B0CE" stroke-width="1.4" />
          <line x1="${padLeft}" y1="${baseY}" x2="${width - padRight}" y2="${baseY}" stroke="#B8B0CE" stroke-width="1.4" />
          ${bars}
          ${yAxisTitle}
          ${xAxisTitle}
        </svg>
      </div>
    `;

    const tip = document.getElementById(`${containerId}-tip`);
    el.querySelectorAll(".chart-bar-group").forEach((g) => {
      const show = () => {
        el.querySelectorAll(".chart-bar-group").forEach((x) => x.classList.remove("active"));
        g.classList.add("active");
        tip.innerHTML = `📅 <strong>${g.dataset.label}</strong> &nbsp;•&nbsp; 📊 <strong>${g.dataset.val}</strong>`;
      };
      g.addEventListener("mouseenter", show);
      g.addEventListener("click", show);
    });
  },

  renderTrendLine(containerId, points, color = "#2C9C8A", maxScale = 5) {
    const el = document.getElementById(containerId);
    if (!el) return;
    if (!points || points.length < 2) {
      el.innerHTML = `<p class="muted">आलेख पाहण्यासाठी किमान २ नोंदी करा.</p>`;
      return;
    }
    const w = 480;
    const h = 200;
    const padL = 38;
    const padR = 24;
    const padT = 22;
    const baseY = 158;
    const usableW = w - padL - padR;
    const usableH = baseY - padT;
    const areaId = `areaGrad-${containerId}`;

    const coords = points.map((p, idx) => {
      const x = padL + (idx / (points.length - 1)) * usableW;
      const y = baseY - (p.value / maxScale) * usableH;
      return { x, y, label: p.label, value: p.value };
    });

    const grid = [1, 3, 5]
      .map((v) => {
        const y = baseY - (v / maxScale) * usableH;
        return `
          <line x1="${padL}" y1="${y}" x2="${w - padR}" y2="${y}" stroke="#E7E2F3" stroke-dasharray="4 4" />
          <text x="${padL - 8}" y="${y + 4}" text-anchor="end" font-size="10" fill="#5C5775">${v}</text>
        `;
      })
      .join("");

    const poly = coords.map((c) => `${c.x},${c.y}`).join(" ");
    const areaPath = `M ${coords[0].x},${baseY} L ${coords.map((c) => `${c.x},${c.y}`).join(" L ")} L ${coords[coords.length - 1].x},${baseY} Z`;

    const dots = coords
      .map(
        (c) => `
        <g class="chart-dot-group" data-label="${c.label}" data-val="${c.value}/5" style="cursor:pointer;">
          <circle class="chart-dot-halo" cx="${c.x}" cy="${c.y}" r="11" fill="${color}" opacity="0.16"></circle>
          <circle class="chart-dot" cx="${c.x}" cy="${c.y}" r="5.5" fill="${color}" stroke="#fff" stroke-width="2.2"></circle>
          <text x="${c.x}" y="${baseY + 18}" text-anchor="middle" font-size="10" fill="#5C5775" font-weight="600">${c.label}</text>
        </g>
      `
      )
      .join("");

    el.innerHTML = `
      <div class="chart-interactive-wrap">
        <div class="chart-tooltip" id="${containerId}-tip">👆 बिंदूंवर स्पर्श करून तीव्रता पहा</div>
        <svg viewBox="0 0 ${w} ${h}" width="100%" height="200" role="img" aria-label="Interactive trend chart">
          <defs>
            <linearGradient id="${areaId}" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="${color}" stop-opacity="0.28"/>
              <stop offset="100%" stop-color="${color}" stop-opacity="0.02"/>
            </linearGradient>
          </defs>
          ${grid}
          <path d="${areaPath}" fill="url(#${areaId})"></path>
          <polyline fill="none" stroke="${color}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" points="${poly}"></polyline>
          ${dots}
        </svg>
      </div>
    `;

    const tip = document.getElementById(`${containerId}-tip`);
    el.querySelectorAll(".chart-dot-group").forEach((g) => {
      const show = () => {
        el.querySelectorAll(".chart-dot-group").forEach((x) => x.classList.remove("active"));
        g.classList.add("active");
        tip.innerHTML = `📅 <strong>${g.dataset.label}</strong> &nbsp;•&nbsp; 🩺 तीव्रता: <strong>${g.dataset.val}</strong>`;
      };
      g.addEventListener("mouseenter", show);
      g.addEventListener("click", show);
    });
  },

  renderPeriodCalendar(containerId, cycles, prediction) {
    const el = document.getElementById(containerId);
    if (!el) return;
    const now = new Date();
    const year = now.getFullYear();
    const month = now.getMonth();
    const firstDay = new Date(year, month, 1).getDay();
    const daysInMonth = new Date(year, month + 1, 0).getDate();

    const periodDays = new Set();
    cycles.forEach((c) => {
      const start = new Date(c.start_date + "T00:00:00");
      const end = c.end_date ? new Date(c.end_date + "T00:00:00") : new Date(start.getTime() + 4 * 86400000);
      for (let d = new Date(start); d <= end; d.setDate(d.getDate() + 1)) {
        if (d.getFullYear() === year && d.getMonth() === month) {
          periodDays.add(d.getDate());
        }
      }
    });

    const predictedDays = new Set();
    if (prediction && prediction.window_start && prediction.window_end) {
      const ps = new Date(prediction.window_start + "T00:00:00");
      const pe = new Date(prediction.window_end + "T00:00:00");
      for (let d = new Date(ps); d <= pe; d.setDate(d.getDate() + 1)) {
        if (d.getFullYear() === year && d.getMonth() === month) {
          predictedDays.add(d.getDate());
        }
      }
    }

    const monthName = now.toLocaleString("en-US", { month: "long", year: "numeric" });
    const heads = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"].map((d) => `<div class="cal-head">${d}</div>`).join("");
    let cells = "";
    for (let i = 0; i < firstDay; i++) cells += `<div class="cal-day empty"></div>`;
    for (let day = 1; day <= daysInMonth; day++) {
      let cls = "cal-day";
      if (periodDays.has(day)) cls += " period";
      else if (predictedDays.has(day)) cls += " predicted";
      cells += `<div class="${cls}">${day}</div>`;
    }

    el.innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
        <strong>${monthName}</strong>
        <span class="muted"><span class="tag" style="background:#D93848;color:#fff">पाळी (Period)</span> <span class="tag">अंदाजित दिवस</span></span>
      </div>
      <div class="calendar-grid">${heads}${cells}</div>
    `;
  },
};
