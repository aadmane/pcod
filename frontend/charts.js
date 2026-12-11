window.PCOSCharts = {
  renderBarChart(containerId, items, color = "#7656C8", unit = "", yLabel = "", xLabel = "") {
    const el = document.getElementById(containerId);
    if (!el) return;
    if (!items || !items.length) {
      el.innerHTML = `<p class="muted">तक्ता पाहण्यासाठी किमान २ पाळ्या नोंदवा.</p>`;
      return;
    }
    const maxVal = Math.max(...items.map((i) => i.value), 1);
    const width = 480;
    const height = 215;
    const padLeft = 48;
    const padRight = 16;
    const topY = 26;
    const baseY = 162;
    const chartH = baseY - topY;
    const usableW = width - padLeft - padRight;
    const stepW = usableW / items.length;
    const barW = Math.min(64, Math.max(24, stepW * 0.56));

    const midVal = Math.round(maxVal / 2);
    const gridLines = [0, midVal, maxVal].map((v) => {
      const y = baseY - (v / maxVal) * chartH;
      return `
        <line x1="${padLeft}" y1="${y}" x2="${width - padRight}" y2="${y}" stroke="#E7E2F3" stroke-dasharray="3 3" />
        <text x="${padLeft - 6}" y="${y + 4}" text-anchor="end" font-size="10" fill="#5C5775">${v}</text>
      `;
    }).join("");

    const bars = items
      .map((item, idx) => {
        const h = Math.round((item.value / maxVal) * chartH);
        const x = padLeft + idx * stepW + (stepW - barW) / 2;
        const y = baseY - h;
        return `
          <g>
            <rect x="${x}" y="${y}" width="${barW}" height="${h}" rx="6" fill="${color}" opacity="0.9"></rect>
            <text x="${x + barW / 2}" y="${y - 6}" text-anchor="middle" font-size="11" fill="#252238" font-weight="700">${item.value}${unit}</text>
            <text x="${x + barW / 2}" y="${baseY + 15}" text-anchor="middle" font-size="10.5" fill="#5C5775" font-weight="600">${item.label}</text>
          </g>
        `;
      })
      .join("");

    const yAxisTitle = yLabel
      ? `<text x="14" y="${(topY + baseY) / 2}" text-anchor="middle" font-size="11" font-weight="700" fill="#252238" transform="rotate(-90 14 ${(topY + baseY) / 2})">${yLabel}</text>`
      : "";
    const xAxisTitle = xLabel
      ? `<text x="${padLeft + usableW / 2}" y="${height - 6}" text-anchor="middle" font-size="11" font-weight="700" fill="#252238">${xLabel}</text>`
      : "";

    el.innerHTML = `<svg viewBox="0 0 ${width} ${height}" width="100%" height="215" role="img" aria-label="Bar chart">
      ${gridLines}
      <line x1="${padLeft}" y1="${topY}" x2="${padLeft}" y2="${baseY}" stroke="#B8B0CE" stroke-width="1.2" />
      <line x1="${padLeft}" y1="${baseY}" x2="${width - padRight}" y2="${baseY}" stroke="#B8B0CE" stroke-width="1.2" />
      ${bars}
      ${yAxisTitle}
      ${xAxisTitle}
    </svg>`;
  },

  renderTrendLine(containerId, points, color = "#2C9C8A", maxScale = 5) {
    const el = document.getElementById(containerId);
    if (!el) return;
    if (!points || points.length < 2) {
      el.innerHTML = `<p class="muted">Log at least 2 entries to view trend line.</p>`;
      return;
    }
    const w = 460;
    const h = 170;
    const padX = 28;
    const padY = 20;
    const usableW = w - padX * 2;
    const usableH = h - padY * 2 - 18;

    const coords = points.map((p, idx) => {
      const x = padX + (idx / (points.length - 1)) * usableW;
      const y = padY + usableH - (p.value / maxScale) * usableH;
      return { x, y, label: p.label, value: p.value };
    });

    const poly = coords.map((c) => `${c.x},${c.y}`).join(" ");
    const dots = coords
      .map(
        (c) => `
        <circle cx="${c.x}" cy="${c.y}" r="4.5" fill="${color}" stroke="#fff" stroke-width="2"></circle>
        <text x="${c.x}" y="${h - 4}" text-anchor="middle" font-size="10" fill="#5C5775">${c.label}</text>
      `
      )
      .join("");

    el.innerHTML = `
      <svg viewBox="0 0 ${w} ${h}" width="100%" height="170" role="img" aria-label="Trend line chart">
        <polyline fill="none" stroke="${color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" points="${poly}"></polyline>
        ${dots}
      </svg>
    `;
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
        <span class="muted"><span class="tag" style="background:#D93848;color:#fff">Period</span> <span class="tag">Estimated Window</span></span>
      </div>
      <div class="calendar-grid">${heads}${cells}</div>
    `;
  },
};

