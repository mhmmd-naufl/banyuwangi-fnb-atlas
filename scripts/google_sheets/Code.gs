/**
 * Bound script DataFnB untuk Google Sheets.
 * - Membuat survei_id saat baris kunjungan mulai diisi.
 * - Memperbarui progres pada tab Kandidat jika tab itu tersedia.
 * Gunakan dari Google Sheets: Ekstensi > Apps Script, lalu simpan.
 * Tidak mengirim atau mengambil data dari laptop.
 */
const DATAFNB_SURVEY_SHEET = "Survei";
const DATAFNB_CANDIDATE_SHEET = "Kandidat";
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
  const visitDateColumn = headers.indexOf("tanggal_kunjungan") + 1;
  if (!surveyIdColumn || !poiIdColumn) return;

  const startRow = Math.max(2, e.range.getRow());
  const endRow = e.range.getLastRow();
  if (endRow < startRow) return;

  const rows = sheet.getRange(startRow, 1, endRow - startRow + 1, lastColumn).getValues();
  const visitColumns = DATAFNB_VISIT_FIELDS
    .map((field) => headers.indexOf(field))
    .filter((column) => column >= 0);

  rows.forEach((row, index) => {
    const surveyId = String(row[surveyIdColumn - 1] || "").trim();
    const poiId = String(row[poiIdColumn - 1] || "").trim();
    if (!poiId) return;

    const hasVisitInput = visitColumns.some((column) => {
      const value = row[column];
      return value !== "" && value !== null;
    });
    if (!surveyId && !hasVisitInput) return;

    const targetRow = startRow + index;
    if (!surveyId) {
      sheet
        .getRange(targetRow, surveyIdColumn)
        .setValue("SRV-" + Utilities.getUuid().toUpperCase());
    }
    if (hasVisitInput && visitDateColumn && !row[visitDateColumn - 1]) {
      sheet
        .getRange(targetRow, visitDateColumn)
        .setValue(new Date())
        .setNumberFormat("yyyy-mm-dd");
    }
    updateCandidateProgress_(poiId);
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
