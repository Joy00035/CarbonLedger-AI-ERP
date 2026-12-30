// CarbonLedger AI-ERP — Authoritative Seed Data & Domain Constants
// Benchmark Case: 銳鋒精密工業股份有限公司 (SharpEdge Precision Industrial Co., Ltd.)

const COMPANY = {
  name: '銳鋒精密工業股份有限公司',
  shortName: '銳鋒精密工業',
  englishName: 'SharpEdge Precision Industrial Co., Ltd.',
  industry: '扣件與精密鋁件出口製造業',
  location: '高雄市岡山區本洲工業區',
  annualRevenueNTD: 850000000, // NT$8.5 億
  employees: 185,
  annualOutputTons: 6200,
  euExportRatio: 0.42, // 42% = 2,604 噸
  euExportTons: 2604,
  electricityFactor: 0.474, // kgCO2e/kWh (113年度基準；系統同步支援114年度產業分流0.466)
  electricityFactor114Industry: 0.466, // 經濟部能源署114年度產業電力排碳係數
  etsPriceEUR: 85, // €/tCO2e
  fxRateEURtoTWD: 35.0,
  cbamAvoidedTonsPerYear: 5194.98, // tCO2e/年 (10,663.30 -> 5,468.32, 精確加總 -48.7%)
  cbamInitialCashBenefitNTD: 2650000, // 2026-2027 初期保守實支效益 NT$265 萬/年
  inventoryHoursBefore: 1280,
  inventoryHoursAfter: 192,
  inventoryHoursSavingPct: 85.0,
  laborSavingNTD: 1860000, // NT$186 萬/年
  roi3YrPct: 252.3, // (1,353 - 384) / 384 = 252.34% (TCO 基礎)
  paybackMonths: 7.2, // 7.15 個月
  npv6PctNTD: 8372000, // NT$837.2 萬
  irrPct: 158.2
};

const BASELINE_2026 = {
  year: 2026,
  scope1: 1420,
  scope2: 4680,
  scope3: 14850,
  total: 20950,
  scope12: 6100, // < 25,000 tCO2e 台灣碳費門檻
  taiwanFeeThreshold: 25000,
  groupScenarioTotal: 32000 // 集團合併試算情境
};

// 12-Month 2026 Actual vs Target Trajectory (sum of actual = 20,950 tCO2e)
const MONTHLY_TRAJECTORY = [
  { month: '1月', scope1: 122, scope2: 405, scope3: 1295, total: 1822, target: 1780, optimized: 1510 },
  { month: '2月', scope1: 108, scope2: 358, scope3: 1140, total: 1606, target: 1620, optimized: 1345 },
  { month: '3月', scope1: 125, scope2: 412, scope3: 1310, total: 1847, target: 1760, optimized: 1525 },
  { month: '4月', scope1: 118, scope2: 392, scope3: 1245, total: 1755, target: 1740, optimized: 1440 },
  { month: '5月', scope1: 121, scope2: 404, scope3: 1272, total: 1797, target: 1720, optimized: 1465 },
  { month: '6月', scope1: 126, scope2: 418, scope3: 1315, total: 1859, target: 1700, optimized: 1490 },
  { month: '7月', scope1: 130, scope2: 432, scope3: 1348, total: 1910, target: 1680, optimized: 1520 },
  { month: '8月', scope1: 124, scope2: 415, scope3: 1285, total: 1824, target: 1660, optimized: 1455 },
  { month: '9月', scope1: 115, scope2: 380, scope3: 1210, total: 1705, target: 1640, optimized: 1368 },
  { month: '10月', scope1: 112, scope2: 368, scope3: 1175, total: 1655, target: 1610, optimized: 1315 },
  { month: '11月', scope1: 110, scope2: 354, scope3: 1145, total: 1609, target: 1580, optimized: 1270 },
  { month: '12月', scope1: 109, scope2: 342, scope3: 1110, total: 1561, target: 1550, optimized: 1235 }
];
// Verification: Scope1 sum = 1420, Scope2 sum = 4680, Scope3 sum = 14850, Total = 20950

const ALERTS = [
  {
    id: 'ALT-2026-089',
    severity: 'high',
    category: '製程電力異常',
    title: '二廠冷鍛線 #3 單位電耗飆升 +14.8%',
    detail: 'WO-2026-1208 批次單噸電耗達 702 kWh（基準 612 kWh），預估增加 Scope 2 排放 3.42 tCO2e。建議檢修主軸模具與空壓機洩漏。',
    impactTCO2e: 3.42,
    time: '10 分鐘前',
    status: '待派工檢修'
  },
  {
    id: 'ALT-2026-088',
    severity: 'medium',
    category: '供應商 CBAM 憑證',
    title: '6061 鋁合金圓棒批號 AL-882 尚未取得實測 PCF',
    detail: '若未於 EU CBAM 季報截止前補齊供應商實測數據，系統將強制套用歐盟預設值 8.40 tCO2e/t，單批額外增加碳稅成本 NT$32.6 萬。',
    impactTCO2e: 109.4,
    time: '42 分鐘前',
    status: '已發催告函'
  },
  {
    id: 'ALT-2026-087',
    severity: 'info',
    category: '綠色 MRP 機會',
    title: '豐興 EAF 再生盤元本週現貨價差收斂至 +1.4%',
    detail: 'Green-MRP 引擎建議將下月 S45C 採購配比由 35% 調升至 65%，可淨省碳調整成本 NT$48.5 萬並降低碳排 163 tCO2e。',
    impactTCO2e: -163.0,
    time: '2 小時前',
    status: '建議一鍵採納'
  }
];

// 3 Core EU CBAM Regulated SKUs with Exact 4-Level BOM Carbon Trees
const SKUS = [
  {
    sku: 'SKU-BOLT-M12',
    name: 'M12 高強度不鏽鋼結構螺栓',
    cnCode: 'CN 7318 15',
    category: '鋼鐵扣件 (EU CBAM 納管)',
    euAnnualTons: 1450,
    unitPriceNTD: 98000,
    baseMfgCostNTD: 74500,
    greenOptCostDeltaNTD: 950,
    pcf: {
      default: 2.86,
      actual: 2.14,
      optimized: 1.58
    },
    bomTree: [
      {
        level: 'L1 原材料',
        code: 'MAT-SUS304-ROD',
        name: 'SUS304 不鏽鋼盤元線材 (1.08 t/t)',
        scope: 'Scope 3 (Cat.1) / CBAM 前驅物',
        supplier: '華新麗華 / 豐興 EAF 再生鋼',
        dqr: 'DQR 1.4 (一級實測 MTC)',
        defaultEmission: 2.18,
        actualEmission: 1.58,
        optimizedEmission: 1.16,
        costNTD: 51200,
        optNote: '導入 55% 歐規 EAF 高再生料不鏽鋼盤元'
      },
      {
        level: 'L2 製程電力',
        code: 'PROC-COLD-FORGE',
        name: '多沖程冷鍛成型與自動搓牙 (612 kWh/t)',
        scope: 'Scope 2 (外購電力 0.474 kg/kWh)',
        supplier: '台電高壓契約 + 40% T-REC 綠電',
        dqr: 'DQR 1.1 (IoT 智慧電表實測)',
        defaultEmission: 0.36,
        actualEmission: 0.29,
        optimizedEmission: 0.19,
        costNTD: 11800,
        optNote: '採購 40% 再生能源憑證並啟用變頻空壓機'
      },
      {
        level: 'L3 熱處理與表面',
        code: 'PROC-PASSIVATE',
        name: '固溶熱處理、酸洗與環保鈍化',
        scope: 'Scope 1 (天然氣) + Scope 3 (外包)',
        supplier: '本廠熱處理爐 + 岡山協作廠',
        dqr: 'DQR 1.8 (供應商能耗分攤)',
        defaultEmission: 0.21,
        actualEmission: 0.18,
        optimizedEmission: 0.15,
        costNTD: 7900,
        optNote: '導入燃氣爐廢熱回收與無氰低溫鈍化劑'
      },
      {
        level: 'L4 包裝與物流',
        code: 'LOG-EXPORT-EU',
        name: '防潮棧板包裝與高雄港前拖櫃',
        scope: 'Scope 3 (Cat.4 上下游運輸)',
        supplier: '捷盛低碳車隊 + 循環鋼桶',
        dqr: 'DQR 2.1 (車隊油耗係數)',
        defaultEmission: 0.11,
        actualEmission: 0.09,
        optimizedEmission: 0.08,
        costNTD: 3600,
        optNote: '改用 FSC 再生紙箱與電動貨櫃拖車集貨'
      }
    ]
  },
  {
    sku: 'SKU-FLANGE-AL6061',
    name: '6061-T6 精密鋁合金法蘭件',
    cnCode: 'CN 7616 99',
    category: '精密鋁製品 (EU CBAM 納管)',
    euAnnualTons: 620,
    unitPriceNTD: 215000,
    baseMfgCostNTD: 159100,
    greenOptCostDeltaNTD: 2100,
    pcf: {
      default: 8.40,
      actual: 6.12,
      optimized: 3.85
    },
    bomTree: [
      {
        level: 'L1 原材料',
        code: 'MAT-AL6061-BILLET',
        name: '6061 鋁合金擠型圓棒 (1.15 t/t)',
        scope: 'Scope 3 (Cat.1) / CBAM 前驅物',
        supplier: '低碳水電初生鋁 + 65% 再生鋁錠',
        dqr: 'DQR 1.5 (供應商 ISO 14067 查證)',
        defaultEmission: 6.85,
        actualEmission: 4.82,
        optimizedEmission: 2.92,
        costNTD: 96500,
        optNote: '提升再生鋁比例至 65% 並實施廠內鋁屑閉環重熔'
      },
      {
        level: 'L2 製程電力',
        code: 'PROC-CNC-5AXIS',
        name: 'CNC 五軸精密車銑加工 (1,625 kWh/t)',
        scope: 'Scope 2 (外購電力 0.474 kg/kWh)',
        supplier: '台電高壓契約 + 40% T-REC 綠電',
        dqr: 'DQR 1.1 (機台單機電表直連)',
        defaultEmission: 0.92,
        actualEmission: 0.77,
        optimizedEmission: 0.49,
        costNTD: 35400,
        optNote: 'AI 最佳化 CNC 切削路徑降耗 11% + 40% 綠電'
      },
      {
        level: 'L3 熱處理與表面',
        code: 'PROC-T6-ANODIZE',
        name: 'T6 固溶時效熱處理與硬質陽極氧化',
        scope: 'Scope 1 + Scope 2 + Scope 3',
        supplier: '本廠電爐時效 + 認證陽極廠',
        dqr: 'DQR 1.9 (批次能源分攤)',
        defaultEmission: 0.45,
        actualEmission: 0.38,
        optimizedEmission: 0.31,
        costNTD: 19800,
        optNote: '升級高效電熱爐控溫並導入無鎳封孔製程'
      },
      {
        level: 'L4 包裝與物流',
        code: 'LOG-EXPORT-EU-AL',
        name: '防刮格板包裝與高雄港出口集貨',
        scope: 'Scope 3 (Cat.4 物流)',
        supplier: '循環周轉箱 + 低碳拖運',
        dqr: 'DQR 2.0 (實測里程計算)',
        defaultEmission: 0.18,
        actualEmission: 0.15,
        optimizedEmission: 0.13,
        costNTD: 7400,
        optNote: '導入可折疊循環塑膠格板減重 18%'
      }
    ]
  },
  {
    sku: 'SKU-NUT-S45C',
    name: 'S45C 碳鋼六角螺帽',
    cnCode: 'CN 7318 16',
    category: '鋼鐵扣件 (EU CBAM 納管)',
    euAnnualTons: 534,
    unitPriceNTD: 76000,
    baseMfgCostNTD: 59280,
    greenOptCostDeltaNTD: 520,
    pcf: {
      default: 2.45,
      actual: 1.92,
      optimized: 1.48
    },
    bomTree: [
      {
        level: 'L1 原材料',
        code: 'MAT-S45C-COIL',
        name: 'S45C 中碳鋼線材盤元 (1.09 t/t)',
        scope: 'Scope 3 (Cat.1) / CBAM 前驅物',
        supplier: '中鋼高爐料 (35%) + 豐興電爐鋼 (65%)',
        dqr: 'DQR 1.3 (鋼廠批號 MTC 串接)',
        defaultEmission: 1.88,
        actualEmission: 1.44,
        optimizedEmission: 1.12,
        costNTD: 38900,
        optNote: '將豐興 EAF 電爐再生盤元配比由 35% 提升至 65%'
      },
      {
        level: 'L2 製程電力',
        code: 'PROC-NUT-FORM',
        name: '高速螺帽冷鍛與自動攻牙 (527 kWh/t)',
        scope: 'Scope 2 (外購電力 0.474 kg/kWh)',
        supplier: '台電契約電力 + 40% 綠電',
        dqr: 'DQR 1.1 (IoT 電表即時回傳)',
        defaultEmission: 0.30,
        actualEmission: 0.25,
        optimizedEmission: 0.16,
        costNTD: 9600,
        optNote: '汰換高效率伺服驅動攻牙機並搭配綠電'
      },
      {
        level: 'L3 熱處理與表面',
        code: 'PROC-QUENCH-ZN',
        name: '連續網帶調質爐與環保鍍鋅',
        scope: 'Scope 1 (天然氣) + Scope 3',
        supplier: '本廠連續爐 + 三價鉻環保電鍍',
        dqr: 'DQR 1.7 (實測燃氣表分攤)',
        defaultEmission: 0.18,
        actualEmission: 0.15,
        optimizedEmission: 0.13,
        costNTD: 7880,
        optNote: '導入低溫環保達克羅塗層與爐體保溫升級'
      },
      {
        level: 'L4 包裝與物流',
        code: 'LOG-EXPORT-EU-NUT',
        name: '散裝防鏽紙箱與港區整櫃運輸',
        scope: 'Scope 3 (Cat.4 運輸)',
        supplier: '捷盛低碳物流',
        dqr: 'DQR 2.1 (標準車隊係數)',
        defaultEmission: 0.09,
        actualEmission: 0.08,
        optimizedEmission: 0.07,
        costNTD: 2900,
        optNote: '併櫃裝載率最佳化至 94%'
      }
    ]
  }
];

// Double-Entry Carbon Chart of Accounts
const CARBON_ACCOUNTS = [
  { code: 'C-1101', name: '原料碳資產 (Raw Material Carbon Asset)', type: '資產', normalSide: 'Dr' },
  { code: 'C-1201', name: '在製碳資產 (WIP Carbon Asset)', type: '資產', normalSide: 'Dr' },
  { code: 'C-1301', name: '成品碳資產 (Finished Goods Carbon Asset)', type: '資產', normalSide: 'Dr' },
  { code: 'C-2101', name: '供應鏈碳負債 (Scope 3 Upstream Liability)', type: '負債', normalSide: 'Cr' },
  { code: 'C-2201', name: '電力碳負債 (Scope 2 Electricity Liability)', type: '負債', normalSide: 'Cr' },
  { code: 'C-2301', name: '直接燃料碳負債 (Scope 1 Direct Liability)', type: '負債', normalSide: 'Cr' },
  { code: 'C-5101', name: '銷貨碳成本 (Cost of Carbon Sold - COGS)', type: '損益', normalSide: 'Dr' },
  { code: 'C-5201', name: 'CBAM 隱含碳義務準備 (CBAM Obligation)', type: '負債', normalSide: 'Cr' }
];

const FINANCIAL_ACCOUNTS = [
  { code: '1121', name: '應收帳款', type: '資產', normalSide: 'Dr' },
  { code: '4111', name: '銷貨收入', type: '收入', normalSide: 'Cr' },
  { code: '1141', name: '原物料存貨', type: '資產', normalSide: 'Dr' },
  { code: '1142', name: '在製品存貨', type: '資產', normalSide: 'Dr' },
  { code: '1143', name: '製成品存貨', type: '資產', normalSide: 'Dr' },
  { code: '2141', name: '應付帳款', type: '負債', normalSide: 'Cr' },
  { code: '2171', name: '應付費用', type: '負債', normalSide: 'Cr' },
  { code: '5121', name: '製造費用-水電費', type: '費用', normalSide: 'Dr' },
  { code: '5125', name: '製造費用-燃料與運費', type: '費用', normalSide: 'Dr' },
  { code: '5111', name: '銷貨成本', type: '費用', normalSide: 'Dr' }
];

// Initial Balanced Double-Entry Carbon Ledger Transactions
const INITIAL_LEDGER_ENTRIES = [
  {
    id: 'CL-2026-1201',
    date: '2026-12-02',
    erpDocNo: 'PO-2026-0842',
    docType: 'PO',
    docTypeLabel: '採購收料',
    counterparty: '豐興鋼鐵股份有限公司',
    sku: 'SKU-NUT-S45C',
    summary: '採購 EAF 再生 S45C 盤元 45.0 噸（批號 FH-2612A，實測 1.12 tCO2e/t）',
    scope: 'Scope 3',
    dqr: 'DQR 1.3',
    financialEntry: {
      debitAcc: '1141 原物料存貨',
      creditAcc: '2141 應付帳款',
      amountNTD: 1620000
    },
    carbonEntry: {
      debitAcc: 'C-1101 原料碳資產',
      creditAcc: 'C-2101 供應鏈碳負債',
      tCO2e: 50.40
    },
    status: '已過帳',
    source: 'ERP 自動同步'
  },
  {
    id: 'CL-2026-1202',
    date: '2026-12-05',
    erpDocNo: 'PO-2026-0859',
    docType: 'PO',
    docTypeLabel: '採購收料',
    counterparty: '大成不鏽鋼 / 低碳再生鋁業',
    sku: 'SKU-FLANGE-AL6061',
    summary: '採購 6061 低碳再生鋁圓棒 28.0 噸（65% 再生比，實測 2.92 tCO2e/t）',
    scope: 'Scope 3',
    dqr: 'DQR 1.5',
    financialEntry: {
      debitAcc: '1141 原物料存貨',
      creditAcc: '2141 應付帳款',
      amountNTD: 2744000
    },
    carbonEntry: {
      debitAcc: 'C-1101 原料碳資產',
      creditAcc: 'C-2101 供應鏈碳負債',
      tCO2e: 81.76
    },
    status: '已過帳',
    source: 'AI 憑證核准'
  },
  {
    id: 'CL-2026-1203',
    date: '2026-12-08',
    erpDocNo: 'WO-2026-1194',
    docType: 'WO',
    docTypeLabel: '工單領料',
    counterparty: '岡山一廠冷鍛成型課',
    sku: 'SKU-BOLT-M12',
    summary: '工單領用 SUS304 不鏽鋼盤元 36.0 噸投入 M12 結構螺栓製程',
    scope: '內部移轉',
    dqr: 'DQR 1.4',
    financialEntry: {
      debitAcc: '1142 在製品存貨',
      creditAcc: '1141 原物料存貨',
      amountNTD: 1843200
    },
    carbonEntry: {
      debitAcc: 'C-1201 在製碳資產',
      creditAcc: 'C-1101 原料碳資產',
      tCO2e: 56.88
    },
    status: '已過帳',
    source: 'MES 工單串接'
  },
  {
    id: 'CL-2026-1204',
    date: '2026-12-11',
    erpDocNo: 'WO-2026-1194-EL',
    docType: 'WO',
    docTypeLabel: '工單耗電',
    counterparty: '台灣電力公司 (高壓契約電號 08-4291)',
    sku: 'SKU-BOLT-M12',
    summary: '冷鍛線與搓牙機組 12 月上旬實測耗電 42,500 kWh（0.474 kg/kWh）',
    scope: 'Scope 2',
    dqr: 'DQR 1.1',
    financialEntry: {
      debitAcc: '5121 製造費用-水電費',
      creditAcc: '2171 應付費用',
      amountNTD: 165750
    },
    carbonEntry: {
      debitAcc: 'C-1201 在製碳資產',
      creditAcc: 'C-2201 電力碳負債',
      tCO2e: 20.15
    },
    status: '已過帳',
    source: 'IoT 電表自動過帳'
  },
  {
    id: 'CL-2026-1205',
    date: '2026-12-15',
    erpDocNo: 'WO-2026-1202-FG',
    docType: 'WO',
    docTypeLabel: '完工入庫',
    counterparty: '岡山廠成品倉',
    sku: 'SKU-BOLT-M12',
    summary: 'M12 高強度不鏽鋼結構螺栓完工入庫 35.0 噸（實測 PCF 2.14 tCO2e/t）',
    scope: '內部移轉',
    dqr: 'DQR 1.3',
    financialEntry: {
      debitAcc: '1143 製成品存貨',
      creditAcc: '1142 在製品存貨',
      amountNTD: 2607500
    },
    carbonEntry: {
      debitAcc: 'C-1301 成品碳資產',
      creditAcc: 'C-1201 在製碳資產',
      tCO2e: 74.90
    },
    status: '已過帳',
    source: 'BOM 自動捲算'
  },
  {
    id: 'CL-2026-1206',
    date: '2026-12-18',
    erpDocNo: 'SO-2026-0518',
    docType: 'SO',
    docTypeLabel: '銷貨出貨',
    counterparty: 'Bosch Rexroth AG (德國漢堡港)',
    sku: 'SKU-BOLT-M12',
    summary: 'EU CBAM 出口出貨 M12 不鏽鋼螺栓 32.0 噸（CN 7318 15，自動結轉碳成本）',
    scope: 'CBAM 結轉',
    dqr: 'DQR 1.3',
    financialEntry: {
      debitAcc: '5111 銷貨成本',
      creditAcc: '1143 製成品存貨',
      amountNTD: 2384000
    },
    carbonEntry: {
      debitAcc: 'C-5101 銷貨碳成本',
      creditAcc: 'C-1301 成品碳資產',
      tCO2e: 68.48
    },
    status: '已過帳',
    source: '出口單據自動同步'
  },
  {
    id: 'CL-2026-1207',
    date: '2026-12-20',
    erpDocNo: 'SO-2026-0524',
    docType: 'SO',
    docTypeLabel: '銷貨出貨',
    counterparty: 'Siemens Energy GmbH (荷蘭鹿特丹港)',
    sku: 'SKU-FLANGE-AL6061',
    summary: 'EU CBAM 出口 6061-T6 精密鋁合金法蘭件 18.0 噸（CN 7616 99，實測 6.12 t/t）',
    scope: 'CBAM 結轉',
    dqr: 'DQR 1.4',
    financialEntry: {
      debitAcc: '5111 銷貨成本',
      creditAcc: '1143 製成品存貨',
      amountNTD: 2863800
    },
    carbonEntry: {
      debitAcc: 'C-5101 銷貨碳成本',
      creditAcc: 'C-1301 成品碳資產',
      tCO2e: 110.16
    },
    status: '已過帳',
    source: '出口單據自動同步'
  }
];

// 3 Realistic Enterprise Documents for AI Multi-Agent Copilot
const COPILOT_SAMPLES = [
  {
    id: 'DOC-TPC-202612',
    title: '台電高壓電力電費繳費憑證（2026 年 11 月份）',
    badge: 'Scope 2 外購電力',
    filename: 'Taipower_HV_Bill_202611_084291.pdf',
    vendor: '台灣電力股份有限公司高雄區營業處',
    docType: 'WO',
    docTypeLabel: '工單耗電',
    erpDocNo: 'AP-TPC-2026-11',
    sku: 'SKU-FLANGE-AL6061',
    rawText: `台灣電力股份有限公司 高壓電力電費通知單
電號：08-4291-5501-0   用戶名稱：銳鋒精密工業股份有限公司（岡山本洲二廠）
契約容量：1,200 kW（高壓三段式時間電價）
計費期間：2026/11/01 至 2026/11/30
尖峰用電度數：118,400 kWh | 半尖峰用電度數：136,200 kWh | 離峰用電度數：92,900 kWh
本期總用電度數：347,500 kWh
應繳電費總金額：NT$1,355,250（含營業稅）
備註：本廠未扣除再生能源憑證前之市電消耗總量。`,
    analysis: {
      confidence: 98.7,
      dqrScore: 1.1,
      dqrGrade: 'A+ (極高可靠度 — 一級實測憑證)',
      activityValue: 347500,
      activityUnit: 'kWh',
      emissionFactor: 0.474,
      factorUnit: 'kgCO2e/kWh',
      factorSource: '經濟部能源署 113 年度基準 0.474 kgCO2e/kWh（支援 114 產業分流 0.466 版本治理）',
      calculatedTCO2e: 164.72,
      amountNTD: 1355250,
      scope: 'Scope 2',
      debitCarbonAcc: 'C-1201 在製碳資產',
      creditCarbonAcc: 'C-2201 電力碳負債',
      debitFinAcc: '5121 製造費用-水電費',
      creditFinAcc: '2171 應付費用',
      steps: [
        {
          agent: 'Agent 1 · 憑證擷取代理人 (OCR & NER)',
          durationMs: 320,
          status: 'verified',
          output: '成功擷取電號 08-4291-5501-0、計費期間 2026/11/01–11/30，三段用電加總驗算 118,400 + 136,200 + 92,900 = 347,500 kWh（誤差 0%），金額 NT$1,355,250。'
        },
        {
          agent: 'Agent 2 · 係數檢索代理人 (RAG Factor Matcher)',
          durationMs: 280,
          status: 'verified',
          output: '匹配台灣經濟部能源署 113 年度基準電力排碳係數 0.474 kgCO2e/kWh（支援 114 年度產業分流 0.466 版本治理）；計算碳排 = 347,500 × 0.474 / 1,000 = 164.72 tCO2e。'
        },
        {
          agent: 'Agent 3 · 稽核與 DQR 評等代理人 (ISO 14064 Auditor)',
          durationMs: 240,
          status: 'verified',
          output: '確認為第三方公用事業官方帳單、時間與地理邊界 100% 吻合，未與前期憑證重複；評定數據品質指標 DQR = 1.1（A+ 一級實測），綜合信心分數 98.7%。'
        },
        {
          agent: 'Agent 4 · 雙式碳分錄映射代理人 (Carbon Ledger Mapper)',
          durationMs: 190,
          status: 'verified',
          output: '產生借貸平衡分錄：Dr. C-1201 在製碳資產 164.72 tCO2e / Cr. C-2201 電力碳負債 164.72 tCO2e；同步分攤至二廠 CNC 鋁件與冷鍛產線成本中心。'
        }
      ]
    }
  },
  {
    id: 'DOC-MTC-202612',
    title: '鋼廠材質證明書 (MTC) 與 CBAM 供應商實測 PCF',
    badge: 'Scope 3 / EU CBAM 前驅物',
    filename: 'FENGHSIN_MTC_PCF_Batch_261209.pdf',
    vendor: '豐興鋼鐵股份有限公司（台中后里廠）',
    docType: 'PO',
    docTypeLabel: '採購收料',
    erpDocNo: 'PO-2026-0915',
    sku: 'SKU-BOLT-M12',
    rawText: `MILL TEST CERTIFICATE & EU CBAM EMBEDDED EMISSIONS STATEMENT
Supplier: Feng Hsin Steel Co., Ltd. (EAF Electric Arc Furnace Route)
Customer: SharpEdge Precision Industrial Co., Ltd. (銳鋒精密工業)
Material: SUS304 / Low-Carbon Alloy Wire Rod (CN Code: 7221 00)
Heat / Lot No.: FH-EAF-261209-B   Net Weight: 62.50 Metric Tons
Purchase Amount: NT$3,250,000   Recycled Scrap Ratio: 78.4%
Verified Specific Embedded Emissions (SEE): 1.16 tCO2e / tonne (Direct: 0.42, Indirect: 0.74)
Verification Standard: ISO 14067:2018 & EU CBAM Implementing Regulation (EU) 2023/1773`,
    analysis: {
      confidence: 97.4,
      dqrScore: 1.3,
      dqrGrade: 'A (供應商一級查證實測數據)',
      activityValue: 62.5,
      activityUnit: '公噸',
      emissionFactor: 1.16,
      factorUnit: 'tCO2e/公噸',
      factorSource: '豐興鋼鐵 EAF 批號 FH-EAF-261209-B 經 ISO 14067 第三方查證 SEE',
      calculatedTCO2e: 72.50,
      amountNTD: 3250000,
      scope: 'Scope 3',
      debitCarbonAcc: 'C-1101 原料碳資產',
      creditCarbonAcc: 'C-2101 供應鏈碳負債',
      debitFinAcc: '1141 原物料存貨',
      creditFinAcc: '2141 應付帳款',
      steps: [
        {
          agent: 'Agent 1 · 憑證擷取代理人 (OCR & NER)',
          durationMs: 360,
          status: 'verified',
          output: '解析英文 MTC 與 CBAM 聲明書：供應商 豐興鋼鐵 (EAF)、批號 FH-EAF-261209-B、CN 7221 00、淨重 62.50 噸、再生廢鋼比例 78.4%、SEE = 1.16 tCO2e/t。'
        },
        {
          agent: 'Agent 2 · 係數檢索代理人 (RAG Factor Matcher)',
          durationMs: 295,
          status: 'verified',
          output: '優先採用供應商批號實測 SEE (1.16 tCO2e/t)，較歐盟預設值 (2.18 tCO2e/t) 降低 46.8%；計算本批原料碳資產 = 62.50 × 1.16 = 72.50 tCO2e（省下 63.75 tCO2e CBAM 曝險）。'
        },
        {
          agent: 'Agent 3 · 稽核與 DQR 評等代理人 (ISO 14064 Auditor)',
          durationMs: 260,
          status: 'verified',
          output: '檢核符合歐盟 (EU) 2023/1773 申報欄位（含直接排放 0.42 與間接排放 0.74 拆分），評定 DQR = 1.3（A 級），可直接取代歐盟預設值，信心分數 97.4%。'
        },
        {
          agent: 'Agent 4 · 雙式碳分錄映射代理人 (Carbon Ledger Mapper)',
          durationMs: 205,
          status: 'verified',
          output: '產生借貸平衡分錄：Dr. C-1101 原料碳資產 72.50 tCO2e / Cr. C-2101 供應鏈碳負債 72.50 tCO2e，並綁定批號至 SKU-BOLT-M12 BOM。'
        }
      ]
    }
  },
  {
    id: 'DOC-CPC-202612',
    title: '台灣中油企業車隊柴油加油月結明細',
    badge: 'Scope 1 移動燃燒源',
    filename: 'CPC_Fleet_Diesel_Statement_202611.csv',
    vendor: '台灣中油股份有限公司（企業車隊卡）',
    docType: 'WO',
    docTypeLabel: '車隊燃料',
    erpDocNo: 'AP-CPC-2026-11',
    sku: 'SKU-NUT-S45C',
    rawText: `台灣中油股份有限公司 企業車隊卡月結對帳單
客戶名稱：銳鋒精密工業股份有限公司   統編：28491032
帳單月份：2026 年 11 月   油品類別：超級柴油 (Premium Diesel)
廠內堆高機（3 台）累計加油量：1,420 公升
岡山廠至高雄港短程貨車（4 台）累計加油量：4,980 公升
本期柴油總耗用量：6,400 公升（未稅單價 NT$28.5/L）
本期應付油資合計：NT$182,400`,
    analysis: {
      confidence: 99.1,
      dqrScore: 1.2,
      dqrGrade: 'A+ (一級實測燃料發票)',
      activityValue: 6400,
      activityUnit: '公升',
      emissionFactor: 2.606,
      factorUnit: 'kgCO2e/公升',
      factorSource: '環境部溫室氣體排放係數管理表 6.0.4 版（車用柴油固定/移動源係數）',
      calculatedTCO2e: 16.68,
      amountNTD: 182400,
      scope: 'Scope 1',
      debitCarbonAcc: 'C-1201 在製碳資產',
      creditCarbonAcc: 'C-2301 直接燃料碳負債',
      debitFinAcc: '5125 製造費用-燃料與運費',
      creditFinAcc: '2171 應付費用',
      steps: [
        {
          agent: 'Agent 1 · 憑證擷取代理人 (OCR & NER)',
          durationMs: 290,
          status: 'verified',
          output: '擷取中油車隊月結單：超級柴油 1,420 L（堆高機）+ 4,980 L（廠際貨車）= 6,400 公升，金額 NT$182,400，分類為 Scope 1 移動燃燒源。'
        },
        {
          agent: 'Agent 2 · 係數檢索代理人 (RAG Factor Matcher)',
          durationMs: 250,
          status: 'verified',
          output: '對接環境部係數庫 6.0.4 版：超級柴油 CO2 + CH4 + N2O（AR6 GWP）合計係數 2.606 kgCO2e/L；計算排放 = 6,400 × 2.606 / 1,000 = 16.68 tCO2e。'
        },
        {
          agent: 'Agent 3 · 稽核與 DQR 評等代理人 (ISO 14064 Auditor)',
          durationMs: 210,
          status: 'verified',
          output: '核對車牌與廠內資產清冊 100% 符合營運控制權邊界；DQR = 1.2（A+ 級），信心分數 99.1%。'
        },
        {
          agent: 'Agent 4 · 雙式碳分錄映射代理人 (Carbon Ledger Mapper)',
          durationMs: 175,
          status: 'verified',
          output: '產生借貸平衡分錄：Dr. C-1201 在製碳資產 16.68 tCO2e / Cr. C-2301 直接燃料碳負債 16.68 tCO2e。'
        }
      ]
    }
  }
];

module.exports = {
  COMPANY,
  BASELINE_2026,
  MONTHLY_TRAJECTORY,
  ALERTS,
  SKUS,
  CARBON_ACCOUNTS,
  FINANCIAL_ACCOUNTS,
  INITIAL_LEDGER_ENTRIES,
  COPILOT_SAMPLES
};
