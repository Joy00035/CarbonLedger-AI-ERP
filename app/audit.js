const { createHash } = require('node:crypto');

const digest = text => createHash('sha256').update(text).digest('hex');

function openAudit(db) {
  const migrate = !db.prepare("SELECT 1 FROM sqlite_master WHERE type='table' AND name='audit_events'").get();
  db.exec(`CREATE TABLE IF NOT EXISTS audit_events (
    seq INTEGER PRIMARY KEY REFERENCES posted_entries(seq),
    previous_hash TEXT NOT NULL, hash TEXT NOT NULL
  )`);
  const last = db.prepare('SELECT hash FROM audit_events ORDER BY seq DESC LIMIT 1');
  const insert = db.prepare('INSERT INTO audit_events VALUES (?, ?, ?)');
  const hashRow = (prev, row) => digest(JSON.stringify([prev, row.seq, row.doc_no, row.payload]));

  function append(row) {
    const previous = last.get()?.hash || '';
    insert.run(row.seq, previous, hashRow(previous, row));
  }

  function verify() {
    let previous = '';
    let count = 0;
    for (const row of db.prepare(`SELECT p.*, a.previous_hash, a.hash
        FROM posted_entries p LEFT JOIN audit_events a USING(seq) ORDER BY p.seq`).iterate()) {
      const entry = JSON.parse(row.payload);
      if (row.previous_hash !== previous || hashRow(previous, row) !== row.hash ||
          entry.erpDocNo !== row.doc_no || entry.id !== `CL-2026-${row.seq}`) {
        throw new Error(`帳本稽核失敗，請檢查分錄 ${row.seq}`);
      }
      previous = row.hash;
      count++;
    }
    if (count !== db.prepare('SELECT COUNT(*) AS n FROM audit_events').get().n) {
      throw new Error('稽核事件筆數不符');
    }
    return count;
  }

  // Only the initial upgrade may establish a baseline for pre-audit SQLite rows.
  if (migrate) {
    for (const row of db.prepare('SELECT * FROM posted_entries ORDER BY seq').iterate()) append(row);
  }
  verify();

  function history(limit) {
    const revision = verify();
    const entries = db.prepare(`SELECT * FROM audit_events JOIN posted_entries USING(seq)
      ORDER BY seq DESC LIMIT ?`).all(limit).map(row => {
      const entry = JSON.parse(row.payload);
      return {
        revision: row.seq, timestamp: entry.postedAt, entityId: entry.id, erpDocNo: row.doc_no,
        action: entry.reversalOf ? 'REVERSE' : entry.origin ? 'POST' : 'BASELINE',
        details: { source: entry.source, originalId: entry.reversalOf, reason: entry.reversalReason },
        previousHash: row.previous_hash, hash: row.hash
      };
    });
    return { revision, entries, hashChain: 'SHA-256' };
  }
  return { append, history };
}

module.exports = { openAudit, digest };
