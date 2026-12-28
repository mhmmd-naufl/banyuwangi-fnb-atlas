/**
 * Bound script DataFnB untuk Google Sheets.
 * - Mengisi data kandidat yang cocok berdasarkan poi_id.
 * - Membuat survei_id/tanggal saat poi_id dipilih atau isian kunjungan dimulai.
 * - Memperbarui progres pada tab Kandidat jika tab itu tersedia.
 * Gunakan dari Google Sheets: Ekstensi > Apps Script, lalu simpan.
 * Tidak mengirim atau mengambil data dari laptop.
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
  const ui = SpreadsheetApp.getUi();
  ui.createMenu("DataFnB")
    .addItem("Siapkan dropdown", "setupSurveiDataFnB")
    .addToUi();
}

function setupSurveiDataFnB() {
  setupNameDropdown_();
  setupSurveyDropdowns_();
  SpreadsheetApp.getUi().alert("Dropdown DataFnB sudah diperbarui.");
}

function setupSurveyDropdowns_() {
  const spreadsheet = SpreadsheetApp.getActiveSpreadsheet();
  const candidates = spreadsheet.getSheetByName(DATAFNB_CANDIDATE_SHEET);
  const surveys = spreadsheet.getSheetByName(DATAFNB_SURVEY_SHEET);
  if (!candidates || !surveys) return;

  const surveyHeaders = surveys
    .getRange(1, 1, 1, surveys.getLastColumn())
    .getDisplayValues()[0]
    .map((value) => String(value).trim());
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
      .setAllowInvalid(false)
      .setHelpText("Pilih satu opsi; pilihan berikutnya akan digabung dengan ;.")
      .build();
    surveys.getRange(2, column, 499, 1).setDataValidation(rule);
  });
}

function setupNameDropdown_() {
  const spreadsheet = SpreadsheetApp.getActiveSpreadsheet();
  const candidates = spreadsheet.getSheetByName(DATAFNB_CANDIDATE_SHEET);
  const surveys = spreadsheet.getSheetByName(DATAFNB_SURVEY_SHEET);
  if (!candidates || !surveys || candidates.getLastRow() < 2) return;

  const headers = candidates
    .getRange(1, 1, 1, candidates.getLastColumn())
    .getDisplayValues()[0]
    .map((value) => String(value).trim());
  const nameColumn = headers.indexOf("nama_tempat") + 1;
  if (!nameColumn) return;

  const surveyHeaders = surveys
    .getRange(1, 1, 1, surveys.getLastColumn())
    .getDisplayValues()[0]
    .map((value) => String(value).trim());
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

  const headers = sheet
    .getRange(1, 1, 1, lastColumn)
    .getDisplayValues()[0]
    .map((value) => String(value).trim());
  const surveyIdColumn = headers.indexOf("survei_id") + 1;
  const poiIdColumn = headers.indexOf("poi_id") + 1;
  const placeNameColumn = headers.indexOf("nama_tempat") + 1;
  const visitDateColumn = headers.indexOf("tanggal_kunjungan") + 1;
  if (!surveyIdColumn || !poiIdColumn) {
    SpreadsheetApp.getUi().alert(
      "Header Survei harus memiliki kolom survei_id, poi_id, tanggal_kunjungan, dan nama_tempat. Unggah ulang survei_hp_upload.xlsx."
    );
    return;
  }

  const startRow = Math.max(2, e.range.getRow());
  const endRow = e.range.getLastRow();
  if (endRow < startRow) return;

  const editStartColumn = e.range.getColumn();
  const editEndColumn = e.range.getLastColumn();
  const poiIdWasEdited = poiIdColumn >= editStartColumn && poiIdColumn <= editEndColumn;
  const placeNameWasEdited = placeNameColumn >= editStartColumn && placeNameColumn <= editEndColumn;
  const rows = sheet.getRange(startRow, 1, endRow - startRow + 1, lastColumn).getValues();
  const visitColumns = DATAFNB_VISIT_FIELDS
    .map((field) => headers.indexOf(field))
    .filter((column) => column >= 0);
  const visitFieldWasEdited = visitColumns.some(
    (column) => column + 1 >= editStartColumn && column + 1 <= editEndColumn
  );
  const multiFieldWasEdited = DATAFNB_MULTI_SELECT_FIELDS.has(
    headers[editStartColumn - 1]
  );
  if (!poiIdWasEdited && !placeNameWasEdited && !visitFieldWasEdited && !multiFieldWasEdited) return;

  rows.forEach((row, index) => {
    const targetRow = startRow + index;
    appendMultiSelect_(sheet, headers, targetRow, e.range, e.oldValue);

    const surveyId = String(row[surveyIdColumn - 1] || "").trim();
    let poiId = String(row[poiIdColumn - 1] || "").trim();
    const placeName = placeNameColumn ? String(row[placeNameColumn - 1] || "").trim() : "";

    if (placeNameWasEdited && placeName) {
      poiId = findPoiIdByName_(sheet.getParent(), placeName);
      if (poiId) {
        sheet.getRange(startRow + index, poiIdColumn).setValue(poiId);
      }
    }
    if (!poiId) return;

    const hasVisitInput = visitColumns.some((column) => {
      const value = row[column];
      return value !== "" && value !== null;
    });
    const startsVisit = poiIdWasEdited || placeNameWasEdited || (visitFieldWasEdited && hasVisitInput);
    if (!surveyId && !startsVisit) return;

    fillSurveyFromCandidate_(sheet.getParent(), sheet, targetRow, poiId, headers);
    if (!surveyId) {
      sheet
        .getRange(targetRow, surveyIdColumn)
        .setValue("SRV-" + Utilities.getUuid().toUpperCase());
    }
    if (startsVisit && visitDateColumn && !row[visitDateColumn - 1]) {
      sheet
        .getRange(targetRow, visitDateColumn)
        .setValue(new Date())
        .setNumberFormat("yyyy-mm-dd");
    }
    updateCandidateProgress_(poiId);
  });
}

function appendMultiSelect_(sheet, headers, targetRow, editRange, oldValue) {
  const editColumn = editRange.getColumn();
  const field = headers[editColumn - 1];
  if (!DATAFNB_MULTI_SELECT_FIELDS.has(field)) return;

  const editedValue = String(editRange.getValue() || "").trim();
  if (!editedValue || editedValue.includes(";")) return;

  const previous = String(oldValue || "").trim();
  const oldValues = previous
    ? previous.split(";").map((value) => value.trim()).filter(Boolean)
    : [];
  const selectedValues = oldValues.includes(editedValue)
    ? oldValues
    : oldValues.concat([editedValue]);
  sheet.getRange(targetRow, editColumn).setValue(selectedValues.join(";"));
}

function findPoiIdByName_(spreadsheet, placeName) {
  const candidates = spreadsheet.getSheetByName(DATAFNB_CANDIDATE_SHEET);
  if (!candidates || candidates.getLastRow() < 2) return "";

  const headers = candidates
    .getRange(1, 1, 1, candidates.getLastColumn())
    .getDisplayValues()[0]
    .map((value) => String(value).trim());
  const poiIdColumn = headers.indexOf("poi_id") + 1;
  const nameColumn = headers.indexOf("nama_tempat") + 1;
  if (!poiIdColumn || !nameColumn) return "";

  const rows = candidates
    .getRange(2, 1, candidates.getLastRow() - 1, candidates.getLastColumn())
    .getValues();
  const match = rows.find((row) => {
    const candidateName = String(row[nameColumn - 1] || "").trim();
    return candidateName === placeName;
  });
  return match ? String(match[poiIdColumn - 1] || "").trim() : "";
}

function fillSurveyFromCandidate_(spreadsheet, surveySheet, surveyRow, poiId, surveyHeaders) {
  const candidates = spreadsheet.getSheetByName(DATAFNB_CANDIDATE_SHEET);
  if (!candidates || candidates.getLastRow() < 2) return;

  const candidateHeaders = candidates
    .getRange(1, 1, 1, candidates.getLastColumn())
    .getDisplayValues()[0]
    .map((value) => String(value).trim());
  const candidatePoiColumn = candidateHeaders.indexOf("poi_id") + 1;
  if (!candidatePoiColumn) return;

  const candidateRows = candidates
    .getRange(2, 1, candidates.getLastRow() - 1, candidates.getLastColumn())
    .getValues();
  const match = candidateRows.find(
    (row) => String(row[candidatePoiColumn - 1] || "").trim() === poiId
  );
  if (!match) return;

  const alwaysRefresh = new Set(["nama_tempat", "area_atau_alamat", "kategori_perkiraan", "latitude", "longitude"]);
  const neverCopy = new Set([
    "poi_id",
    "survei_id",
    "tanggal_kunjungan",
    "status_survei",
    "jumlah_kunjungan",
    "kunjungan_terakhir",
  ]);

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

  let candidateHeaders = candidates
    .getRange(1, 1, 1, candidates.getLastColumn())
    .getDisplayValues()[0]
    .map((value) => String(value).trim());
  const poiIdColumn = candidateHeaders.indexOf("poi_id") + 1;
  if (!poiIdColumn) return;

  const statusColumn = ensureHeader_(candidates, candidateHeaders, "status_survei");
  candidateHeaders = candidates
    .getRange(1, 1, 1, candidates.getLastColumn())
    .getDisplayValues()[0]
    .map((value) => String(value).trim());
  const countColumn = ensureHeader_(candidates, candidateHeaders, "jumlah_kunjungan");
  candidateHeaders = candidates
    .getRange(1, 1, 1, candidates.getLastColumn())
    .getDisplayValues()[0]
    .map((value) => String(value).trim());
  const latestColumn = ensureHeader_(candidates, candidateHeaders, "kunjungan_terakhir");

  const candidateIds = candidates
    .getRange(2, poiIdColumn, candidates.getLastRow() - 1, 1)
    .getDisplayValues();
  const candidateIndex = candidateIds.findIndex((row) => String(row[0]).trim() === poiId);
  if (candidateIndex < 0) return;

  const surveyHeaders = surveys
    .getRange(1, 1, 1, surveys.getLastColumn())
    .getDisplayValues()[0]
    .map((value) => String(value).trim());
  const surveyPoiColumn = surveyHeaders.indexOf("poi_id") + 1;
  const surveyIdColumn = surveyHeaders.indexOf("survei_id") + 1;
  const visitDateColumn = surveyHeaders.indexOf("tanggal_kunjungan") + 1;
  if (!surveyPoiColumn || !surveyIdColumn) return;

  let visitCount = 0;
  let latestDate = null;
  if (surveys.getLastRow() >= 2) {
    const surveyRows = surveys
      .getRange(2, 1, surveys.getLastRow() - 1, surveys.getLastColumn())
      .getValues();
    surveyRows.forEach((row) => {
      if (
        String(row[surveyPoiColumn - 1] || "").trim() !== poiId ||
        !String(row[surveyIdColumn - 1] || "").trim()
      ) return;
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
  candidates.getRange(candidateRow, statusColumn).setValue(
    visitCount > 0 ? "sudah dikunjungi" : "belum dikunjungi"
  );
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
