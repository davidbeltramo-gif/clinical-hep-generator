# Offline Clinical HEP Generator (`HEP-SH-11`)

> **Live Interactive Demo:** https://hep-sh-11-demo.netlify.app — zero login, zero cloud upload, click any field to edit and print.
> Built by a practicing physical therapist from one clinical JSON spec into synchronized offline HTML, Word (`.docx`), and print-ready US Letter PDF.

A privacy-first, single-source Home Exercise Program (HEP) publishing pipeline designed for outpatient physical therapy. From one structured clinical JSON specification (`program_data.json`) and 11 biomechanically audited monochrome exercise plates, Python build scripts compile two synchronized, clinician-editable deliverables:

1. **Single-File Editable HTML (`out/Patient_Home_Exercise_Program_Editable.html`)** — Runs 100% offline with zero external scripts, remote fonts, or cloud uploads; supports inline editing with local `localStorage` autosave and clean US Letter print output.
2. **Editable Microsoft Word Handout (`out/Patient_Home_Exercise_Program_Editable.docx`)** — Built via explicit OOXML table layout, non-splitting exercise rows (`w:cantSplit`), dynamic `PAGE`/`NUMPAGES` footer fields, and right-aligned tab-leader lines for typed or handwritten clinician notes.

Building this workflow for private-pay outpatient sessions underscored the same core product principles that matter across enterprise digital musculoskeletal (MSK) platforms: visual biomechanical accuracy, low-friction clinician editing, uncluttered patient guidance, and strict respect for patient privacy.

---

## Design Principles (Nothing x Instrument System)

- **Monochrome Hierarchy:** Pure black (`#000000`), off-white paper/surface tones (`#F4F4F2` / `#FFFFFF`), dark-mode tokens (`#0E0E0E` / `#1A1A1A`), and `1px` structural hairlines carry all layout separation without gradients, drop shadows, or decorative stock chrome.
- **Three Typographic Voices:** Clean sans-serif for exercise reading and cues, uppercase monospace (`letter-spacing: 0.12em`) for spec-sheet metadata (`PATIENT`, `PROGRESSION`, `NOTES`, `WK 01–WK 04`), and a zero-dependency 5x7 SVG dot-matrix display badge (`11 EX`) in the masthead.
- **One Red Clinical Signal (`#D71921`):** Red is strictly reserved for the `STOP / REMOVE` clinical precaution strip (`Remove chest flys from independent strength training program`) so contraindications draw immediate visual attention without competing against colored UI badges.
- **Offline Privacy-by-Design:** All exercise images are embedded as base64 JPEGs inside the standalone HTML deliverable, design tokens are inlined, and clinician/patient edits remain strictly in local browser storage.

---

## System Architecture

```mermaid
flowchart LR
    A["Clinical Spec\n(program_data.json — 11 Exercises)"] --> B["Asset Pipeline\n(normalize_assets.py / Pillow)"]
    I["Audited Exercise Plates\n(Monochrome 4:3 Studio Art)"] --> B
    B --> C["Editable HTML Builder\n(build_html.py)"]
    B --> D["Editable Word Builder\n(build_docx.py / OOXML)"]
    A --> C
    A --> D
    C --> E["Single-File Offline HTML\n(localStorage v2->v3 + Print Mirror)"]
    D --> F["Editable Word (.docx)\n(w:cantSplit + Leader Notes)"]
    E --> G["QA Gate\n(Design Lint + Headless Browser PDF)"]
    F --> G
    G --> H["Print-Ready US Letter\nPatient Handout"]

    classDef mono fill:#000000,stroke:#FFFFFF,color:#FFFFFF,stroke-width:1.5px;
    classDef surface fill:#F4F4F2,stroke:#000000,color:#000000,stroke-width:1.5px;
    classDef qa fill:#D71921,stroke:#D71921,color:#FFFFFF,stroke-width:1.5px;
    class A,I,E,F,H surface;
    class B,C,D mono;
    class G qa;
```

### Repository Structure

| Path | Role |
| :--- | :--- |
| `program_data.json` | Single source of truth for program metadata, precaution banner, safety footer, and all 11 exercises (`01`–`11`) |
| `normalize_assets.py` | Pillow pipeline converting raw illustrations into pure `#FFFFFF` neutral monochrome `960x720` (4:3) PNG + JPEG plates |
| `build_html.py` | Compiles CSS design tokens, offline SVG dot-matrix renderer, base64 images, `localStorage` state + migration, and print CSS into one HTML file |
| `build_docx.py` | Generates a matching editable `.docx` handout using fixed `dxa` table grids, `w:cantSplit` pagination rules, and OOXML footer fields |
| `assets/` | Normalized 4:3 monochrome PNG (for Word) and JPEG (for inline HTML) exercise plates |
| `out/` | Generated HTML, `.docx`, and verified print PDF deliverables |

---

## Clinical QA Case Study (`HEP-SH-11`)

Patients follow the illustration before they read the paragraph. Every plate in this 11-exercise shoulder, core, and functional strength program went through iterative physical therapist review to eliminate subtle setup errors before entering the build pipeline:

| # | Exercise | Plate Asset | Clinical QA Audit & Biomechanical Corrections |
| :--- | :--- | :--- | :--- |
| `01` | **Monkey Bar Hang (Neutral Grip)** | `assets/ex00_monkey_bar_hang.png` | Inserted as the lead-off overhead decompression exercise; verified neutral palms-inward shoulder-width grip, straight arms, stacked ribcage posture, and foot-assisted step-down cue without dropping. |
| `02` | **PVC "Dislocate" (Pass-Through)** | `assets/ex01_pvc_dislocate.png` | Corrected early narrower overhead grip to a wide overhand grip near the ends of a shoulder-height PVC pipe with locked straight elbows arcing cleanly overhead and behind the hips. |
| `03` | **Band External Rotation (ER) with Towel Roll** | `assets/ex02_band_er_towel.png` | Caught two compounding errors in early drafts: raised the band anchor from knee/thigh height to **hip height** on the non-working side, and tightened elbow flexion from ~110 deg back to a locked **90 deg** with a rolled towel pinned to the ribs and a slight upward-diagonal pull. |
| `04` | **Band Internal Rotation (IR) with Towel Roll** | `assets/ex03_band_ir_towel.png` | Verified **mid-arm height** band anchor on the working side, 90-degree elbow lock with towel roll pinned, and downward-diagonal inward rotation without anterior shoulder rolling. |
| `05` | **PNF Diagonal Extension** | `assets/ex04_pnf_extension.png` | Standardized high band anchor D2 extension mechanics: starting high-outside in flexion (`THUMB UP`) and pulling diagonally across to the opposite hip (`THUMB DOWN`) with a straight elbow and square torso. |
| `06` | **Front Plank on Elbows** | `assets/ex05_front_plank.png` | Added explicit **posterior pelvic tilt** ("tuck tailbone") rotational arrow and alignment axis with elbows stacked under shoulders to cue glute engagement and prevent lumbar sag. |
| `07` | **Side Plank on Elbows** | `assets/ex06_side_plank.png` | Replaced ambiguous single-frame posture with a two-panel progression: baseline static hold with top hand on hip and alignment line (left), followed by the later reach-through / reach-up thoracic rotation upgrade (right). |
| `08` | **Supine Plank on Elbows** | `assets/ex07_supine_plank.png` | Audited cervical and shoulder mechanics: elbows directly under shoulders pressing into the mat to lift the chest, glutes squeezed along a straight ear-to-heel line, and chin gently tucked so the head does not drop backward. |
| `09` | **TRX Rows** | `assets/ex09_trx_rows.png` | Built a two-panel angle progression showing a more upright starter lean (left) progressing toward near-horizontal resistance (right) with elbows tracking close to ribs. |
| `10` | **Unilateral Weight Plate Carry (45# Plate)** | `assets/ex10_plate_carry.png` | Enforced a visible 1–2 inch gap between the 45 lb plate and outer thigh, paired with vertical/horizontal plumb reference lines to cue level shoulders and hips with zero lateral lean. |
| `11` | **Single-Arm Overhead (OH) Press — Elbow Tight, Neutral Wrist** | `assets/ex08_oh_press.png` | Converted from bilateral dumbbell pressing to a unilateral single-arm press (free arm hanging relaxed) with a neutral hammer grip (palm inward, straight wrist) and working elbow tucked ~30 deg forward in the scapular plane. |

---

## Technical Highlights

### 1. Single-Source Clinical Schema (`program_data.json`)
All patient header defaults, the `#D71921` precaution banner, safety footer, and all 11 exercise objects (`num`, `title`, `dosing`, `imageFile`, `cues`, `progression`) live in one JSON document so HTML and Word outputs never diverge.

### 2. Studio-White Image Normalization (`normalize_assets.py`)
Uses Pillow (`PIL.Image`) to convert raw illustrations to pure greyscale (`L`), snap near-white background values (`> 244 -> 255`) to pure `#FFFFFF` so handouts print cleanly without grey ink boxes, compute a tight bounding box around ink pixels, and center every exercise inside a uniform `960x720` (4:3) canvas with 5% studio padding. Outputs both lossless PNG (Word) and compact Q92 JPEG (HTML base64 embedding).

### 3. Zero-Dependency Offline HTML + Zero-Loss `localStorage` Schema Migration (`build_html.py`)
- **Inline Editing:** Clinicians click any title, `contenteditable` cue bullet, progression line, or auto-growing dosing/note `<textarea>` and see live `Saved · HH:MM:SS` status. A toolbar (`Guides`, `Dark`, `Reset` with two-step confirmation, `Print / Save PDF`) stays visible on screen and hides cleanly in print.
- **Zero-Loss `v2 -> v3` Key Migration:** When `#01 Monkey Bar Hang` was inserted at index `0` (`HEP-SH-10` -> `HEP-SH-11`), existing clinician edits stored under `hep_sh_10_minimal_v2` would have shifted off by one exercise. On load, `loadState()` checks for `hep_sh_11_minimal_v3` and, if absent, reads `hep_sh_10_minimal_v2` and applies `shiftExerciseKeys()` to remap `exercises.0..9` -> `exercises.1..10` across both `fields` and `lists` while preserving patient headers, precautions, theme, guides, session notes, and adherence checkboxes.

### 4. Anti-Clipping Print Mirror CSS (`build_html.py`)
Browsers frequently truncate multi-line `<textarea>` elements during `window.print()`. Every `<textarea class="hep-autogrow">` is paired with a sibling `<div class="print-mirror">` updated continuously on `input` and before printing (`beforeprint`). During `@media print`, `<textarea>` hides and `.print-mirror` prints in full — or, if a clinician leaves an exercise/session note empty (`data-has-notes="false"`), `.ex-notes-line` renders crisp horizontal lines for handwriting with a pen.

### 5. Deterministic Word OOXML Pagination (`build_docx.py`)
Uses `python-docx` and raw `lxml` OxmlElements to enforce fixed `dxa` column grids (`2.35 in` plate / `5.15 in` clinical copy), `w:cantSplit` on every table row so no illustration splits from its cues across page boundaries, right-aligned `WD_TAB_LEADER.LINES` tab stops for clean editable note lines, and native `PAGE` / `NUMPAGES` XML fields in the running footer.

### 6. Automated Design-Lint & Headless Browser PDF QA
Before shipping updates, deliverables run through:
- **Read-only CSS Token Lint:** Flags off-system hex values, disallowed gradients, drop shadows, extra border radii, or off-spec typography.
- **Headless Browser Render Checks:** Automated captures at `390px` mobile and `1440px` desktop (both light and dark themes) plus headless US Letter PDF export to verify pagination, `print-color-adjust: exact` on the `#D71921` precaution border, and absence of horizontal overflow.

---

## Code Excerpts

### `program_data.json` (excerpt)

```json
{
  "programTitle": "Home Exercise Program",
  "programSubtitle": "Shoulder, Core & Functional Strength",
  "programCode": "HEP-SH-11",
  "precaution": {
    "tag": "STOP / REMOVE",
    "headline": "Remove chest flys from independent strength training program.",
    "detail": "Pause all dumbbell, cable, and machine chest flys until cleared by your PT."
  },
  "exercises": [
    {
      "num": "01",
      "title": "Monkey Bar Hang (Neutral Grip)",
      "dosing": "2-3 sets x 30s hold  |  Neutral grip (palms facing inward)",
      "imageFile": "ex00_monkey_bar_hang.png",
      "cues": [
        "Grip overhead monkey bars with a neutral grip (palms facing inward, shoulder-width apart) and hang tall with straight arms.",
        "Keep ribs stacked down and breathe steadily; use light foot support if needed and step down cleanly without dropping."
      ],
      "progression": "Reduce foot assistance until holding crisp, pain-free 30-second unassisted hangs."
    },
    {
      "num": "03",
      "title": "Band External Rotation (ER) with Towel Roll",
      "dosing": "2-3 sets x 12-15 reps / side  |  Low anchor (hip height)",
      "imageFile": "ex02_band_er_towel.png",
      "cues": [
        "Anchor band low at hip height on non-working side; pin rolled towel between inner elbow and ribs.",
        "Keep elbow locked at 90 deg and wrist straight; rotate forearm outward on a slight upward diagonal."
      ],
      "progression": "Slow 3s return; increase band tension once 3x15 stays steady with no shoulder shrug."
    }
  ]
}
```

### `normalize_assets.py` (studio-white normalization excerpt)

```python
from pathlib import Path
from PIL import Image

TARGET_W, TARGET_H = 960, 720
PAD_X, PAD_Y = 48, 36  # ~5% margin around tight ink bounds

def normalize_plate(src_path: Path, dst_png: Path) -> None:
    gray = Image.open(src_path).convert("L")
    gray = gray.point(lambda p: 255 if p > 244 else p)

    bbox = gray.point(lambda p: 255 - p).getbbox()
    cropped = gray.crop(bbox) if bbox else gray

    avail_w, avail_h = TARGET_W - 2 * PAD_X, TARGET_H - 2 * PAD_Y
    scale = min(avail_w / cropped.width, avail_h / cropped.height)
    new_w = max(1, int(round(cropped.width * scale)))
    new_h = max(1, int(round(cropped.height * scale)))
    resized = cropped.resize((new_w, new_h), Image.Resampling.LANCZOS)

    canvas = Image.new("L", (TARGET_W, TARGET_H), 255)
    canvas.paste(resized, ((TARGET_W - new_w) // 2, (TARGET_H - new_h) // 2))

    rgb_out = canvas.convert("RGB")
    rgb_out.save(dst_png, format="PNG", optimize=True)
    rgb_out.save(dst_png.with_suffix(".jpg"), format="JPEG", quality=92, optimize=True)
```

### `build_html.py` (schema migration & print mirror excerpt)

```javascript
var STORAGE_KEY = 'hep_sh_11_minimal_v3';
var PREV_STORAGE_KEY = 'hep_sh_10_minimal_v2';

function shiftExerciseKeys(map) {
  var out = {};
  if (!map || typeof map !== 'object') return out;
  Object.keys(map).forEach(function (k) {
    var m = /^exercises\.(\d+)\.(.+)$/.exec(k);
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
```

```css
@media print {
  .no-print,
  textarea.hep-autogrow {
    display: none;
  }
  .print-mirror {
    display: block;
  }
  .ex-row {
    break-inside: avoid;
    page-break-inside: avoid;
  }
  .ex-notes-row[data-has-notes="false"] .ex-notes-mirror { display: none; }
  .ex-notes-row[data-has-notes="false"] .ex-notes-line { display: block; }
  .ex-notes-row[data-has-notes="true"] .ex-notes-mirror { display: block; }
}
```

### `build_docx.py` (`w:cantSplit` & dynamic OOXML fields excerpt)

```python
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

def set_row_cant_split(row) -> None:
    trPr = row._tr.get_or_add_trPr()
    if trPr.find(qn("w:cantSplit")) is None:
        trPr.append(OxmlElement("w:cantSplit"))

def add_field(p, field_name: str, placeholder: str = "1") -> None:
    for kind in ("begin", "instr", "separate", "text", "end"):
        run = p.add_run()
        if kind in ("begin", "separate", "end"):
            fldChar = OxmlElement("w:fldChar")
            fldChar.set(qn("w:fldCharType"), kind)
            run._r.append(fldChar)
        elif kind == "instr":
            instr = OxmlElement("w:instrText")
            instr.set(qn("xml:space"), "preserve")
            instr.text = f" {field_name} "
            run._r.append(instr)
        else:
            run.text = placeholder
```

---

## Quickstart

1. Create a virtual environment and install dependencies:
   ```bash
   python -m venv .venv
   # Windows PowerShell: .venv\Scripts\Activate.ps1
   # macOS / Linux:      source .venv/bin/activate
   pip install pillow python-docx
   ```
2. Normalize raw exercise plates into `assets/`:
   ```bash
   python normalize_assets.py
   ```
3. Build synchronized HTML and Word outputs into `out/`:
   ```bash
   python build_html.py
   python build_docx.py
   ```
4. Open `out/Patient_Home_Exercise_Program_Editable.html` directly in any modern browser (no local server or internet connection required), click any field to customize for a patient, and use **Print / Save PDF** for clean US Letter output.
