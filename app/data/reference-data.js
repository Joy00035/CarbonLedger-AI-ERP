// Versioned references used by the prototype. Official values remain marked
// review-required until a responsible user verifies the source and applicability.
const EMISSION_FACTORS = [
  {
    id: 'TW-EF-2024-AVERAGE',
    version: 'TW-EF-2024-v1',
    value: 0.474,
    unit: 'kgCO2e/kWh',
    boundary: 'Taiwan electricity, 113年度 national average',
    validFrom: '2024-01-01',
    validTo: '2024-12-31',
    announcedOn: '2025-04-14',
    sourceName: '經濟部能源署 113 年度電力排碳係數公告',
    sourceUrl: 'https://www.moeaea.gov.tw/',
    reviewStatus: '待人工覆核'
  },
  {
    id: 'TW-EF-2025-INDUSTRY',
    version: 'TW-EF-2025-IND-v1',
    value: 0.466,
    unit: 'kgCO2e/kWh',
    boundary: 'Taiwan industry electricity, 114年度',
    validFrom: '2025-01-01',
    validTo: '2025-12-31',
    announcedOn: '2026-06-02',
    sourceName: '經濟部能源署 114 年度產業電力排碳係數公告',
    sourceUrl: 'https://www.moeaea.gov.tw/',
    reviewStatus: '待人工覆核'
  },
  {
    id: 'DEMO-STEEL',
    version: 'DEMO-STEEL-v1',
    value: 1.48,
    unit: 'tCO2e/公噸',
    boundary: 'Prototype steel-material example; no verified supplier batch',
    validFrom: null,
    validTo: null,
    announcedOn: null,
    sourceName: '原型展示假設，非正式係數來源',
    sourceUrl: null,
    reviewStatus: '展示用，不可作正式盤查'
  },
  {
    id: 'DEMO-DIESEL',
    version: 'DEMO-DIESEL-v1',
    value: 2.606,
    unit: 'kgCO2e/公升',
    boundary: 'Prototype diesel example; applicability not verified',
    validFrom: null,
    validTo: null,
    announcedOn: null,
    sourceName: '原型展示假設；正式使用前需核對環境部適用版本',
    sourceUrl: null,
    reviewStatus: '展示用，不可作正式盤查'
  },
  {
    id: 'DEMO-BF-BOF-STEEL', version: 'DEMO-BF-v1', value: 1.98, unit: 'tCO2e/公噸',
    boundary: 'Green-MRP demonstration supplier mix', validFrom: null, validTo: null, announcedOn: null,
    sourceName: 'Green-MRP 原型固定假設', sourceUrl: null, reviewStatus: '展示用，不可作正式盤查'
  },
  {
    id: 'DEMO-EAF-STEEL', version: 'DEMO-EAF-v1', value: 0.72, unit: 'tCO2e/公噸',
    boundary: 'Green-MRP demonstration supplier mix', validFrom: null, validTo: null, announcedOn: null,
    sourceName: 'Green-MRP 原型固定假設', sourceUrl: null, reviewStatus: '展示用，不可作正式盤查'
  },
  {
    id: 'DEMO-PRIMARY-ALUMINUM', version: 'DEMO-AL-v1', value: 4.55, unit: 'tCO2e/公噸',
    boundary: 'Green-MRP demonstration supplier mix', validFrom: null, validTo: null, announcedOn: null,
    sourceName: 'Green-MRP 原型固定假設', sourceUrl: null, reviewStatus: '展示用，不可作正式盤查'
  },
  {
    id: 'DEMO-RECYCLED-ALUMINUM', version: 'DEMO-REC-AL-v1', value: 1.45, unit: 'tCO2e/公噸',
    boundary: 'Green-MRP demonstration supplier mix', validFrom: null, validTo: null, announcedOn: null,
    sourceName: 'Green-MRP 原型固定假設', sourceUrl: null, reviewStatus: '展示用，不可作正式盤查'
  }
];

const REGULATORY_REFERENCES = [
  {
    id: 'TW-CARBON-FEE-RULES-2024',
    name: '臺灣碳費收費與費率規則（原型整理）',
    announcedOn: '2024-10-21',
    effectiveFrom: '2025-01-01',
    sourceName: '環境部氣候變遷署／全國法規資料庫',
    sourceUrl: 'https://www.cca.gov.tw/',
    reviewStatus: '待人工覆核'
  },
  {
    id: 'EU-CBAM-2023-956',
    name: 'Regulation (EU) 2023/956',
    announcedOn: '2023-05-10',
    effectiveFrom: '2023-05-17',
    sourceName: 'Official Journal of the European Union / EUR-Lex',
    sourceUrl: 'https://eur-lex.europa.eu/eli/reg/2023/956/oj',
    reviewStatus: '待人工覆核'
  },
  {
    id: 'EU-CBAM-2025-2083',
    name: 'Regulation (EU) 2025/2083',
    announcedOn: '2025-10-08',
    effectiveFrom: '2025-10-20',
    sourceName: 'Official Journal of the European Union / EUR-Lex',
    sourceUrl: 'https://eur-lex.europa.eu/eli/reg/2025/2083/oj',
    reviewStatus: '待人工覆核'
  }
];

module.exports = { EMISSION_FACTORS, REGULATORY_REFERENCES };
