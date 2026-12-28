/**
 * Bound script DataFnB untuk Google Sheets.
 * - survei_id simpel berurutan: SRV-001, SRV-002, dst.
 * - Auto-fill poi_id, area_atau_alamat, & data kandidat saat nama_tempat dipilih (dengan fallback nama).
 * - Auto-fill survei_id & tanggal_kunjungan saat kolom kunjungan mulai diisi.
 * - Multi-select dropdown stabil dengan DocumentProperties.
 * - Menu DataFnB: Siapkan dropdown & Pisah alamat (Banyuwangi Kota).
 */
const DATAFNB_SURVEY_SHEET = "Survei";
const DATAFNB_CANDIDATE_SHEET = "Kandidat";
const DATAFNB_MULTI_SELECT_FIELDS = new Set([
  "metode_seduh",
  "biji_kopi",
  "segmen_pengunjung",
  "speciality_tags",
]);
const DATAFNB_VISIT_FIELDS = [
  "area_atau_alamat",
  "tanggal_kunjungan",
  "kategori_perkiraan",
  "format_tempat",
  "harga_americano",
  "harga_kopi_susu",
  "harga_latte",
  "harga_menu_min",
  "harga_menu_max",
  "daftar_menu_kopi_lain",
  "kapasitas_kursi",
  "indoor",
  "outdoor",
  "parkir",
  "wifi",
  "colokan_listrik",
  "mushola",
  "toilet",
  "smoking_area",
  "ruang_meeting",
  "jam_buka_aktual",
  "jumlah_staf",
  "mesin_espresso",
  "metode_seduh",
  "biji_kopi",
  "menu_signature",
  "keramaian_30menit",
  "segmen_pengunjung",
  "noise",
  "rating_rasa_1_5",
  "speciality_tags",
  "catatan",
  "foto_ref",
];

function onOpen() {
  setupNameDropdown_();
  setupSurveyDropdowns_();
  SpreadsheetApp.getUi()
    .createMenu("DataFnB")
    .addItem("Siapkan dropdown", "setupSurveiDataFnB")
    .addSeparator()
    .addItem("Pisah alamat (Banyuwangi Kota)", "pisahAlamatBanyuwangiKota")
    .addToUi();
}

function setupSurveiDataFnB() {
  setupNameDropdown_();
  setupSurveyDropdowns_();
  SpreadsheetApp.getUi().alert("Dropdown DataFnB sudah diperbarui.");
}

/**
 * Buat ID simpel berurutan: SRV-001, SRV-002, ...
 */
function generateNextSurveyId_(sheet, surveyIdColumn) {
  const lastRow = sheet.getLastRow();
  let maxNum = 0;
  if (lastRow >= 2) {
    const ids = sheet.getRange(2, surveyIdColumn, lastRow - 1, 1).getDisplayValues();
    ids.forEach(([val]) => {
      const match = String(val || "").trim().match(/^SRV-(\d+)$/i);
      if (match) {
        const num = parseInt(match[1], 10);
        if (num > maxNum) maxNum = num;
      }
    });
  }
  return "SRV-" + String(maxNum + 1).padStart(3, "0");
}

function pisahAlamatBanyuwangiKota() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ss.getSheetByName(DATAFNB_CANDIDATE_SHEET);
  if (!sheet) {
    SpreadsheetApp.getUi().alert('Tab "Kandidat" tidak ditemukan!');
    return;
  }

  const lastRow = sheet.getLastRow();
  if (lastRow < 2) {
    SpreadsheetApp.getUi().alert("Belum ada data alamat di tab Kandidat.");
    return;
  }

  const KELURAHAN_KOTA = {
    // Kec. Banyuwangi (18 kelurahan)
    "kampung mandah": "Banyuwangi", "kampung mandar": "Banyuwangi", "kampungmandar": "Banyuwangi",
    "kampung melayu": "Banyuwangi", "karangrejo": "Banyuwangi", "kebalenan": "Banyuwangi",
    "kepatihan": "Banyuwangi", "kepanjen": "Banyuwangi", "kertosari": "Banyuwangi",
    "lateng": "Banyuwangi", "pakis": "Banyuwangi", "panderejo": "Banyuwangi",
    "penganjuran": "Banyuwangi", "pengantigan": "Banyuwangi", "singonegaran": "Banyuwangi",
    "singotrunan": "Banyuwangi", "sobo": "Banyuwangi", "sumberrejo": "Banyuwangi",
    "taman baru": "Banyuwangi", "tamanbaru": "Banyuwangi", "temenggungan": "Banyuwangi",
    "tukangkayu": "Banyuwangi", "tukang kayu": "Banyuwangi",
    // Kec. Giri
    "boyolangu": "Giri", "giri": "Giri", "grogol": "Giri",
    "jambesari": "Giri", "mojopanggung": "Giri", "penataban": "Giri",
    // Kec. Glagah
    "bakungan": "Glagah", "banjarsari": "Glagah", "glagah": "Glagah",
    "kampung anyar": "Glagah", "karang asem": "Glagah", "karangasem": "Glagah",
    "kemiren": "Glagah", "kenjo": "Glagah", "olehsari": "Glagah",
    "paspan": "Glagah", "rejosari": "Glagah", "tamansuruh": "Glagah",
    // Kec. Kalipuro
    "bulusan": "Kalipuro", "bulusari": "Kalipuro", "gombengsari": "Kalipuro",
    "kalipuro": "Kalipuro", "kelir": "Kalipuro", "ketapang": "Kalipuro",
    "klatak": "Kalipuro", "pesucen": "Kalipuro", "telemung": "Kalipuro",
  };

  const KECAMATAN_KOTA = new Set(["Banyuwangi", "Giri", "Glagah", "Kalipuro"]);
  const norm = (str) => String(str || "").toLowerCase().replace(/[.,]/g, " ").replace(/\s+/g, " ").trim();

  const headers = sheet.getRange(1, 1, 1, sheet.getLastColumn()).getDisplayValues()[0].map((v) => String(v).trim());
  const alamatColIdx = headers.indexOf("area_atau_alamat");
  if (alamatColIdx === -1) {
    SpreadsheetApp.getUi().alert('Kolom "area_atau_alamat" tidak ditemukan!');
    return;
  }
  const alamatCol = alamatColIdx + 1;

  const expectedHeaders = ["nama_jalan", "kelurahan", "kecamatan", "kategori_wilayah"];
  if (headers[alamatColIdx + 1] !== "nama_jalan") {
    sheet.insertColumnsAfter(alamatCol, expectedHeaders.length);
  } else if (headers[alamatColIdx + 4] !== "kategori_wilayah") {
    sheet.insertColumnsAfter(alamatCol + 3, 1);
  }
  sheet.getRange(1, alamatCol + 1, 1, expectedHeaders.length).setValues([expectedHeaders]);

  const rawAddresses = sheet.getRange(2, alamatCol, lastRow - 1, 1).getValues();
  const output = [];
  const plusCodeRegex = /^[A-Z0-9]{4}\+[A-Z0-9]{2,3}\b/i;
  const adminNoiseRegex = /^(kab(\.|upaten)?\s*banyuwangi|banyuwangi|jawa timur|jatim|indonesia|\d{5})$/i;

  for (let i = 0; i < rawAddresses.length; i++) {
    const raw = String(rawAddresses[i][0] || "").trim();
    if (!raw) {
      output.push(["", "", "", ""]);
      continue;
    }

    const parts = raw.split(",").map((p) => p.trim()).filter((p) => p && !plusCodeRegex.test(p));
    let kecamatan = "";
    let kelurahan = "";
    const usedIndices = new Set();

    let kecIdx = parts.findIndex((p) => /^kec(\.|amatan)?\s+/i.test(p));
    if (kecIdx !== -1) {
      kecamatan = parts[kecIdx].replace(/^kec(\.|amatan)?\s+/i, "").trim();
      usedIndices.add(kecIdx);
    } else {
      for (let j = parts.length - 1; j >= 0; j--) {
        const cleaned = norm(parts[j]);
        if (/^(kab|kabupaten|jawa timur|jatim|indonesia|\d{5})/.test(cleaned)) continue;
        for (const k of KECAMATAN_KOTA) {
          if (cleaned === k.toLowerCase()) {
            kecamatan = k;
            kecIdx = j;
            usedIndices.add(j);
            break;
          }
        }
        if (kecamatan) break;
      }
    }

    let kelIdx = -1;
    for (let j = parts.length - 1; j >= 0; j--) {
      if (usedIndices.has(j)) continue;
      if (adminNoiseRegex.test(parts[j].replace(/\s+\d{5}$/, "").trim())) continue;

      const cleaned = norm(parts[j]).replace(/^(kel|kelurahan|desa|ds)\s+/i, "");
      const matchedKey = Object.keys(KELURAHAN_KOTA).find(
        (key) => cleaned === key || cleaned.replace(/\s+/g, "") === key.replace(/\s+/g, "")
      );
      if (matchedKey) {
        kelurahan = parts[j].replace(/^(kel\.?|kelurahan|desa|ds\.?)\s+/i, "").trim();
        kelIdx = j;
        usedIndices.add(j);
        if (!kecamatan) kecamatan = KELURAHAN_KOTA[matchedKey];
        break;
      }
    }

    if (!kelurahan && kecIdx > 0) {
      const candidate = parts[kecIdx - 1];
      if (!/^(jl\.?|jalan|gg\.?|gang|dusun|dsn\.?|lingkungan|perum)/i.test(candidate)) {
        kelurahan = candidate;
        kelIdx = kecIdx - 1;
        usedIndices.add(kelIdx);
      }
    }

    const jalanParts = [];
    const batasAtas = kelIdx !== -1 ? kelIdx : kecIdx !== -1 ? kecIdx : parts.length;
    for (let j = 0; j < batasAtas; j++) {
      if (usedIndices.has(j)) continue;
      const pClean = parts[j].replace(/\s+\d{5}$/, "").trim();
      if (adminNoiseRegex.test(pClean)) continue;
      jalanParts.push(parts[j]);
    }
    const namaJalan = jalanParts.join(", ");

    if (kecamatan) {
      kecamatan = kecamatan.replace(/\w\S*/g, (t) => t.charAt(0).toUpperCase() + t.substr(1).toLowerCase());
    }
    const wilayah = KECAMATAN_KOTA.has(kecamatan) ? "Kota" : "Luar Kota";
    output.push([namaJalan, kelurahan, kecamatan, wilayah]);
  }

  sheet.getRange(2, alamatCol + 1, output.length, expectedHeaders.length).setValues(output);
  SpreadsheetApp.flush();
  setupNameDropdown_();
  SpreadsheetApp.getUi().alert(`Selesai! ${output.length} baris alamat sudah dipisah.`);
}

function setupSurveyDropdowns_() {
  const spreadsheet = SpreadsheetApp.getActiveSpreadsheet();
  const surveys = spreadsheet.getSheetByName(DATAFNB_SURVEY_SHEET);
  if (!surveys) return;

  const surveyHeaders = surveys
    .getRange(1, 1, 1, surveys.getLastColumn())
    .getDisplayValues()[0]
    .map((v) => String(v).trim());

  // Multi-select dropdowns (allowInvalid = true biar nilai gabungan "a;b" diterima)
  const multiRanges = {
    metode_seduh: ["V60", "tubruk", "espresso", "French_press", "moka_pot", "cold_brew"],
    biji_kopi: ["lokal_Ijen", "biji_lokal", "arabika", "robusta", "blend", "single_origin"],
    segmen_pengunjung: ["pelajar", "mahasiswa", "pekerja_remote", "keluarga", "wisatawan", "nongkrong", "komunitas"],
    speciality_tags: [
      "specialty_coffee", "espresso_based", "kopi_susu_signature", "kopi_susu_aren",
      "roastery_sendiri", "biji_lokal", "single_origin", "cold_brew", "non_kopi_lengkap",
      "wifi_kerja", "nongkrong", "keluarga", "romantis", "outdoor", "view_alam",
      "live_music", "pet_friendly", "smoking_area", "meeting_room", "kids_friendly",
      "buka_malam", "buka_24_jam", "parkir_luas", "angkringan_malam",
      "ada_makanan_berat", "pastry_bakery", "dessert", "menu_lokal",
    ],
  };

  Object.entries(multiRanges).forEach(([field, values]) => {
    const column = surveyHeaders.indexOf(field) + 1;
    if (!column) return;
    const rule = SpreadsheetApp.newDataValidation()
      .requireValueInList(values, true)
      .setAllowInvalid(true)
      .setHelpText("Multi-select aktif: pilih berulang kali, otomatis digabung dengan ;")
      .build();
    surveys.getRange(2, column, 499, 1).setDataValidation(rule);
  });

  // Single-select dropdowns
  const singleRanges = {
    indoor: ["ada", "tidak ada"],
    outdoor: ["ada", "tidak ada"],
    mushola: ["ada", "tidak ada"],
    toilet: ["ada", "tidak ada"],
    smoking_area: ["ada", "tidak ada"],
    ruang_meeting: ["ada", "tidak ada"],
    parkir: ["tidak", "motor", "motor_mobil", "luas"],
    wifi: ["punya", "tidak punya"],
    colokan_listrik: ["punya", "tidak punya"],
    mesin_espresso: ["punya", "tidak punya"],
    rating_rasa_1_5: ["1", "2", "3", "4", "5"],
  };

  Object.entries(singleRanges).forEach(([field, values]) => {
    const column = surveyHeaders.indexOf(field) + 1;
    if (!column) return;
    const rule = SpreadsheetApp.newDataValidation()
      .requireValueInList(values, true)
      .setAllowInvalid(false)
      .build();
    surveys.getRange(2, column, 499, 1).setDataValidation(rule);
  });

  // Pastikan keramaian_30menit bersih dari dropdown (input angka bebas)
  const crowdCol = surveyHeaders.indexOf("keramaian_30menit") + 1;
  if (crowdCol) {
    surveys.getRange(2, crowdCol, 499, 1).clearDataValidations();
  }
}

function setupNameDropdown_() {
  const spreadsheet = SpreadsheetApp.getActiveSpreadsheet();
  const candidates = spreadsheet.getSheetByName(DATAFNB_CANDIDATE_SHEET);
  const surveys = spreadsheet.getSheetByName(DATAFNB_SURVEY_SHEET);
  if (!candidates || !surveys || candidates.getLastRow() < 2) return;

  const headers = candidates.getRange(1, 1, 1, candidates.getLastColumn()).getDisplayValues()[0].map((v) => String(v).trim());
  const nameColumn = headers.indexOf("nama_tempat") + 1;
  if (!nameColumn) return;

  const surveyHeaders = surveys.getRange(1, 1, 1, surveys.getLastColumn()).getDisplayValues()[0].map((v) => String(v).trim());
  const surveyNameColumn = surveyHeaders.indexOf("nama_tempat") + 1;
  if (!surveyNameColumn) return;

  const rule = SpreadsheetApp.newDataValidation()
    .requireValueInRange(candidates.getRange(2, nameColumn, candidates.getLastRow() - 1, 1), true)
    .setAllowInvalid(false)
    .setHelpText("Pilih nama tempat. poi_id dan alamat akan terisi otomatis.")
    .build();
  surveys.getRange(2, surveyNameColumn, 499, 1).setDataValidation(rule);
}

function onEdit(e) {
  if (!e || !e.range) return;

  const sheet = e.range.getSheet();
  if (sheet.getName() !== DATAFNB_SURVEY_SHEET) return;

  const lastColumn = sheet.getLastColumn();
  if (lastColumn < 1) return;

  const headers = sheet.getRange(1, 1, 1, lastColumn).getDisplayValues()[0].map((v) => String(v).trim());
  const surveyIdColumn = headers.indexOf("survei_id") + 1;
  const poiIdColumn = headers.indexOf("poi_id") + 1;
  const placeNameColumn = headers.indexOf("nama_tempat") + 1;
  const visitDateColumn = headers.indexOf("tanggal_kunjungan") + 1;
  if (!surveyIdColumn || !poiIdColumn) return;

  const startRow = Math.max(2, e.range.getRow());
  const endRow = e.range.getLastRow();
  if (endRow < startRow) return;

  const editStartColumn = e.range.getColumn();
  const editEndColumn = e.range.getLastColumn();
  const editedHeader = headers[editStartColumn - 1];

  // Handle multi-select lebih dulu khusus 1 sel
  const isSingleCell = e.range.getNumRows() === 1 && e.range.getNumColumns() === 1;
  const multiFieldWasEdited = DATAFNB_MULTI_SELECT_FIELDS.has(editedHeader);
  if (isSingleCell && multiFieldWasEdited) {
    appendMultiSelect_(sheet, startRow, editStartColumn, e.range, e.oldValue);
  }

  const poiIdWasEdited = poiIdColumn >= editStartColumn && poiIdColumn <= editEndColumn;
  const placeNameWasEdited = placeNameColumn >= editStartColumn && placeNameColumn <= editEndColumn;
  const visitColumns = DATAFNB_VISIT_FIELDS.map((f) => headers.indexOf(f)).filter((c) => c >= 0);
  const visitFieldWasEdited = visitColumns.some((c) => c + 1 >= editStartColumn && c + 1 <= editEndColumn);

  if (!poiIdWasEdited && !placeNameWasEdited && !visitFieldWasEdited && !multiFieldWasEdited) return;

  const rows = sheet.getRange(startRow, 1, endRow - startRow + 1, lastColumn).getValues();

  rows.forEach((row, index) => {
    const targetRow = startRow + index;
    const surveyId = String(row[surveyIdColumn - 1] || "").trim();
    let poiId = String(row[poiIdColumn - 1] || "").trim();
    const placeName = placeNameColumn ? String(row[placeNameColumn - 1] || "").trim() : "";

    // Jika nama_tempat dipilih/diubah, langsung cari poi_id & salin alamat dari tab Kandidat
    if (placeNameWasEdited && placeName) {
      const foundPoi = findPoiIdByName_(sheet.getParent(), placeName);
      if (foundPoi) {
        poiId = foundPoi;
        sheet.getRange(targetRow, poiIdColumn).setValue(poiId);
      }
      fillSurveyFromCandidate_(sheet.getParent(), sheet, targetRow, poiId, headers, placeName);
    } else if (poiIdWasEdited && poiId) {
      fillSurveyFromCandidate_(sheet.getParent(), sheet, targetRow, poiId, headers, placeName);
    }

    const hasVisitInput = visitColumns.some((c) => row[c] !== "" && row[c] !== null);
    const startsVisit = poiIdWasEdited || placeNameWasEdited || (visitFieldWasEdited && hasVisitInput);
    if (!startsVisit) return;

    // 1. Auto-isi survei_id simpel (SRV-001, SRV-002, ...)
    if (!surveyId) {
      const newId = generateNextSurveyId_(sheet, surveyIdColumn);
      sheet.getRange(targetRow, surveyIdColumn).setValue(newId);
    }

    // 2. Auto-isi tanggal_kunjungan
    if (visitDateColumn && !row[visitDateColumn - 1]) {
      sheet.getRange(targetRow, visitDateColumn).setValue(new Date()).setNumberFormat("yyyy-mm-dd");
    }

    // 3. Update progres tab Kandidat jika poi_id ada
    if (poiId) {
      updateCandidateProgress_(poiId);
    }
  });
}

function appendMultiSelect_(sheet, row, col, editRange, oldValue) {
  const newVal = String(editRange.getValue() || "").trim();
  const props = PropertiesService.getDocumentProperties();
  const key = `MS_${sheet.getSheetId()}_R${row}_C${col}`;

  if (!newVal) {
    props.deleteProperty(key);
    return;
  }

  if (newVal.includes(";")) {
    props.setProperty(key, newVal);
    return;
  }

  const prevSaved = props.getProperty(key) || "";
  const prevRaw = (oldValue !== undefined && oldValue !== null && String(oldValue).trim() !== "")
    ? String(oldValue).trim()
    : prevSaved;

  const list = prevRaw
    ? prevRaw.split(";").map((v) => v.trim()).filter(Boolean)
    : [];

  if (!list.includes(newVal)) {
    list.push(newVal);
  }

  const combined = list.join(";");
  editRange.setValue(combined);
  props.setProperty(key, combined);
}

function findPoiIdByName_(spreadsheet, placeName) {
  const candidates = spreadsheet.getSheetByName(DATAFNB_CANDIDATE_SHEET);
  if (!candidates || candidates.getLastRow() < 2) return "";

  const headers = candidates.getRange(1, 1, 1, candidates.getLastColumn()).getDisplayValues()[0].map((v) => String(v).trim());
  const poiIdColumn = headers.indexOf("poi_id") + 1;
  const nameColumn = headers.indexOf("nama_tempat") + 1;
  if (!poiIdColumn || !nameColumn) return "";

  const target = String(placeName).trim().toLowerCase();
  const rows = candidates.getRange(2, 1, candidates.getLastRow() - 1, candidates.getLastColumn()).getValues();
  const match = rows.find((row) => String(row[nameColumn - 1] || "").trim().toLowerCase() === target);
  return match ? String(match[poiIdColumn - 1] || "").trim() : "";
}

function fillSurveyFromCandidate_(spreadsheet, surveySheet, surveyRow, poiId, surveyHeaders, placeName) {
  const candidates = spreadsheet.getSheetByName(DATAFNB_CANDIDATE_SHEET);
  if (!candidates || candidates.getLastRow() < 2) return;

  const candidateHeaders = candidates.getRange(1, 1, 1, candidates.getLastColumn()).getDisplayValues()[0].map((v) => String(v).trim());
  const candidatePoiColumn = candidateHeaders.indexOf("poi_id") + 1;
  const candidateNameColumn = candidateHeaders.indexOf("nama_tempat") + 1;
  if (!candidatePoiColumn && !candidateNameColumn) return;

  const candidateRows = candidates.getRange(2, 1, candidates.getLastRow() - 1, candidates.getLastColumn()).getValues();
  let match = null;

  if (poiId && candidatePoiColumn) {
    match = candidateRows.find((row) => String(row[candidatePoiColumn - 1] || "").trim() === String(poiId).trim());
  }
  if (!match && placeName && candidateNameColumn) {
    const targetName = String(placeName).trim().toLowerCase();
    match = candidateRows.find((row) => String(row[candidateNameColumn - 1] || "").trim().toLowerCase() === targetName);
  }
  if (!match) return;

  const alwaysRefresh = new Set(["nama_tempat", "area_atau_alamat", "kategori_perkiraan", "latitude", "longitude"]);
  const neverCopy = new Set(["poi_id", "survei_id", "tanggal_kunjungan", "status_survei", "jumlah_kunjungan", "kunjungan_terakhir"]);

  candidateHeaders.forEach((field, index) => {
    const surveyColumn = surveyHeaders.indexOf(field) + 1;
    if (!field || !surveyColumn || neverCopy.has(field) || field.startsWith("gmaps_")) return;

    const value = match[index];
    if (value === "" || value === null) return;

    const target = surveySheet.getRange(surveyRow, surveyColumn);
    const existing = target.getValue();
    if (alwaysRefresh.has(field) || existing === "" || existing === null) {
      target.setValue(value);
    }
  });
}

function updateCandidateProgress_(poiId) {
  const spreadsheet = SpreadsheetApp.getActiveSpreadsheet();
  const candidates = spreadsheet.getSheetByName(DATAFNB_CANDIDATE_SHEET);
  const surveys = spreadsheet.getSheetByName(DATAFNB_SURVEY_SHEET);
  if (!candidates || !surveys || candidates.getLastRow() < 2) return;

  let candidateHeaders = candidates.getRange(1, 1, 1, candidates.getLastColumn()).getDisplayValues()[0].map((v) => String(v).trim());
  const poiIdColumn = candidateHeaders.indexOf("poi_id") + 1;
  if (!poiIdColumn) return;

  const statusColumn = ensureHeader_(candidates, candidateHeaders, "status_survei");
  candidateHeaders = candidates.getRange(1, 1, 1, candidates.getLastColumn()).getDisplayValues()[0].map((v) => String(v).trim());
  const countColumn = ensureHeader_(candidates, candidateHeaders, "jumlah_kunjungan");
  candidateHeaders = candidates.getRange(1, 1, 1, candidates.getLastColumn()).getDisplayValues()[0].map((v) => String(v).trim());
  const latestColumn = ensureHeader_(candidates, candidateHeaders, "kunjungan_terakhir");

  const candidateIds = candidates.getRange(2, poiIdColumn, candidates.getLastRow() - 1, 1).getDisplayValues();
  const candidateIndex = candidateIds.findIndex((row) => String(row[0]).trim() === poiId);
  if (candidateIndex < 0) return;

  const surveyHeaders = surveys.getRange(1, 1, 1, surveys.getLastColumn()).getDisplayValues()[0].map((v) => String(v).trim());
  const surveyPoiColumn = surveyHeaders.indexOf("poi_id") + 1;
  const surveyIdColumn = surveyHeaders.indexOf("survei_id") + 1;
  const visitDateColumn = surveyHeaders.indexOf("tanggal_kunjungan") + 1;
  if (!surveyPoiColumn || !surveyIdColumn) return;

  let visitCount = 0;
  let latestDate = null;
  if (surveys.getLastRow() >= 2) {
    const surveyRows = surveys.getRange(2, 1, surveys.getLastRow() - 1, surveys.getLastColumn()).getValues();
    surveyRows.forEach((row) => {
      if (String(row[surveyPoiColumn - 1] || "").trim() !== poiId || !String(row[surveyIdColumn - 1] || "").trim()) return;
      visitCount += 1;
      if (visitDateColumn) {
        const value = row[visitDateColumn - 1];
        const date = value instanceof Date ? value : (value ? new Date(value) : null);
        if (date && !isNaN(date.getTime()) && (!latestDate || date > latestDate)) {
          latestDate = date;
        }
      }
    });
  }

  const candidateRow = candidateIndex + 2;
  candidates.getRange(candidateRow, statusColumn).setValue(visitCount > 0 ? "sudah dikunjungi" : "belum dikunjungi");
  candidates.getRange(candidateRow, countColumn).setValue(visitCount);
  candidates.getRange(candidateRow, latestColumn).setValue(latestDate || "");
}

function ensureHeader_(sheet, headers, name) {
  const found = headers.indexOf(name) + 1;
  if (found) return found;
  const column = sheet.getLastColumn() + 1;
  sheet.getRange(1, column).setValue(name);
  return column;
}