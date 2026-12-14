import base64
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "program_data.json"
ASSETS_DIR = ROOT / "assets"
OUT_PATH = ROOT / "out" / "Patient_Home_Exercise_Program_Editable.html"

TOKENS_PATH = Path(
    r"C:\Users\david\.gemini\config\skills\nothing-instrument-design\resources\tokens.css"
)
DOTMATRIX_PATH = Path(
    r"C:\Users\david\.gemini\config\skills\nothing-instrument-design\resources\dotmatrix.js"
)


def esc(val: str) -> str:
    return html.escape(str(val or ""), quote=True)


def load_base64_jpeg(image_file: str) -> str:
    jpg_name = Path(image_file).with_suffix(".jpg").name
    jpg_path = ASSETS_DIR / jpg_name
    if not jpg_path.is_file():
        raise FileNotFoundError(f"Missing exercise image: {jpg_path}")
    raw = jpg_path.read_bytes()
    if not raw:
        raise ValueError(f"Empty image file: {jpg_path}")
    b64 = base64.b64encode(raw).decode("ascii")
    return f"data:image/jpeg;base64,{b64}"


def build_custom_css() -> str:
    return """
/* ==========================================================================
   HEP-SH-10 — Minimal Editable Handout (Nothing x Instrument)
   Tokens only. Zero hard-coded colours, zero gradients, zero shadows.
   ========================================================================== */

html, body {
  overflow-x: clip;
}
body {
  padding-bottom: var(--s-8);
}

.hep-skip {
  position: absolute;
  left: var(--s-4);
  top: calc(-1 * var(--s-8));
  padding: var(--s-2) var(--s-4);
  background: var(--n-fg);
  color: var(--n-bg);
  border-radius: var(--r-pill);
  z-index: 40;
}
.hep-skip:focus {
  top: var(--s-2);
}

/* ---- Shell & Minimal Toolbar ------------------------------------------- */
.hep-shell {
  width: 100%;
  max-width: 920px;
  margin-inline: auto;
}

.hep-toolbar {
  position: sticky;
  top: 0;
  z-index: 30;
  background: var(--n-surface);
  border-bottom: var(--hair) solid var(--n-line);
}
.hep-toolbar__inner {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: var(--s-2) var(--s-4);
  padding: var(--s-2) var(--s-5);
}
.hep-toolbar__left,
.hep-toolbar__right {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--s-2);
}
.hep-code {
  color: var(--n-fg);
}
.hep-sep {
  color: var(--n-line-strong);
  font-family: var(--font-mono);
  font-size: var(--t-xs);
}
.hep-save-status {
  font-family: var(--font-mono);
  font-size: var(--t-xs);
  letter-spacing: var(--track-label);
  text-transform: uppercase;
  color: var(--n-mute);
}
.hep-btn--sm {
  padding-inline: var(--s-4);
  font-size: var(--t-xs);
}
.hep-btn--confirm {
  border-color: var(--n-fg);
  background: var(--n-surface-2);
  font-weight: 600;
}

/* ---- Single Airy Paper Sheet ------------------------------------------- */
.hep-sheet {
  margin-top: var(--s-5);
  background: var(--n-surface);
  border: var(--hair) solid var(--n-line);
  border-radius: 0;
  padding: var(--s-6) var(--s-7);
}
.hep-sheet > *,
.ex-row > *,
.ex-body > * {
  min-width: 0;
}

/* ---- Grid helper for 2-col patient date field -------------------------- */
.n-span-2 {
  grid-column: span 2;
}

/* ---- Editable States (Default Guides: Off) ----------------------------- */
[contenteditable="true"] {
  border: var(--hair) solid transparent;
  border-radius: 0;
  transition: background-color var(--dur-fast) var(--ease), border-color var(--dur-fast) var(--ease);
}
[contenteditable="true"]:hover {
  background: var(--n-surface-2);
}
[contenteditable="true"]:focus-visible {
  outline: 2px solid var(--n-focus);
  outline-offset: 2px;
  background: var(--n-surface-2);
}
[data-guides="on"] [contenteditable="true"] {
  border-color: var(--n-line-strong);
  border-style: dashed;
  padding-inline: var(--s-1);
}
[data-guides="on"] .ex-cues {
  padding-left: var(--s-5);
}

.hep-autogrow {
  resize: none;
  overflow: hidden;
}
.print-mirror {
  display: none;
  white-space: pre-wrap;
  word-break: break-word;
}

/* ---- 1. Masthead ------------------------------------------------------- */
.masthead {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: var(--s-4);
  padding-bottom: var(--s-4);
  border-bottom: var(--hair) solid var(--n-line);
}
.masthead__copy {
  display: flex;
  flex-direction: column;
  gap: var(--s-1);
  min-width: 0;
}
.masthead__title {
  font-family: var(--font-sans);
  font-size: var(--t-2xl);
  font-weight: 500;
  line-height: 1.08;
  letter-spacing: -.015em;
}
.masthead__sub {
  color: var(--n-mute);
}
.masthead__mark {
  flex: none;
  color: var(--n-fg);
}

/* ---- 2. Inline Patient Strip ------------------------------------------- */
.patient-strip {
  padding-block: var(--s-4);
  border-bottom: var(--hair) solid var(--n-line);
}
.patient-field {
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.patient-field .n-input {
  min-height: 44px;
  padding: var(--s-2) 0;
  font-size: var(--t-sm);
}
[data-guides="on"] .patient-field .n-input {
  border-bottom-style: dashed;
}

/* ---- 3. Compact Red Precaution Strip (ONLY red element) ---------------- */
.precaution-strip {
  padding-block: var(--s-4);
  border-bottom: var(--hair) solid var(--n-line);
}
.precaution-bar {
  border-left: 3px solid var(--n-red);
  padding: var(--s-1) 0 var(--s-1) var(--s-4);
  display: flex;
  flex-direction: column;
  gap: var(--s-1);
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}
.precaution-top {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--s-2) var(--s-3);
}
.precaution-tag {
  border-color: var(--n-fg);
  font-weight: 500;
}
.precaution-headline {
  font-family: var(--font-sans);
  font-size: var(--t-lg);
  line-height: 1.25;
  letter-spacing: -.005em;
}
.precaution-detail {
  font-size: var(--t-sm);
  line-height: 1.45;
  color: var(--n-mute);
}

/* ---- 4. Exercise Rows (Hairline Rhythm) -------------------------------- */
.ex-list {
  display: flex;
  flex-direction: column;
}
.ex-row {
  display: grid;
  grid-template-columns: minmax(0, 34fr) minmax(0, 66fr);
  gap: var(--s-5);
  align-items: start;
  padding-block: var(--s-5);
  border-bottom: var(--hair) solid var(--n-line);
  break-inside: avoid;
  page-break-inside: avoid;
}
.ex-plate {
  background: var(--n-surface);
  padding: var(--s-1);
  border-radius: 0;
}
.ex-plate img {
  width: 100%;
  height: auto;
  aspect-ratio: 4 / 3;
  object-fit: contain;
}

.ex-body {
  display: flex;
  flex-direction: column;
  gap: var(--s-2);
}
.ex-head {
  display: flex;
  align-items: baseline;
  gap: var(--s-3);
}
.ex-num {
  font-family: var(--font-mono);
  font-size: var(--t-sm);
  color: var(--n-mute);
  font-variant-numeric: tabular-nums;
  flex: none;
}
.ex-title {
  font-family: var(--font-sans);
  font-size: var(--t-lg);
  font-weight: 500;
  line-height: 1.25;
  letter-spacing: -.005em;
  flex: 1 1 auto;
  min-width: 0;
}

.ex-dosing-wrap {
  min-width: 0;
}
.ex-dosing {
  display: block;
  width: 100%;
  min-height: 44px;
  padding: var(--s-2) 0;
  background: transparent;
  color: var(--n-fg);
  border: var(--hair) solid transparent;
  border-radius: 0;
  font-family: var(--font-sans);
  font-size: var(--t-sm);
  font-weight: 500;
  line-height: 1.4;
  transition: background-color var(--dur-fast) var(--ease), border-color var(--dur-fast) var(--ease);
}
.ex-dosing:hover {
  background: var(--n-surface-2);
}
.ex-dosing:focus-visible {
  outline: 2px solid var(--n-focus);
  outline-offset: 2px;
  background: var(--n-surface-2);
}
[data-guides="on"] .ex-dosing {
  border-color: var(--n-line-strong);
  border-style: dashed;
  padding-inline: var(--s-1);
}

.ex-cues {
  margin: 0;
  padding-left: 18px;
  font-size: var(--t-sm);
  line-height: 1.45;
  display: flex;
  flex-direction: column;
  gap: var(--s-1);
}

.ex-prog-row {
  display: grid;
  grid-template-columns: auto minmax(0, 1fr);
  gap: var(--s-1) var(--s-3);
  align-items: baseline;
  padding-top: var(--s-1);
}
.ex-micro {
  white-space: nowrap;
}
.ex-prog {
  font-size: var(--t-sm);
  line-height: 1.4;
  color: var(--n-mute);
}

.ex-notes-row {
  display: grid;
  grid-template-columns: auto minmax(0, 1fr);
  gap: var(--s-1) var(--s-3);
  align-items: center;
}
.ex-notes-row .ex-micro {
  padding-bottom: 0;
}
.ex-notes-field {
  min-width: 0;
}
.ex-notes-input {
  min-height: 44px;
  padding: var(--s-2) 0;
  font-size: var(--t-sm);
  line-height: 1.4;
}
[data-guides="on"] .ex-notes-input {
  border-bottom-style: dashed;
}
.ex-notes-line {
  display: none;
}
.ex-notes-line span {
  display: block;
  height: 18px;
  border-bottom: var(--hair) solid var(--n-line);
}

/* ---- 5. Minimal Bottom Section ----------------------------------------- */
.session-notes-section {
  padding-block: var(--s-4) var(--s-2);
  break-inside: avoid;
  page-break-inside: avoid;
}
.session-notes-box {
  display: flex;
  flex-direction: column;
  gap: var(--s-1);
}
.session-notes-input {
  min-height: 64px;
  padding: var(--s-2) 0;
  font-size: var(--t-sm);
  line-height: 1.45;
}
[data-guides="on"] .session-notes-input {
  border-bottom-style: dashed;
}
.session-notes-lines {
  display: none;
}
.session-notes-lines span {
  display: block;
  height: 20px;
  border-bottom: var(--hair) solid var(--n-line);
}

.adherence-section {
  padding-block: var(--s-4);
  border-bottom: var(--hair) solid var(--n-line);
  break-inside: avoid;
  page-break-inside: avoid;
  display: flex;
  flex-direction: column;
  gap: var(--s-2);
}
.adherence-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: var(--s-2);
}
.adherence-table {
  width: 100%;
  max-width: 400px;
  border-collapse: collapse;
  table-layout: fixed;
}
.adherence-table th,
.adherence-table td {
  text-align: center;
  vertical-align: middle;
  padding: 0;
}
.adherence-table thead th {
  font-family: var(--font-mono);
  font-size: var(--t-xs);
  font-weight: 400;
  letter-spacing: var(--track-label);
  color: var(--n-mute);
  padding-bottom: var(--s-1);
  border-bottom: var(--hair) solid var(--n-line);
}
.adherence-table th:first-child,
.adherence-table td:first-child {
  width: 56px;
  text-align: left;
}
.adherence-table tbody tr {
  border-bottom: var(--hair) solid var(--n-line);
}
.adherence-table tbody tr:last-child {
  border-bottom: 0;
}
.adherence-wk {
  font-family: var(--font-mono);
  font-size: var(--t-xs);
  font-weight: 500;
  letter-spacing: var(--track-label);
  color: var(--n-fg);
  white-space: nowrap;
}
.log-check-wrap {
  position: relative;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 100%;
  min-width: 44px;
  min-height: 44px;
  cursor: pointer;
}
.hep-check {
  position: absolute;
  inset: 0;
  opacity: 0;
  margin: 0;
  cursor: pointer;
}
.hep-check-box {
  width: 18px;
  height: 18px;
  border: var(--hair) solid var(--n-mute);
  border-radius: 0;
  background: var(--n-surface);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  transition: background-color var(--dur-fast) var(--ease), border-color var(--dur-fast) var(--ease);
}
.log-check-wrap:hover .hep-check-box {
  border-color: var(--n-fg);
}
.hep-check:focus-visible + .hep-check-box {
  outline: 2px solid var(--n-focus);
  outline-offset: 2px;
}
.hep-check:checked + .hep-check-box {
  background: var(--n-fg);
  border-color: var(--n-fg);
}
.hep-check:checked + .hep-check-box::after {
  content: "";
  width: 5px;
  height: 9px;
  border-right: 2px solid var(--n-bg);
  border-bottom: 2px solid var(--n-bg);
  transform: rotate(42deg) translate(-1px, -1px);
}

.hep-footer {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  justify-content: space-between;
  gap: var(--s-2) var(--s-4);
  padding-top: var(--s-4);
}
.hep-safety {
  font-size: var(--t-xs);
  line-height: 1.45;
  color: var(--n-mute);
}
.hep-footer__code {
  flex: none;
}

/* ---- Responsive Breakpoints -------------------------------------------- */
@media (max-width: 959px) {
  .hep-sheet {
    margin-top: 0;
    border-inline: 0;
    padding: var(--s-5);
  }
  .patient-grid .n-span-4,
  .patient-grid .n-span-2,
  .patient-grid .n-span-3 {
    grid-column: span 6;
  }
}

@media (max-width: 639px) {
  body {
    padding-bottom: var(--s-6);
  }
  .hep-toolbar__inner {
    padding: var(--s-2) var(--s-3);
    gap: var(--s-2);
  }
  .hep-toolbar__right {
    width: 100%;
    justify-content: flex-start;
    gap: var(--s-1);
  }
  .hep-toolbar .n-btn {
    padding-inline: var(--s-2);
    font-size: var(--t-xs);
    letter-spacing: .04em;
  }
  .hep-sheet {
    padding: var(--s-4) var(--s-3);
  }
  .masthead {
    align-items: flex-start;
    gap: var(--s-3);
  }
  .masthead__copy {
    flex: 1 1 0;
  }
  .masthead__title {
    font-size: var(--t-xl);
    overflow-wrap: break-word;
  }
  .patient-grid > * {
    grid-column: span 4;
  }
  .ex-row {
    grid-template-columns: 1fr;
    gap: var(--s-3);
    padding-block: var(--s-4);
  }
  .ex-prog-row {
    grid-template-columns: 1fr;
    gap: 2px;
  }
  .adherence-table {
    max-width: 100%;
  }
  .adherence-table th:first-child,
  .adherence-table td:first-child {
    width: 48px;
  }
}

/* ---- Print Layout Perfection (4 US Letter Portrait Pages) -------------- */
@page {
  size: letter portrait;
  margin: 0.45in;
}

@media print {
  .no-print {
    display: none;
  }
  body {
    padding-bottom: 0;
    font-size: 11px;
    line-height: 1.32;
  }
  .hep-shell {
    max-width: none;
  }
  .hep-sheet {
    margin-top: 0;
    border: 0;
    padding: 0;
  }
  [data-guides="on"] [contenteditable="true"],
  [contenteditable="true"] {
    border-color: transparent;
    border-style: solid;
    padding: 0;
    background: transparent;
  }
  [data-guides="on"] .ex-cues,
  .ex-cues {
    padding-left: 18px;
  }
  .n-input::placeholder,
  textarea::placeholder {
    color: transparent;
    opacity: 0;
  }
  textarea.hep-autogrow {
    display: none;
  }
  .print-mirror {
    display: block;
  }

  /* Restore 12-column patient strip in print */
  .n-grid {
    grid-template-columns: repeat(12, minmax(0, 1fr));
    gap: var(--s-3);
  }
  .patient-grid .n-span-4 {
    grid-column: span 4;
  }
  .patient-grid .n-span-2 {
    grid-column: span 2;
  }
  .patient-grid .n-span-3 {
    grid-column: span 3;
  }

  /* Page 1 compact top block */
  .masthead {
    padding-bottom: 16px;
    align-items: center;
  }
  .masthead__title {
    font-size: 24px;
  }
  .masthead__sub {
    font-size: 10px;
  }
  .masthead__mark .n-dm svg {
    height: 26px;
  }

  .patient-strip {
    padding-block: 14px 16px;
  }
  .patient-field .n-label {
    font-size: 9.5px;
  }
  .patient-field .n-input {
    min-height: 22px;
    padding: 2px 0;
    font-size: 11px;
    border-bottom-style: solid;
    border-bottom-color: var(--n-mute);
  }

  .precaution-strip {
    padding-block: 16px;
    break-inside: avoid;
    page-break-inside: avoid;
  }
  .precaution-bar {
    padding: 3px 0 3px 12px;
    gap: 4px;
  }
  .precaution-tag {
    min-height: 20px;
    padding: 0 8px;
    font-size: 9.5px;
  }
  .precaution-headline {
    font-size: 14px;
  }
  .precaution-detail {
    font-size: 11px;
    line-height: 1.35;
  }

  /* Exercise rows: 01-03 Page 1 | 04-06 Page 2 | 07-09 Page 3 | 10-11 + Notes/Log Page 4 */
  .ex-row {
    grid-template-columns: minmax(0, 32fr) minmax(0, 68fr);
    gap: 16px;
    padding-block: 16px;
    min-height: 215px;
  }
  .ex-plate {
    padding: 0;
  }
  .ex-body {
    gap: 6px;
  }
  .ex-head {
    gap: 8px;
  }
  .ex-num {
    font-size: 11.5px;
  }
  .ex-title {
    font-size: 15px;
  }
  .ex-dosing-mirror {
    font-size: 11.25px;
    font-weight: 500;
    line-height: 1.32;
    padding-bottom: 2px;
  }
  .ex-cues {
    font-size: 11px;
    line-height: 1.38;
    gap: 4px;
  }
  .ex-prog-row {
    grid-template-columns: auto minmax(0, 1fr);
    gap: 8px;
    padding-top: 2px;
  }
  .ex-micro {
    font-size: 9.5px;
  }
  .ex-prog {
    font-size: 10.75px;
    line-height: 1.35;
  }
  .ex-notes-row {
    align-items: end;
    gap: 8px;
    padding-top: 3px;
  }
  .ex-notes-row .ex-micro {
    padding-bottom: 2px;
  }
  .ex-notes-row[data-has-notes="false"] .ex-notes-mirror {
    display: none;
  }
  .ex-notes-row[data-has-notes="false"] .ex-notes-line {
    display: block;
  }
  .ex-notes-row[data-has-notes="true"] .ex-notes-mirror {
    display: block;
    font-size: 10.75px;
    line-height: 1.32;
    padding-bottom: 2px;
    border-bottom: var(--hair) solid var(--n-line);
  }
  .ex-notes-line span {
    height: 16px;
  }

  /* Bottom Section on Page 4 (paired cleanly with 4-Week Adherence) */
  .session-notes-section {
    break-before: page;
    page-break-before: always;
    padding-block: 4px 12px;
  }
  .session-notes-box[data-has-notes="false"] .session-notes-mirror {
    display: none;
  }
  .session-notes-box[data-has-notes="false"] .session-notes-lines {
    display: block;
  }
  .session-notes-box[data-has-notes="true"] .session-notes-mirror {
    display: block;
    font-size: 10.5px;
    line-height: 1.35;
    padding-top: 3px;
  }
  .session-notes-lines span {
    height: 17px;
  }

  .adherence-section {
    padding-block: 10px 12px;
    gap: 5px;
  }
  .adherence-table {
    max-width: 340px;
  }
  .adherence-table thead th {
    font-size: 9.5px;
    padding-bottom: 3px;
  }
  .adherence-table th:first-child,
  .adherence-table td:first-child {
    width: 52px;
  }
  .adherence-wk {
    font-size: 9.5px;
  }
  .log-check-wrap {
    min-width: 24px;
    min-height: 22px;
  }
  .hep-check-box {
    width: 13px;
    height: 13px;
    border-color: var(--n-fg);
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }
  .hep-check:checked + .hep-check-box {
    background: var(--n-fg);
    border-color: var(--n-fg);
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }
  .hep-check:checked + .hep-check-box::after {
    width: 3px;
    height: 7px;
  }

  .hep-footer {
    padding-top: 8px;
  }
  .hep-safety {
    font-size: 10px;
  }
}
""".strip()


def build_js() -> str:
    return """
(function () {
  'use strict';

  var STORAGE_KEY = 'hep_sh_11_minimal_v3';
  var PREV_STORAGE_KEY = 'hep_sh_10_minimal_v2';
  var defaultsEl = document.getElementById('hep-defaults');
  var DEFAULTS = defaultsEl ? JSON.parse(defaultsEl.textContent) : {};

  var root = document.documentElement;
  var saveStatusEl = document.getElementById('save-status');
  var btnGuides = document.getElementById('btn-guides');
  var btnTheme = document.getElementById('btn-theme');
  var btnReset = document.getElementById('btn-reset');
  var btnPrint = document.getElementById('btn-print');

  var resetTimer = null;
  var saveTimer = null;

  function shiftExerciseKeys(map) {
    var out = {};
    if (!map || typeof map !== 'object') return out;
    Object.keys(map).forEach(function (k) {
      var m = /^exercises\\.(\\d+)\\.(.+)$/.exec(k);
      if (m) {
        out['exercises.' + (parseInt(m[1], 10) + 1) + '.' + m[2]] = map[k];
      } else {
        out[k] = map[k];
      }
    });
    return out;
  }

  function loadState() {
    try {
      var raw = localStorage.getItem(STORAGE_KEY);
      if (raw) {
        var parsed = JSON.parse(raw);
        return (parsed && typeof parsed === 'object') ? parsed : {};
      }
      var prevRaw = localStorage.getItem(PREV_STORAGE_KEY);
      if (prevRaw) {
        var prev = JSON.parse(prevRaw);
        if (prev && typeof prev === 'object') {
          var migrated = {
            theme: prev.theme,
            guides: prev.guides,
            savedAt: prev.savedAt,
            fields: shiftExerciseKeys(prev.fields),
            lists: shiftExerciseKeys(prev.lists),
            checks: prev.checks || {}
          };
          localStorage.setItem(STORAGE_KEY, JSON.stringify(migrated));
          return migrated;
        }
      }
      return {};
    } catch (e) {
      return {};
    }
  }

  var state = loadState();
  if (!state.fields) state.fields = {};
  if (!state.lists) state.lists = {};
  if (!state.checks) state.checks = {};

  function formatTime(date) {
    var h = String(date.getHours()).padStart(2, '0');
    var m = String(date.getMinutes()).padStart(2, '0');
    var s = String(date.getSeconds()).padStart(2, '0');
    return h + ':' + m + ':' + s;
  }

  function setStatus(text) {
    if (saveStatusEl) saveStatusEl.textContent = text;
  }

  function persistNow(label) {
    try {
      state.savedAt = new Date().toISOString();
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
      setStatus((label || 'Saved') + ' · ' + formatTime(new Date()));
    } catch (e) {
      setStatus('Storage unavailable');
    }
  }

  function scheduleSave() {
    if (saveTimer) clearTimeout(saveTimer);
    saveTimer = setTimeout(function () {
      persistNow('Saved');
    }, 150);
  }

  function getNested(obj, path) {
    var parts = path.split('.');
    var cur = obj;
    for (var i = 0; i < parts.length; i++) {
      if (cur == null) return undefined;
      cur = cur[parts[i]];
    }
    return cur;
  }

  function autoResize(ta) {
    if (!ta) return;
    ta.style.height = 'auto';
    ta.style.height = ta.scrollHeight + 'px';
  }

  function findNotesHost(el) {
    var node = el.parentElement;
    while (node && node !== document.body) {
      if (node.hasAttribute('data-has-notes')) return node;
      node = node.parentElement;
    }
    return null;
  }

  function syncMirror(el) {
    if (!el || el.tagName !== 'TEXTAREA') return;
    var parent = el.parentElement;
    if (parent) {
      var mirror = parent.querySelector('.print-mirror');
      if (mirror) mirror.textContent = el.value;
    }
    var host = findNotesHost(el);
    if (host) {
      host.setAttribute('data-has-notes', el.value.trim().length > 0 ? 'true' : 'false');
    }
  }

  function syncAllPrintMirrors() {
    var areas = document.querySelectorAll('textarea.hep-autogrow');
    Array.prototype.forEach.call(areas, function (ta) {
      autoResize(ta);
      syncMirror(ta);
    });
  }

  function applyTheme(theme, shouldPersist) {
    var next = theme === 'dark' ? 'dark' : 'light';
    root.setAttribute('data-theme', next);
    state.theme = next;
    if (btnTheme) {
      btnTheme.setAttribute('aria-pressed', next === 'dark' ? 'true' : 'false');
      btnTheme.textContent = next === 'dark' ? 'Light' : 'Dark';
    }
    if (shouldPersist) persistNow('Saved');
  }

  function applyGuides(on, shouldPersist) {
    var enabled = on === true;
    root.setAttribute('data-guides', enabled ? 'on' : 'off');
    state.guides = enabled;
    if (btnGuides) {
      btnGuides.setAttribute('aria-pressed', enabled ? 'true' : 'false');
      btnGuides.textContent = enabled ? 'Guides: On' : 'Guides';
    }
    if (shouldPersist) persistNow('Saved');
  }

  function renderList(el, items) {
    el.textContent = '';
    var list = Array.isArray(items) && items.length ? items : [''];
    list.forEach(function (text) {
      var li = document.createElement('li');
      li.textContent = text;
      el.appendChild(li);
    });
  }

  function extractList(el) {
    var lis = el.querySelectorAll('li');
    if (lis.length) {
      return Array.prototype.map.call(lis, function (li) {
        return li.textContent.trim();
      }).filter(function (t) {
        return t.length > 0;
      });
    }
    var txt = el.textContent.trim();
    return txt ? txt.split(/\\r?\\n/).map(function (s) { return s.trim(); }).filter(Boolean) : [];
  }

  function hydrateDom() {
    applyTheme(state.theme || root.getAttribute('data-theme') || 'light', false);
    applyGuides(state.guides === true, false);

    var fieldEls = document.querySelectorAll('[data-edit-key]');
    Array.prototype.forEach.call(fieldEls, function (el) {
      var key = el.getAttribute('data-edit-key');
      var saved = Object.prototype.hasOwnProperty.call(state.fields, key)
        ? state.fields[key]
        : getNested(DEFAULTS, key);
      var val = saved == null ? '' : String(saved);
      if (el.tagName === 'INPUT' || el.tagName === 'TEXTAREA') {
        el.value = val;
      } else {
        el.textContent = val;
      }
    });

    var listEls = document.querySelectorAll('[data-edit-list]');
    Array.prototype.forEach.call(listEls, function (el) {
      var key = el.getAttribute('data-edit-list');
      var items = Object.prototype.hasOwnProperty.call(state.lists, key)
        ? state.lists[key]
        : getNested(DEFAULTS, key);
      renderList(el, items || []);
    });

    var checks = document.querySelectorAll('[data-check-key]');
    Array.prototype.forEach.call(checks, function (cb) {
      var key = cb.getAttribute('data-check-key');
      cb.checked = !!state.checks[key];
    });

    syncAllPrintMirrors();

    if (state.savedAt) {
      var dt = new Date(state.savedAt);
      if (!isNaN(dt.getTime())) {
        setStatus('Saved · ' + formatTime(dt));
        return;
      }
    }
    setStatus('Saved');
  }

  function bindEvents() {
    var inputs = document.querySelectorAll('input[data-edit-key], textarea[data-edit-key]');
    Array.prototype.forEach.call(inputs, function (el) {
      el.addEventListener('input', function () {
        var key = el.getAttribute('data-edit-key');
        state.fields[key] = el.value;
        if (el.tagName === 'TEXTAREA') {
          autoResize(el);
          syncMirror(el);
        }
        scheduleSave();
      });
      el.addEventListener('blur', function () {
        persistNow('Saved');
      });
    });

    var editables = document.querySelectorAll('[contenteditable="true"][data-edit-key]');
    Array.prototype.forEach.call(editables, function (el) {
      el.addEventListener('keydown', function (e) {
        if (e.key === 'Enter' && el.tagName !== 'P') {
          e.preventDefault();
          el.blur();
        }
      });
      el.addEventListener('input', function () {
        var key = el.getAttribute('data-edit-key');
        state.fields[key] = el.textContent;
        scheduleSave();
      });
      el.addEventListener('blur', function () {
        persistNow('Saved');
      });
    });

    var lists = document.querySelectorAll('[contenteditable="true"][data-edit-list]');
    Array.prototype.forEach.call(lists, function (el) {
      el.addEventListener('input', function () {
        var key = el.getAttribute('data-edit-list');
        state.lists[key] = extractList(el);
        scheduleSave();
      });
      el.addEventListener('blur', function () {
        var key = el.getAttribute('data-edit-list');
        var items = extractList(el);
        state.lists[key] = items;
        if (!el.querySelectorAll('li').length) {
          renderList(el, items);
        }
        persistNow('Saved');
      });
    });

    var checks = document.querySelectorAll('[data-check-key]');
    Array.prototype.forEach.call(checks, function (cb) {
      cb.addEventListener('change', function () {
        var key = cb.getAttribute('data-check-key');
        state.checks[key] = !!cb.checked;
        persistNow('Saved');
      });
    });

    if (btnGuides) {
      btnGuides.addEventListener('click', function () {
        applyGuides(!(state.guides === true), true);
      });
    }
    if (btnTheme) {
      btnTheme.addEventListener('click', function () {
        var current = root.getAttribute('data-theme') || 'light';
        applyTheme(current === 'dark' ? 'light' : 'dark', true);
      });
    }
    if (btnPrint) {
      btnPrint.addEventListener('click', function () {
        syncAllPrintMirrors();
        window.print();
      });
    }
    if (btnReset) {
      btnReset.addEventListener('click', function () {
        if (btnReset.getAttribute('data-confirm') !== 'pending') {
          btnReset.setAttribute('data-confirm', 'pending');
          btnReset.textContent = 'Confirm?';
          btnReset.classList.add('hep-btn--confirm');
          if (resetTimer) clearTimeout(resetTimer);
          resetTimer = setTimeout(clearResetConfirm, 4000);
        } else {
          performReset();
        }
      });
    }

    window.addEventListener('beforeprint', syncAllPrintMirrors);
    window.addEventListener('resize', function () {
      var areas = document.querySelectorAll('textarea.hep-autogrow');
      Array.prototype.forEach.call(areas, autoResize);
    });
  }

  function clearResetConfirm() {
    if (resetTimer) {
      clearTimeout(resetTimer);
      resetTimer = null;
    }
    if (btnReset) {
      btnReset.removeAttribute('data-confirm');
      btnReset.textContent = 'Reset';
      btnReset.classList.remove('hep-btn--confirm');
    }
  }

  function performReset() {
    clearResetConfirm();
    var keepTheme = state.theme || 'light';
    var keepGuides = state.guides === true;
    state = {
      theme: keepTheme,
      guides: keepGuides,
      fields: {},
      lists: {},
      checks: {}
    };
    try {
      localStorage.removeItem(STORAGE_KEY);
    } catch (e) {}
    hydrateDom();
    persistNow('Reset');
  }

  hydrateDom();
  bindEvents();
})();
""".strip()


def build_html() -> Path:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    tokens_css = TOKENS_PATH.read_text(encoding="utf-8").strip()
    dotmatrix_js = DOTMATRIX_PATH.read_text(encoding="utf-8").strip()
    custom_css = build_custom_css()
    app_js = build_js()

    defaults_obj = {
        "programCode": data["programCode"],
        "programTitle": data["programTitle"],
        "programSubtitle": data["programSubtitle"],
        "patientFields": data["patientFields"],
        "precaution": data["precaution"],
        "safetyLine": data["safetyLine"],
        "exercises": [
            {
                "num": ex["num"],
                "title": ex["title"],
                "dosing": ex["dosing"],
                "cues": ex["cues"],
                "progression": ex["progression"],
                "clinicianNotes": "",
            }
            for ex in data["exercises"]
        ],
        "sessionNotes": "",
    }
    defaults_json = json.dumps(defaults_obj, ensure_ascii=False).replace("</", "<\\/")

    ex_rows_parts = []
    for ex_idx, ex in enumerate(data["exercises"]):
        data_uri = load_base64_jpeg(ex["imageFile"])
        cues_li = "\n".join(f"<li>{esc(c)}</li>" for c in ex["cues"])
        ex_rows_parts.append(
            f"""
      <article class="ex-row" data-ex-num="{esc(ex['num'])}">
        <div class="ex-plate" data-theme="light">
          <img src="{data_uri}" alt="Exercise {esc(ex['num'])}: {esc(ex['title'])}" width="960" height="720">
        </div>
        <div class="ex-body">
          <div class="ex-head">
            <span class="ex-num">{esc(ex['num'])}</span>
            <h3 class="ex-title" contenteditable="true" data-edit-key="exercises.{ex_idx}.title">{esc(ex['title'])}</h3>
          </div>

          <div class="ex-dosing-wrap">
            <textarea id="ex-{ex_idx}-dosing" rows="1" class="ex-dosing hep-autogrow" data-edit-key="exercises.{ex_idx}.dosing" aria-label="Exercise {esc(ex['num'])} dosing">{esc(ex['dosing'])}</textarea>
            <div class="print-mirror ex-dosing-mirror" aria-hidden="true">{esc(ex['dosing'])}</div>
          </div>

          <ul class="ex-cues" contenteditable="true" data-edit-list="exercises.{ex_idx}.cues">
            {cues_li}
          </ul>

          <div class="ex-prog-row">
            <span class="n-label ex-micro">PROGRESSION</span>
            <p class="ex-prog" contenteditable="true" data-edit-key="exercises.{ex_idx}.progression">{esc(ex['progression'])}</p>
          </div>

          <div class="ex-notes-row" data-has-notes="false">
            <label class="n-label ex-micro" for="ex-{ex_idx}-notes">NOTES</label>
            <div class="ex-notes-field">
              <textarea id="ex-{ex_idx}-notes" rows="1" class="n-input hep-autogrow ex-notes-input" data-edit-key="exercises.{ex_idx}.clinicianNotes" placeholder="Clinician notes..."></textarea>
              <div class="print-mirror ex-notes-mirror" aria-hidden="true"></div>
              <div class="ex-notes-line" aria-hidden="true"><span></span></div>
            </div>
          </div>
        </div>
      </article>"""
        )
    exercises_html = "\n".join(ex_rows_parts)

    days = [
        ("mon", "Monday"),
        ("tue", "Tuesday"),
        ("wed", "Wednesday"),
        ("thu", "Thursday"),
        ("fri", "Friday"),
        ("sat", "Saturday"),
        ("sun", "Sunday"),
    ]
    log_rows_parts = []
    for wk in range(1, 5):
        day_cells = []
        for day_code, day_name in days:
            day_cells.append(
                f'<td><label class="log-check-wrap"><input type="checkbox" class="hep-check" data-check-key="log.w{wk}.{day_code}" aria-label="Week {wk} {day_name} completed"><span class="hep-check-box" aria-hidden="true"></span></label></td>'
            )
        log_rows_parts.append(
            f"""
            <tr>
              <th scope="row" class="adherence-wk">WK 0{wk}</th>
              {''.join(day_cells)}
            </tr>"""
        )
    log_rows_html = "\n".join(log_rows_parts)

    pf = data["patientFields"]
    prec = data["precaution"]

    full_html = f"""<!doctype html>
<html lang="en" data-theme="light" data-guides="off">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(data['programTitle'])} — {esc(data['programCode'])}</title>
<style>
{tokens_css}
</style>
<style>
{custom_css}
</style>
</head>
<body>
<a class="hep-skip n-label" href="#main">Skip to program</a>

<header class="hep-toolbar no-print" aria-label="Clinician editing toolbar">
  <div class="hep-shell hep-toolbar__inner">
    <div class="hep-toolbar__left">
      <span class="n-label hep-code">{esc(data['programCode'])}</span>
      <span class="hep-sep" aria-hidden="true">/</span>
      <span class="hep-save-status" id="save-status" aria-live="polite">Saved</span>
    </div>
    <div class="hep-toolbar__right">
      <button type="button" id="btn-guides" class="n-btn hep-btn--sm" aria-pressed="false">Guides</button>
      <button type="button" id="btn-theme" class="n-btn hep-btn--sm" aria-pressed="false" aria-label="Toggle dark or light theme">Dark</button>
      <button type="button" id="btn-reset" class="n-btn n-btn--ghost hep-btn--sm">Reset</button>
      <button type="button" id="btn-print" class="n-btn n-btn--primary hep-btn--sm">Print / Save PDF</button>
    </div>
  </div>
</header>

<main id="main" class="hep-shell hep-sheet">

  <header class="masthead">
    <div class="masthead__copy">
      <h1 class="n-h2 masthead__title" contenteditable="true" data-edit-key="programTitle">{esc(data['programTitle'])}</h1>
      <p class="n-label masthead__sub" contenteditable="true" data-edit-key="programSubtitle">{esc(data['programSubtitle'])}</p>
    </div>
    <div class="masthead__mark">
      <span data-dotmatrix="{len(data['exercises'])} EX" data-ghost="false" style="--dm-size:32px"></span>
    </div>
  </header>

  <section class="patient-strip" aria-label="Patient details">
    <div class="n-grid patient-grid">
      <div class="n-span-4 patient-field">
        <label class="n-label" for="pf-patientName">PATIENT</label>
        <input id="pf-patientName" class="n-input" type="text" data-edit-key="patientFields.patientName" value="{esc(pf['patientName'])}" placeholder="Patient name">
      </div>
      <div class="n-span-2 patient-field">
        <label class="n-label" for="pf-date">DATE</label>
        <input id="pf-date" class="n-input" type="text" data-edit-key="patientFields.date" value="{esc(pf['date'])}" placeholder="YYYY-MM-DD">
      </div>
      <div class="n-span-3 patient-field">
        <label class="n-label" for="pf-clinician">CLINICIAN</label>
        <input id="pf-clinician" class="n-input" type="text" data-edit-key="patientFields.clinician" value="{esc(pf['clinician'])}" placeholder="PT name">
      </div>
      <div class="n-span-3 patient-field">
        <label class="n-label" for="pf-frequency">FREQUENCY</label>
        <input id="pf-frequency" class="n-input" type="text" data-edit-key="patientFields.frequency" value="{esc(pf['frequency'])}" placeholder="3-4x / week">
      </div>
    </div>
  </section>

  <section class="precaution-strip" aria-label="Program precaution">
    <div class="precaution-bar">
      <div class="precaution-top">
        <span class="n-chip precaution-tag" contenteditable="true" data-edit-key="precaution.tag">{esc(prec['tag'])}</span>
        <h2 class="n-h3 n-signal precaution-headline" contenteditable="true" data-edit-key="precaution.headline">{esc(prec['headline'])}</h2>
      </div>
      <p class="precaution-detail" contenteditable="true" data-edit-key="precaution.detail">{esc(prec['detail'])}</p>
    </div>
  </section>

  <section class="ex-list" aria-label="Exercises">
    {exercises_html}
  </section>

  <section class="session-notes-section" aria-label="Additional clinician notes">
    <div class="session-notes-box" data-has-notes="false">
      <label class="n-label" for="session-notes">ADDITIONAL NOTES</label>
      <textarea id="session-notes" rows="2" class="n-input hep-autogrow session-notes-input" data-edit-key="sessionNotes" placeholder="Follow-up notes, load progression, or return-to-fly clearance..."></textarea>
      <div class="print-mirror session-notes-mirror" aria-hidden="true"></div>
      <div class="session-notes-lines" aria-hidden="true"><span></span><span></span><span></span></div>
    </div>
  </section>

  <section class="adherence-section" aria-label="4-week adherence check">
    <div class="adherence-head">
      <span class="n-label">4-WEEK ADHERENCE</span>
      <span class="n-label">CHECK COMPLETED DAYS</span>
    </div>
    <table class="adherence-table">
      <thead>
        <tr>
          <th scope="col">WEEK</th>
          <th scope="col" title="Monday">M</th>
          <th scope="col" title="Tuesday">T</th>
          <th scope="col" title="Wednesday">W</th>
          <th scope="col" title="Thursday">T</th>
          <th scope="col" title="Friday">F</th>
          <th scope="col" title="Saturday">S</th>
          <th scope="col" title="Sunday">S</th>
        </tr>
      </thead>
      <tbody>
        {log_rows_html}
      </tbody>
    </table>
  </section>

  <footer class="hep-footer">
    <p class="hep-safety" contenteditable="true" data-edit-key="safetyLine">{esc(data['safetyLine'])}</p>
    <span class="n-label hep-footer__code">{esc(data['programCode'])}</span>
  </footer>

</main>

<script id="hep-defaults" type="application/json">{defaults_json}</script>
<script>
{dotmatrix_js}
</script>
<script>
{app_js}
</script>
</body>
</html>
"""
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(full_html, encoding="utf-8")
    return OUT_PATH


if __name__ == "__main__":
    out = build_html()
    size_kb = out.stat().st_size / 1024.0
    print(f"Generated: {out} ({size_kb:.1f} KB)")
