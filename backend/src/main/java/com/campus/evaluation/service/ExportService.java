package com.campus.evaluation.service;

import com.campus.evaluation.common.BizException;
import com.campus.evaluation.entity.ClassInfo;
import com.campus.evaluation.entity.EvaluationTerm;
import com.campus.evaluation.mapper.ClassInfoMapper;
import com.campus.evaluation.vo.CategoryBreakdownVO;
import com.campus.evaluation.vo.ExportFileVO;
import com.campus.evaluation.vo.RankingRowVO;
import com.campus.evaluation.vo.ResultVO;
import lombok.RequiredArgsConstructor;
import org.apache.poi.ss.usermodel.BorderStyle;
import org.apache.poi.ss.usermodel.Cell;
import org.apache.poi.ss.usermodel.CellStyle;
import org.apache.poi.ss.usermodel.FillPatternType;
import org.apache.poi.ss.usermodel.HorizontalAlignment;
import org.apache.poi.ss.usermodel.IndexedColors;
import org.apache.poi.ss.usermodel.Row;
import org.apache.poi.ss.usermodel.VerticalAlignment;
import org.apache.poi.ss.util.CellRangeAddress;
import org.apache.poi.xssf.usermodel.XSSFFont;
import org.apache.poi.xssf.usermodel.XSSFSheet;
import org.apache.poi.xssf.usermodel.XSSFWorkbook;
import org.springframework.stereotype.Service;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.math.BigDecimal;
import java.util.List;

@Service
@RequiredArgsConstructor
public class ExportService {

    private static final String[] RANKING_HEADERS = {
            "Rank", "Student No.", "Name", "Base Total", "Bonus Total", "Deduction", "Final Score"
    };
    private static final String[] BREAKDOWN_HEADERS = {
            "Category", "Type", "Base", "Bonus", "Deduction", "Cap", "Weight", "Contribution"
    };

    private final ResultService resultService;
    private final TermService termService;
    private final ClassInfoMapper classInfoMapper;

    public ExportFileVO exportRanking(Long termId, Long classId) {
        if (classId == null) {
            throw new BizException(400, "classId is required for the class ranking workbook");
        }
        EvaluationTerm term = termService.requireTerm(termId);
        // ResultService applies DataScopeService, so an advisor can only export advised classes.
        List<RankingRowVO> rows = resultService.ranking(term.getId(), classId, null);
        ClassInfo classInfo = classInfoMapper.selectById(classId);
        if (classInfo == null) {
            throw new BizException(404, "Class not found");
        }
        String fileName = "ranking_" + safe(classInfo.getName()) + "_" + safe(term.getName()) + ".xlsx";
        try (XSSFWorkbook workbook = new XSSFWorkbook(); ByteArrayOutputStream out = new ByteArrayOutputStream()) {
            XSSFSheet sheet = workbook.createSheet("Ranking");
            Styles styles = new Styles(workbook);

            Row titleRow = sheet.createRow(0);
            titleRow.setHeightInPoints(30);
            Cell titleCell = titleRow.createCell(0);
            titleCell.setCellValue("Comprehensive Evaluation Ranking");
            titleCell.setCellStyle(styles.title);
            sheet.addMergedRegion(new CellRangeAddress(0, 0, 0, RANKING_HEADERS.length - 1));

            Row termRow = sheet.createRow(1);
            termRow.createCell(0).setCellValue("Term: " + term.getName());
            termRow.getCell(0).setCellStyle(styles.subtitle);
            sheet.addMergedRegion(new CellRangeAddress(1, 1, 0, RANKING_HEADERS.length - 1));

            Row classRow = sheet.createRow(2);
            classRow.createCell(0).setCellValue("Class: " + classInfo.getName());
            classRow.getCell(0).setCellStyle(styles.subtitle);
            sheet.addMergedRegion(new CellRangeAddress(2, 2, 0, RANKING_HEADERS.length - 1));

            Row header = sheet.createRow(3);
            for (int i = 0; i < RANKING_HEADERS.length; i++) {
                Cell cell = header.createCell(i);
                cell.setCellValue(RANKING_HEADERS[i]);
                cell.setCellStyle(styles.header);
            }
            for (int i = 0; i < rows.size(); i++) {
                RankingRowVO row = rows.get(i);
                Row data = sheet.createRow(4 + i);
                data.setHeightInPoints(20);
                Cell rank = data.createCell(0);
                rank.setCellValue(row.getRank() == null ? 0 : row.getRank());
                rank.setCellStyle(styles.integer);
                Cell studentNo = data.createCell(1);
                studentNo.setCellValue(row.getStudentNo());
                studentNo.setCellStyle(styles.text);
                Cell name = data.createCell(2);
                name.setCellValue(row.getStudentName());
                name.setCellStyle(styles.left);
                decimalCell(data, 3, row.getBaseTotal(), styles);
                decimalCell(data, 4, row.getBonusTotal(), styles);
                decimalCell(data, 5, row.getDeductionTotal(), styles);
                decimalCell(data, 6, row.getFinalScore(), styles);
            }
            int noteRowIndex = 4 + rows.size() + 1;
            Row note = sheet.createRow(noteRowIndex);
            note.createCell(0).setCellValue(
                    "Tie-break rule: final score (desc), base total (desc), student ID (asc). "
                            + "Numbers in this workbook are the stored ranking values.");
            note.getCell(0).setCellStyle(styles.note);
            sheet.addMergedRegion(new CellRangeAddress(noteRowIndex, noteRowIndex, 0, RANKING_HEADERS.length - 1));

            sheet.createFreezePane(0, 4);
            int[] widths = {8, 16, 22, 14, 14, 14, 14};
            for (int i = 0; i < widths.length; i++) {
                sheet.setColumnWidth(i, widths[i] * 256);
            }
            if (!rows.isEmpty()) {
                sheet.setAutoFilter(new CellRangeAddress(3, 3 + rows.size(), 0, RANKING_HEADERS.length - 1));
            }
            workbook.write(out);
            return new ExportFileVO(fileName, out.toByteArray());
        } catch (IOException ex) {
            throw new BizException(500, "Failed to build the ranking workbook");
        }
    }

    public ExportFileVO exportStudent(Long studentId, Long termId) {
        ResultVO result = resultService.byStudent(studentId, termId);
        String fileName = "report_" + safe(result.getStudentNo()) + "_" + safe(result.getTermName()) + ".xlsx";
        try (XSSFWorkbook workbook = new XSSFWorkbook(); ByteArrayOutputStream out = new ByteArrayOutputStream()) {
            XSSFSheet sheet = workbook.createSheet("Student Report");
            Styles styles = new Styles(workbook);

            Row titleRow = sheet.createRow(0);
            titleRow.setHeightInPoints(30);
            Cell titleCell = titleRow.createCell(0);
            titleCell.setCellValue("Student Comprehensive Evaluation Report");
            titleCell.setCellStyle(styles.title);
            sheet.addMergedRegion(new CellRangeAddress(0, 0, 0, BREAKDOWN_HEADERS.length - 1));

            addLabelValueRow(sheet, 1, "Term", result.getTermName(), "Student No.", result.getStudentNo(), styles);
            addLabelValueRow(sheet, 2, "Name", result.getStudentName(), "Class", result.getClassName(), styles);
            addLabelValueRow(sheet, 3, "Major", result.getMajorName(), "Class Rank", String.valueOf(result.getClassRank()), styles);
            addLabelValueRow(sheet, 4, "Major Rank", String.valueOf(result.getMajorRank()), "Final Score", result.getFinalScore(), styles);

            Row header = sheet.createRow(6);
            for (int i = 0; i < BREAKDOWN_HEADERS.length; i++) {
                Cell cell = header.createCell(i);
                cell.setCellValue(BREAKDOWN_HEADERS[i]);
                cell.setCellStyle(styles.header);
            }
            int rowIndex = 7;
            for (CategoryBreakdownVO item : result.getBreakdown()) {
                Row row = sheet.createRow(rowIndex++);
                row.setHeightInPoints(20);
                Cell category = row.createCell(0);
                category.setCellValue(item.getCategoryName());
                category.setCellStyle(styles.left);
                Cell type = row.createCell(1);
                type.setCellValue(typeLabel(item.getType()));
                type.setCellStyle(styles.center);
                if ("BASE".equals(item.getType())) {
                    decimalCell(row, 2, item.getBase(), styles.number);
                    blankCell(row, 3, styles.number);
                    blankCell(row, 4, styles.number);
                } else if ("BONUS".equals(item.getType())) {
                    blankCell(row, 2, styles.number);
                    decimalCell(row, 3, item.getBonus(), styles.number);
                    blankCell(row, 4, styles.number);
                } else {
                    blankCell(row, 2, styles.number);
                    blankCell(row, 3, styles.number);
                    decimalCell(row, 4, item.getDeduction(), styles.number);
                }
                decimalCell(row, 5, item.getCap(), styles.number);
                decimalCell(row, 6, item.getWeight(), styles.number);
                decimalCell(row, 7, item.getContribution(), styles.number);
            }
            Row total = sheet.createRow(rowIndex);
            total.setHeightInPoints(22);
            Cell totalLabel = total.createCell(0);
            totalLabel.setCellValue("Total");
            totalLabel.setCellStyle(styles.totalLabel);
            sheet.addMergedRegion(new CellRangeAddress(rowIndex, rowIndex, 0, 1));
            decimalCell(total, 2, result.getBaseTotal(), styles.totalNumber);
            decimalCell(total, 3, result.getBonusTotal(), styles.totalNumber);
            decimalCell(total, 4, result.getDeductionTotal(), styles.totalNumber);
            blankCell(total, 5, styles.totalNumber);
            blankCell(total, 6, styles.totalNumber);
            decimalCell(total, 7, result.getFinalScore(), styles.totalNumber);

            int noteIndex = rowIndex + 2;
            Row note = sheet.createRow(noteIndex);
            note.createCell(0).setCellValue(
                    "Final Score = Base Total + Bonus Total - Deduction Total (minimum 0). "
                            + "Cap and weight apply to BASE/BONUS categories; deductions are summed directly.");
            note.getCell(0).setCellStyle(styles.note);
            sheet.addMergedRegion(new CellRangeAddress(noteIndex, noteIndex, 0, BREAKDOWN_HEADERS.length - 1));

            int[] widths = {32, 12, 12, 12, 12, 12, 10, 14};
            for (int i = 0; i < widths.length; i++) {
                sheet.setColumnWidth(i, widths[i] * 256);
            }
            workbook.write(out);
            return new ExportFileVO(fileName, out.toByteArray());
        } catch (IOException ex) {
            throw new BizException(500, "Failed to build the student report workbook");
        }
    }

    private void addLabelValueRow(XSSFSheet sheet, int rowIndex, String label1, Object value1,
                                  String label2, Object value2, Styles styles) {
        Row row = sheet.createRow(rowIndex);
        Cell l1 = row.createCell(0);
        l1.setCellValue(label1);
        l1.setCellStyle(styles.label);
        sheet.addMergedRegion(new CellRangeAddress(rowIndex, rowIndex, 0, 1));
        Cell v1 = row.createCell(2);
        setValue(v1, value1);
        v1.setCellStyle(styles.value);
        sheet.addMergedRegion(new CellRangeAddress(rowIndex, rowIndex, 2, 3));
        Cell l2 = row.createCell(4);
        l2.setCellValue(label2);
        l2.setCellStyle(styles.label);
        sheet.addMergedRegion(new CellRangeAddress(rowIndex, rowIndex, 4, 5));
        Cell v2 = row.createCell(6);
        setValue(v2, value2);
        v2.setCellStyle(styles.value);
        sheet.addMergedRegion(new CellRangeAddress(rowIndex, rowIndex, 6, 7));
    }

    private void setValue(Cell cell, Object value) {
        if (value == null) {
            cell.setCellValue("");
        } else if (value instanceof BigDecimal decimal) {
            cell.setCellValue(decimal.doubleValue());
        } else if (value instanceof Number number) {
            cell.setCellValue(number.doubleValue());
        } else {
            cell.setCellValue(value.toString());
        }
    }

    private void decimalCell(Row row, int column, BigDecimal value, Styles styles) {
        decimalCell(row, column, value, styles.number);
    }

    private void decimalCell(Row row, int column, BigDecimal value, CellStyle style) {
        Cell cell = row.createCell(column);
        if (value != null) {
            cell.setCellValue(value.doubleValue());
        }
        cell.setCellStyle(style);
    }

    private void blankCell(Row row, int column, CellStyle style) {
        Cell cell = row.createCell(column);
        cell.setBlank();
        cell.setCellStyle(style);
    }

    private String typeLabel(String type) {
        if ("BASE".equals(type)) {
            return "Base";
        }
        if ("BONUS".equals(type)) {
            return "Bonus";
        }
        if ("DEDUCTION".equals(type)) {
            return "Deduction";
        }
        return type;
    }

    private String safe(String value) {
        if (value == null || value.isBlank()) {
            return "unknown";
        }
        return value.trim().replaceAll("[\\\\/:*?\"<>|\\s]+", "_");
    }

    private static class Styles {
        private final CellStyle title;
        private final CellStyle subtitle;
        private final CellStyle header;
        private final CellStyle integer;
        private final CellStyle left;
        private final CellStyle text;
        private final CellStyle center;
        private final CellStyle number;
        private final CellStyle note;
        private final CellStyle label;
        private final CellStyle value;
        private final CellStyle totalLabel;
        private final CellStyle totalNumber;

        Styles(XSSFWorkbook workbook) {
            XSSFFont titleFont = workbook.createFont();
            titleFont.setBold(true);
            titleFont.setFontHeightInPoints((short) 16);
            this.title = workbook.createCellStyle();
            this.title.setFont(titleFont);
            this.title.setAlignment(HorizontalAlignment.CENTER);
            this.title.setVerticalAlignment(VerticalAlignment.CENTER);

            this.subtitle = workbook.createCellStyle();
            this.subtitle.setAlignment(HorizontalAlignment.LEFT);
            this.subtitle.setVerticalAlignment(VerticalAlignment.CENTER);

            XSSFFont headerFont = workbook.createFont();
            headerFont.setBold(true);
            this.header = bordered(workbook, headerFont);
            this.header.setAlignment(HorizontalAlignment.CENTER);
            this.header.setVerticalAlignment(VerticalAlignment.CENTER);
            this.header.setFillForegroundColor(IndexedColors.GREY_25_PERCENT.getIndex());
            this.header.setFillPattern(FillPatternType.SOLID_FOREGROUND);

            this.integer = bordered(workbook, null);
            this.integer.setAlignment(HorizontalAlignment.CENTER);
            this.integer.setDataFormat(workbook.createDataFormat().getFormat("0"));
            this.text = bordered(workbook, null);
            this.text.setAlignment(HorizontalAlignment.CENTER);
            this.text.setDataFormat(workbook.createDataFormat().getFormat("@"));
            this.left = bordered(workbook, null);
            this.left.setAlignment(HorizontalAlignment.LEFT);
            this.center = this.text;
            this.number = bordered(workbook, null);
            this.number.setAlignment(HorizontalAlignment.RIGHT);
            this.number.setDataFormat(workbook.createDataFormat().getFormat("0.00"));
            this.value = bordered(workbook, null);
            this.value.setAlignment(HorizontalAlignment.LEFT);
            this.label = bordered(workbook, headerFont);
            this.label.setFillForegroundColor(IndexedColors.GREY_25_PERCENT.getIndex());
            this.label.setFillPattern(FillPatternType.SOLID_FOREGROUND);
            this.note = workbook.createCellStyle();
            this.note.setFont(italicFont(workbook));
            this.note.setAlignment(HorizontalAlignment.LEFT);
            this.note.setVerticalAlignment(VerticalAlignment.CENTER);
            this.totalLabel = bordered(workbook, headerFont);
            this.totalLabel.setAlignment(HorizontalAlignment.CENTER);
            this.totalLabel.setFillForegroundColor(IndexedColors.GREY_25_PERCENT.getIndex());
            this.totalLabel.setFillPattern(FillPatternType.SOLID_FOREGROUND);
            this.totalNumber = bordered(workbook, headerFont);
            this.totalNumber.setAlignment(HorizontalAlignment.RIGHT);
            this.totalNumber.setDataFormat(workbook.createDataFormat().getFormat("0.00"));
        }

        private CellStyle bordered(XSSFWorkbook workbook, XSSFFont font) {
            CellStyle style = workbook.createCellStyle();
            style.setBorderTop(BorderStyle.THIN);
            style.setBorderBottom(BorderStyle.THIN);
            style.setBorderLeft(BorderStyle.THIN);
            style.setBorderRight(BorderStyle.THIN);
            if (font != null) {
                style.setFont(font);
            }
            style.setVerticalAlignment(VerticalAlignment.CENTER);
            style.setDataFormat(workbook.createDataFormat().getFormat("0.00"));
            return style;
        }

        private XSSFFont italicFont(XSSFWorkbook workbook) {
            XSSFFont font = workbook.createFont();
            font.setItalic(true);
            font.setFontHeightInPoints((short) 9);
            return font;
        }
    }
}
