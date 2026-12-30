// CarbonLedger AI-ERP — Pure Offline High-Precision SVG Charts
// Zero external dependencies; razor-sharp at 1440x900 & 2x retina screenshots

export function renderMonthlyTrajectoryChart(data) {
  const W = 700;
  const H = 248;
  const pad = { top: 18, right: 20, bottom: 32, left: 46 };
  const plotW = W - pad.left - pad.right;
  const plotH = H - pad.top - pad.bottom;
  const maxY = 2100;
  const stepX = plotW / data.length;
  const barW = Math.min(28, stepX * 0.56);

  const yPos = (v) => pad.top + plotH - (v / maxY) * plotH;

  const gridLines = [0, 500, 1000, 1500, 2000]
    .map((v) => {
      const y = yPos(v).toFixed(1);
      return `
        <line x1="${pad.left}" y1="${y}" x2="${W - pad.right}" y2="${y}" stroke="#e2e8f0" stroke-dasharray="${v === 0 ? '' : '3 3'}"/>
        <text x="${pad.left - 8}" y="${Number(y) + 4}" text-anchor="end" font-size="10.5" fill="#64748b">${v.toLocaleString()}</text>
      `;
    })
    .join('');

  const bars = data
    .map((d, i) => {
      const cx = pad.left + i * stepX + stepX / 2;
      const x = cx - barW / 2;

      const h3 = (d.scope3 / maxY) * plotH;
      const h2 = (d.scope2 / maxY) * plotH;
      const h1 = (d.scope1 / maxY) * plotH;

      const y3 = pad.top + plotH - h3;
      const y2 = y3 - h2;
      const y1 = y2 - h1;

      return `
        <rect x="${x.toFixed(1)}" y="${y3.toFixed(1)}" width="${barW}" height="${h3.toFixed(1)}" fill="#93c5fd" rx="1"/>
        <rect x="${x.toFixed(1)}" y="${y2.toFixed(1)}" width="${barW}" height="${h2.toFixed(1)}" fill="#2563eb"/>
        <rect x="${x.toFixed(1)}" y="${y1.toFixed(1)}" width="${barW}" height="${h1.toFixed(1)}" fill="#0f766e" rx="2"/>
        <text x="${cx.toFixed(1)}" y="${H - 10}" text-anchor="middle" font-size="10.5" fill="#475569">${d.month}</text>
      `;
    })
    .join('');

  const targetPts = data
    .map((d, i) => `${(pad.left + i * stepX + stepX / 2).toFixed(1)},${yPos(d.target).toFixed(1)}`)
    .join(' ');

  const optPts = data
    .map((d, i) => `${(pad.left + i * stepX + stepX / 2).toFixed(1)},${yPos(d.optimized).toFixed(1)}`)
    .join(' ');

  const optDots = data
    .map((d, i) => {
      const cx = (pad.left + i * stepX + stepX / 2).toFixed(1);
      const cy = yPos(d.optimized).toFixed(1);
      return `<circle cx="${cx}" cy="${cy}" r="3.4" fill="#ffffff" stroke="#059669" stroke-width="2"/>`;
    })
    .join('');

  return `
    <svg viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg">
      ${gridLines}
      ${bars}
      <polyline fill="none" stroke="#d97706" stroke-width="2" stroke-dasharray="5 4" points="${targetPts}"/>
      <polyline fill="none" stroke="#059669" stroke-width="2.6" points="${optPts}"/>
      ${optDots}
      <text x="${pad.left}" y="11" font-size="10" fill="#64748b">單位：tCO2e / 月</text>
    </svg>
  `;
}

export function renderScopeDonutChart(scope1, scope2, scope3) {
  const total = scope1 + scope2 + scope3;
  const cx = 78;
  const cy = 78;
  const r = 56;
  const circ = 2 * Math.PI * r;

  const segs = [
    { label: 'Scope 3 上下游價值鏈', val: scope3, color: '#3b82f6' },
    { label: 'Scope 2 外購電力', val: scope2, color: '#0d9488' },
    { label: 'Scope 1 直接排放', val: scope1, color: '#059669' }
  ];

  let offset = 0;
  const arcs = segs
    .map((s) => {
      const len = (s.val / total) * circ;
      const arc = `<circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="${s.color}" stroke-width="18"
        stroke-dasharray="${len.toFixed(2)} ${(circ - len).toFixed(2)}"
        stroke-dashoffset="${(-offset).toFixed(2)}"
        transform="rotate(-90 ${cx} ${cy})"/>`;
      offset += len;
      return arc;
    })
    .join('');

  const legend = segs
    .map((s, idx) => {
      const pct = ((s.val / total) * 100).toFixed(1);
      const y = 30 + idx * 42;
      return `
        <rect x="164" y="${y - 9}" width="10" height="10" rx="2.5" fill="${s.color}"/>
        <text x="180" y="${y}" font-size="11.5" font-weight="700" fill="#1e293b">${s.label}</text>
        <text x="180" y="${y + 16}" font-size="11.5" fill="#475569">${s.val.toLocaleString()} tCO2e (${pct}%)</text>
      `;
    })
    .join('');

  return `
    <svg viewBox="0 0 365 156" xmlns="http://www.w3.org/2000/svg">
      ${arcs}
      <text x="${cx}" y="${cy - 4}" text-anchor="middle" font-size="17" font-weight="800" fill="#0f172a">${total.toLocaleString()}</text>
      <text x="${cx}" y="${cy + 14}" text-anchor="middle" font-size="10.5" fill="#64748b">總排放 tCO2e</text>
      ${legend}
    </svg>
  `;
}

export function renderBomComparisonChart(items) {
  const W = 440;
  const H = 225;
  const pad = { top: 24, right: 16, bottom: 38, left: 40 };
  const plotW = W - pad.left - pad.right;
  const plotH = H - pad.top - pad.bottom;
  const maxY = 9.5;
  const groupW = plotW / items.length;
  const barW = 24;
  const gap = 6;
  const yPos = (v) => pad.top + plotH - (v / maxY) * plotH;

  const grid = [0, 2, 4, 6, 8]
    .map((v) => {
      const y = yPos(v).toFixed(1);
      return `
        <line x1="${pad.left}" y1="${y}" x2="${W - pad.right}" y2="${y}" stroke="#e2e8f0" stroke-dasharray="${v === 0 ? '' : '3 3'}"/>
        <text x="${pad.left - 7}" y="${Number(y) + 4}" text-anchor="end" font-size="10.5" fill="#64748b">${v}</text>
      `;
    })
    .join('');

  const groups = items
    .map((s, idx) => {
      const gcx = pad.left + idx * groupW + groupW / 2;
      const vals = [
        { v: s.pcf.default, c: '#ef4444' },
        { v: s.pcf.actual, c: '#2563eb' },
        { v: s.pcf.optimized, c: '#059669' }
      ];
      const totalBarsW = barW * 3 + gap * 2;
      const startX = gcx - totalBarsW / 2;
      const barsSvg = vals
        .map((b, bi) => {
          const x = startX + bi * (barW + gap);
          const y = yPos(b.v);
          const h = pad.top + plotH - y;
          return `
            <rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${barW}" height="${h.toFixed(1)}" rx="3" fill="${b.c}"/>
            <text x="${(x + barW / 2).toFixed(1)}" y="${(y - 4).toFixed(1)}" text-anchor="middle" font-size="9.5" font-weight="700" fill="${b.c}">${b.v.toFixed(2)}</text>
          `;
        })
        .join('');

      const shortName = s.sku.replace('SKU-', '');
      return `
        ${barsSvg}
        <text x="${gcx.toFixed(1)}" y="${H - 18}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#1e293b">${shortName}</text>
        <text x="${gcx.toFixed(1)}" y="${H - 5}" text-anchor="middle" font-size="9.5" fill="#64748b">${s.cnCode}</text>
      `;
    })
    .join('');

  return `
    <svg viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg">
      ${grid}
      ${groups}
      <text x="${pad.left}" y="12" font-size="10" fill="#64748b">單位產品碳足跡 (tCO2e / 噸)</text>
    </svg>
  `;
}

export function renderParetoChart(frontier, currentOpt) {
  const W = 520;
  const H = 250;
  const pad = { top: 22, right: 24, bottom: 38, left: 56 };
  const plotW = W - pad.left - pad.right;
  const plotH = H - pad.top - pad.bottom;

  const emissions = frontier.map((p) => p.emissions).concat([currentOpt.totalEmissions]);
  const costs = frontier.map((p) => p.totalLandedCostM).concat([currentOpt.totalLandedCostNTD / 1e6]);

  const minX = Math.floor((Math.min(...emissions) - 350) / 200) * 200;
  const maxX = Math.ceil((Math.max(...emissions) + 350) / 200) * 200;
  const minY = Math.floor((Math.min(...costs) - 2) / 2) * 2;
  const maxY = Math.ceil((Math.max(...costs) + 2) / 2) * 2;

  const xPos = (e) => pad.left + ((e - minX) / (maxX - minX || 1)) * plotW;
  const yPos = (c) => pad.top + plotH - ((c - minY) / (maxY - minY || 1)) * plotH;

  const yTicks = 4;
  let gridSvg = '';
  for (let i = 0; i <= yTicks; i++) {
    const val = minY + ((maxY - minY) * i) / yTicks;
    const y = yPos(val);
    gridSvg += `
      <line x1="${pad.left}" y1="${y.toFixed(1)}" x2="${W - pad.right}" y2="${y.toFixed(1)}" stroke="#e2e8f0" stroke-dasharray="${i === 0 ? '' : '3 3'}"/>
      <text x="${pad.left - 8}" y="${(y + 4).toFixed(1)}" text-anchor="end" font-size="10" fill="#64748b">${val.toFixed(0)}M</text>
    `;
  }
  const xTicks = 4;
  for (let i = 0; i <= xTicks; i++) {
    const val = minX + ((maxX - minX) * i) / xTicks;
    const x = xPos(val);
    gridSvg += `
      <line x1="${x.toFixed(1)}" y1="${pad.top}" x2="${x.toFixed(1)}" y2="${pad.top + plotH}" stroke="#f1f5f9"/>
      <text x="${x.toFixed(1)}" y="${H - 18}" text-anchor="middle" font-size="10" fill="#64748b">${Math.round(val).toLocaleString()}</text>
    `;
  }

  const linePts = frontier.map((p) => `${xPos(p.emissions).toFixed(1)},${yPos(p.totalLandedCostM).toFixed(1)}`).join(' ');
  const dotsSvg = frontier
    .map((p) => {
      const cx = xPos(p.emissions);
      const cy = yPos(p.totalLandedCostM);
      const isKey = p.weight === 0 || p.weight === 40 || p.weight === 100;
      let lx = cx;
      let ly = cy - 10;
      let anchor = 'middle';
      if (p.weight === 100) {
        lx = cx + 8;
        ly = cy - 9;
        anchor = 'start';
      } else if (p.weight === 0) {
        lx = cx - 4;
        ly = cy - 10;
        anchor = 'end';
      } else if (p.weight === 40) {
        ly = cy - 10;
      }
      return `
        <circle cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="${isKey ? 4.5 : 3.5}" fill="${isKey ? '#2563eb' : '#94a3b8'}" stroke="#fff" stroke-width="1.5"/>
        ${isKey ? `<text x="${lx.toFixed(1)}" y="${ly.toFixed(1)}" text-anchor="${anchor}" font-size="10" font-weight="700" fill="#334155">${p.label} (${p.totalLandedCostM.toFixed(1)}M)</text>` : ''}
      `;
    })
    .join('');

  const curX = xPos(currentOpt.totalEmissions);
  const curY = yPos(currentOpt.totalLandedCostNTD / 1e6);

  return `
    <svg viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg">
      ${gridSvg}
      <polyline fill="none" stroke="#2563eb" stroke-width="2.4" points="${linePts}"/>
      ${dotsSvg}
      <circle cx="${curX.toFixed(1)}" cy="${curY.toFixed(1)}" r="8" fill="rgba(5,150,105,0.22)"/>
      <circle cx="${curX.toFixed(1)}" cy="${curY.toFixed(1)}" r="5.5" fill="#059669" stroke="#ffffff" stroke-width="2"/>
      <text x="${curX.toFixed(1)}" y="${(curY + 18).toFixed(1)}" text-anchor="middle" font-size="10.5" font-weight="800" fill="#047857">★ 帕累托拐點最佳解 (${currentOpt.totalEmissions.toLocaleString()}t · ${(currentOpt.totalLandedCostNTD / 1e6).toFixed(1)}M)</text>
      <text x="${W / 2 + 12}" y="${H - 3}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#475569">EU 出口總隱含碳排量 (tCO2e / 年)</text>
      <text x="13" y="${H / 2}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#475569" transform="rotate(-90 13 ${H / 2})">含 CBAM 總落地成本 (NT$ 百萬)</text>
    </svg>
  `;
}

export function renderTaiwanFeeChart(tiers) {
  const W = 540;
  const H = 205;
  const pad = { top: 24, right: 24, bottom: 36, left: 66 };
  const plotW = W - pad.left - pad.right;
  const plotH = H - pad.top - pad.bottom;
  const maxVal = Math.max(1000000, ...tiers.map((t) => t.annualFeeNTD)) * 1.18;
  const step = plotW / tiers.length;
  const barW = 68;
  const yPos = (v) => pad.top + plotH - (v / maxVal) * plotH;

  const colors = ['#dc2626', '#2563eb', '#059669'];

  let grid = '';
  for (let i = 0; i <= 4; i++) {
    const val = (maxVal * i) / 4;
    const y = yPos(val);
    grid += `
      <line x1="${pad.left}" y1="${y.toFixed(1)}" x2="${W - pad.right}" y2="${y.toFixed(1)}" stroke="#e2e8f0" stroke-dasharray="${i === 0 ? '' : '3 3'}"/>
      <text x="${pad.left - 8}" y="${(y + 4).toFixed(1)}" text-anchor="end" font-size="10.5" fill="#64748b">${Math.round(val / 10000)}萬</text>
    `;
  }

  const bars = tiers
    .map((t, idx) => {
      const cx = pad.left + idx * step + step / 2;
      const x = cx - barW / 2;
      const y = yPos(t.annualFeeNTD);
      const h = Math.max(4, pad.top + plotH - y);
      const wan = (t.annualFeeNTD / 10000).toFixed(1);
      return `
        <rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${barW}" height="${h.toFixed(1)}" rx="6" fill="${colors[idx]}"/>
        <text x="${cx.toFixed(1)}" y="${(y - 7).toFixed(1)}" text-anchor="middle" font-size="12" font-weight="800" fill="${colors[idx]}">NT$${wan}萬</text>
        <text x="${cx.toFixed(1)}" y="${H - 17}" text-anchor="middle" font-size="11.5" font-weight="700" fill="#1e293b">${t.name} (${t.rateNTD}元/t)</text>
        <text x="${cx.toFixed(1)}" y="${H - 3}" text-anchor="middle" font-size="10" fill="#64748b">${t.code}</text>
      `;
    })
    .join('');

  return `
    <svg viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg">
      ${grid}
      ${bars}
      <text x="${pad.left}" y="12" font-size="10.5" fill="#64748b">年度預估應繳台灣碳費 (NT$ 萬元)</text>
    </svg>
  `;
}
