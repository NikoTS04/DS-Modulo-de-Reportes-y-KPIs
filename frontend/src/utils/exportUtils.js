/**
 * Export utilities using xlsx
 * HU3: Includes date in filename for traceability
 */
import * as XLSX from 'xlsx';

/**
 * Generate filename with date suffix (HU3)
 * @param {string} baseName - Base filename
 * @returns {string} Filename with date
 */
const generateFilenameWithDate = (baseName) => {
  const dateStr = new Date().toISOString().split('T')[0]; // YYYY-MM-DD
  return `${baseName}_${dateStr}`;
};

/**
 * Export data to Excel file
 * @param {Array} data - Array of objects to export
 * @param {string} filename - Name of the file (without extension)
 * @param {string} sheetName - Name of the sheet
 * @param {boolean} includeDate - Whether to include date in filename (HU3)
 */
export const exportToExcel = (data, filename = 'report', sheetName = 'Data', includeDate = true) => {
  const worksheet = XLSX.utils.json_to_sheet(data);
  const workbook = XLSX.utils.book_new();
  XLSX.utils.book_append_sheet(workbook, worksheet, sheetName);
  
  const finalFilename = includeDate ? generateFilenameWithDate(filename) : filename;
  XLSX.writeFile(workbook, `${finalFilename}.xlsx`);
};

/**
 * Export data to CSV file
 * @param {Array} data - Array of objects to export
 * @param {string} filename - Name of the file (without extension)
 * @param {boolean} includeDate - Whether to include date in filename (HU3)
 */
export const exportToCSV = (data, filename = 'report', includeDate = true) => {
  const worksheet = XLSX.utils.json_to_sheet(data);
  const csv = XLSX.utils.sheet_to_csv(worksheet);
  const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
  const link = document.createElement('a');
  link.href = URL.createObjectURL(blob);
  
  const finalFilename = includeDate ? generateFilenameWithDate(filename) : filename;
  link.download = `${finalFilename}.csv`;
  link.click();
};

/**
 * Export data to JSON file (for debugging)
 * @param {Object|Array} data - Data to export
 * @param {string} filename - Name of the file
 * @param {boolean} includeDate - Whether to include date in filename (HU3)
 */
export const exportToJSON = (data, filename = 'report', includeDate = true) => {
  const json = JSON.stringify(data, null, 2);
  const blob = new Blob([json], { type: 'application/json;charset=utf-8;' });
  const link = document.createElement('a');
  link.href = URL.createObjectURL(blob);
  
  const finalFilename = includeDate ? generateFilenameWithDate(filename) : filename;
  link.download = `${finalFilename}.json`;
  link.click();
};
