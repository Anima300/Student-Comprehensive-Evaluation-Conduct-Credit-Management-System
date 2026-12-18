package com.campus.evaluation.service;

import com.alibaba.excel.EasyExcel;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.campus.evaluation.common.BizException;
import com.campus.evaluation.common.CategoryType;
import com.campus.evaluation.common.LoginUser;
import com.campus.evaluation.common.Role;
import com.campus.evaluation.common.TermStatus;
import com.campus.evaluation.common.UserContext;
import com.campus.evaluation.dto.BaseScoreRequest;
import com.campus.evaluation.entity.BaseScoreRecord;
import com.campus.evaluation.entity.ClassInfo;
import com.campus.evaluation.entity.EvaluationCategory;
import com.campus.evaluation.entity.EvaluationTerm;
import com.campus.evaluation.entity.StudentProfile;
import com.campus.evaluation.entity.SysUser;
import com.campus.evaluation.mapper.BaseScoreRecordMapper;
import com.campus.evaluation.mapper.ClassInfoMapper;
import com.campus.evaluation.mapper.EvaluationCategoryMapper;
import com.campus.evaluation.mapper.StudentProfileMapper;
import com.campus.evaluation.mapper.SysUserMapper;
import com.campus.evaluation.vo.BaseScoreImportResult;
import com.campus.evaluation.vo.BaseScoreVO;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.io.OutputStream;
import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

@Service
@RequiredArgsConstructor
public class BaseScoreService {

    private final BaseScoreRecordMapper baseScoreMapper;
    private final StudentProfileMapper studentProfileMapper;
    private final SysUserMapper sysUserMapper;
    private final ClassInfoMapper classInfoMapper;
    private final EvaluationCategoryMapper categoryMapper;
    private final TermService termService;
    private final DataScopeService dataScopeService;
    private final AuditService auditService;

    public List<BaseScoreVO> list(Long termId, Long classId) {
        EvaluationTerm term = termService.requireTerm(termId);
        List<StudentProfile> students = studentsOf(classId);
        List<EvaluationCategory> categories = baseCategories();
        if (students.isEmpty() || categories.isEmpty()) {
            return List.of();
        }
        Map<Long, String> userNames = new HashMap<>();
        for (SysUser user : sysUserMapper.selectBatchIds(students.stream().map(StudentProfile::getUserId).toList())) {
            userNames.put(user.getId(), user.getRealName());
        }
        Set<Long> classIds = new HashSet<>();
        students.forEach(s -> classIds.add(s.getClassId()));
        Map<Long, String> classNames = new HashMap<>();
        for (ClassInfo classInfo : classInfoMapper.selectBatchIds(classIds)) {
            classNames.put(classInfo.getId(), classInfo.getName());
        }
        Map<String, BaseScoreRecord> existing = new HashMap<>();
        for (BaseScoreRecord record : baseScoreMapper.selectList(new LambdaQueryWrapper<BaseScoreRecord>()
                .eq(BaseScoreRecord::getTermId, term.getId())
                .in(BaseScoreRecord::getStudentId, students.stream().map(StudentProfile::getUserId).toList())
                .in(BaseScoreRecord::getCategoryId, categories.stream().map(EvaluationCategory::getId).toList()))) {
            existing.put(record.getStudentId() + ":" + record.getCategoryId(), record);
        }
        List<BaseScoreVO> rows = new ArrayList<>();
        students.sort((a, b) -> a.getStudentNo().compareTo(b.getStudentNo()));
        for (StudentProfile student : students) {
            for (EvaluationCategory category : categories) {
                BaseScoreRecord record = existing.get(student.getUserId() + ":" + category.getId());
                BaseScoreVO vo = new BaseScoreVO();
                vo.setId(record == null ? null : record.getId());
                vo.setStudentId(student.getUserId());
                vo.setStudentNo(student.getStudentNo());
                vo.setStudentName(userNames.get(student.getUserId()));
                vo.setTermId(term.getId());
                vo.setClassId(student.getClassId());
                vo.setClassName(classNames.get(student.getClassId()));
                vo.setCategoryId(category.getId());
                vo.setCategoryName(category.getName());
                vo.setSortOrder(category.getSortOrder());
                vo.setScore(record == null ? null : record.getScore());
                rows.add(vo);
            }
        }
        return rows;
    }

    @Transactional
    public BaseScoreVO save(BaseScoreRequest request) {
        if (request == null) {
            throw new BizException(400, "Request body is required");
        }
        if (request.getStudentId() == null || request.getTermId() == null || request.getCategoryId() == null) {
            throw new BizException(400, "studentId, termId and categoryId are required");
        }
        if (request.getScore() == null) {
            throw new BizException(400, "Score is required");
        }
        EvaluationTerm term = termService.requireTerm(request.getTermId());
        assertEditable(term, "UPSERT", request.getStudentId(), request.getCategoryId());
        StudentProfile profile = studentProfileMapper.selectOne(new LambdaQueryWrapper<StudentProfile>()
                .eq(StudentProfile::getUserId, request.getStudentId()));
        if (profile == null) {
            throw new BizException(404, "Student not found");
        }
        dataScopeService.assertCanAccessStudent(profile.getUserId());
        EvaluationCategory category = categoryMapper.selectById(request.getCategoryId());
        if (category == null || !CategoryType.BASE.name().equals(category.getType())) {
            throw new BizException(400, "The category is not a base score category");
        }
        if (!"ACTIVE".equals(category.getStatus())) {
            throw new BizException(400, "The category is disabled");
        }
        BigDecimal score = validateScore(request.getScore(), category);

        BaseScoreRecord before = baseScoreMapper.selectOne(new LambdaQueryWrapper<BaseScoreRecord>()
                .eq(BaseScoreRecord::getStudentId, request.getStudentId())
                .eq(BaseScoreRecord::getTermId, term.getId())
                .eq(BaseScoreRecord::getCategoryId, category.getId()));
        baseScoreMapper.upsert(request.getStudentId(), term.getId(), category.getId(), score);
        BaseScoreRecord after = baseScoreMapper.selectOne(new LambdaQueryWrapper<BaseScoreRecord>()
                .eq(BaseScoreRecord::getStudentId, request.getStudentId())
                .eq(BaseScoreRecord::getTermId, term.getId())
                .eq(BaseScoreRecord::getCategoryId, category.getId()));
        auditService.log("base_score", "UPSERT", request.getStudentId(), before, after);

        BaseScoreVO vo = new BaseScoreVO();
        vo.setId(after.getId());
        vo.setStudentId(request.getStudentId());
        vo.setStudentNo(profile.getStudentNo());
        vo.setStudentName(sysUserMapper.selectById(request.getStudentId()).getRealName());
        vo.setTermId(term.getId());
        vo.setClassId(profile.getClassId());
        vo.setCategoryId(category.getId());
        vo.setCategoryName(category.getName());
        vo.setSortOrder(category.getSortOrder());
        vo.setScore(after.getScore());
        return vo;
    }

    public void writeTemplate(Long termId, Long classId, OutputStream outputStream) {
        EvaluationTerm term = termService.requireTerm(termId);
        List<EvaluationCategory> categories = baseCategories();
        if (categories.isEmpty()) {
            throw new BizException(400, "No active base categories are configured");
        }
        List<StudentProfile> students = studentsOf(classId);
        students.sort((a, b) -> a.getStudentNo().compareTo(b.getStudentNo()));
        Map<Long, String> names = new HashMap<>();
        if (!students.isEmpty()) {
            for (SysUser user : sysUserMapper.selectBatchIds(students.stream().map(StudentProfile::getUserId).toList())) {
                names.put(user.getId(), user.getRealName());
            }
        }
        List<List<String>> head = new ArrayList<>();
        head.add(List.of("Student No."));
        head.add(List.of("Name"));
        for (EvaluationCategory category : categories) {
            head.add(List.of(category.getName()));
        }
        List<List<Object>> rows = new ArrayList<>();
        for (StudentProfile student : students) {
            List<Object> row = new ArrayList<>();
            row.add(student.getStudentNo());
            row.add(names.get(student.getUserId()));
            for (int i = 0; i < categories.size(); i++) {
                row.add(null);
            }
            rows.add(row);
        }
        EasyExcel.write(outputStream)
                .head(head)
                .autoCloseStream(false)
                .sheet("Base Scores")
                .doWrite(rows);
    }

    @Transactional
    public BaseScoreImportResult importExcel(Long termId, MultipartFile file) {
        EvaluationTerm term = termService.requireTerm(termId);
        assertEditable(term, "IMPORT", null, null);
        if (file == null || file.isEmpty()) {
            throw new BizException(400, "An .xlsx file is required");
        }
        List<EvaluationCategory> categories = baseCategories();
        if (categories.isEmpty()) {
            throw new BizException(400, "No active base categories are configured");
        }
        List<Map<Integer, String>> rows;
        try {
            rows = EasyExcel.read(file.getInputStream())
                    .headRowNumber(0)
                    .sheet(0)
                    .doReadSync();
        } catch (IOException ex) {
            throw new BizException(400, "The file could not be read");
        } catch (Exception ex) {
            throw new BizException(400, "The file is not a valid Excel workbook");
        }
        if (rows == null || rows.isEmpty()) {
            throw new BizException(400, "The workbook is empty");
        }
        validateHeader(rows.get(0), categories);

        LoginUser user = UserContext.get();
        Role role = Role.valueOf(user.getRole());
        Set<Long> visibleClasses = null;
        if (role != Role.ADMIN) {
            visibleClasses = new HashSet<>(dataScopeService.visibleClassIds());
        }
        Map<String, StudentProfile> byStudentNo = new HashMap<>();
        for (StudentProfile profile : studentProfileMapper.selectList(null)) {
            byStudentNo.put(profile.getStudentNo(), profile);
        }

        BaseScoreImportResult result = new BaseScoreImportResult();
        int success = 0;
        for (int i = 1; i < rows.size(); i++) {
            Map<Integer, String> row = rows.get(i);
            int excelRow = i + 1;
            if (row == null || row.isEmpty()) {
                continue;
            }
            boolean anyScore = false;
            for (int c = 0; c < categories.size(); c++) {
                String raw = row.get(c + 2);
                if (raw != null && !raw.isBlank()) {
                    anyScore = true;
                }
            }
            if (!anyScore) {
                continue;
            }
            String studentNo = cell(row, 0);
            String studentNoForError = studentNo == null ? "" : studentNo;
            if (studentNo == null || studentNo.isBlank()) {
                result.getFailed().add(new BaseScoreImportResult.FailedRow(excelRow, studentNoForError,
                        "student number is empty"));
                continue;
            }
            StudentProfile profile = byStudentNo.get(studentNo);
            if (profile == null) {
                result.getFailed().add(new BaseScoreImportResult.FailedRow(excelRow, studentNo,
                        "unknown student number"));
                continue;
            }
            if (visibleClasses != null && !visibleClasses.contains(profile.getClassId())) {
                result.getFailed().add(new BaseScoreImportResult.FailedRow(excelRow, studentNo,
                        "student is not in your classes"));
                continue;
            }
            List<BigDecimal> values = new ArrayList<>();
            String rowError = null;
            for (int c = 0; c < categories.size(); c++) {
                String raw = cell(row, c + 2);
                EvaluationCategory category = categories.get(c);
                BigDecimal value = null;
                if (raw != null) {
                    try {
                        value = new BigDecimal(raw);
                    } catch (NumberFormatException ex) {
                        rowError = "score in '" + category.getName() + "' is not a number";
                        break;
                    }
                    try {
                        value = validateScore(value, category);
                    } catch (BizException ex) {
                        rowError = ex.getMessage();
                        break;
                    }
                }
                values.add(value);
            }
            if (rowError != null) {
                result.getFailed().add(new BaseScoreImportResult.FailedRow(excelRow, studentNo, rowError));
                continue;
            }
            for (int c = 0; c < categories.size(); c++) {
                BigDecimal value = values.get(c);
                if (value != null) {
                    baseScoreMapper.upsert(profile.getUserId(), term.getId(), categories.get(c).getId(), value);
                }
            }
            success++;
        }
        result.setSuccess(success);
        Map<String, Object> summary = new LinkedHashMap<>();
        summary.put("termId", term.getId());
        summary.put("success", success);
        summary.put("failed", result.getFailed().size());
        auditService.log("base_score", "IMPORT", term.getId(), null, summary);
        return result;
    }

    private List<StudentProfile> studentsOf(Long classId) {
        if (classId != null) {
            dataScopeService.assertCanAccessClass(classId);
            return studentProfileMapper.selectList(new LambdaQueryWrapper<StudentProfile>()
                    .eq(StudentProfile::getClassId, classId)
                    .orderByAsc(StudentProfile::getStudentNo));
        }
        List<Long> classIds = dataScopeService.visibleClassIds();
        if (classIds.isEmpty()) {
            return new ArrayList<>();
        }
        return studentProfileMapper.selectList(new LambdaQueryWrapper<StudentProfile>()
                .in(StudentProfile::getClassId, classIds)
                .orderByAsc(StudentProfile::getStudentNo));
    }

    private List<EvaluationCategory> baseCategories() {
        return categoryMapper.selectList(new LambdaQueryWrapper<EvaluationCategory>()
                .eq(EvaluationCategory::getType, CategoryType.BASE.name())
                .eq(EvaluationCategory::getStatus, "ACTIVE")
                .orderByAsc(EvaluationCategory::getSortOrder)
                .orderByAsc(EvaluationCategory::getId));
    }

    private void assertEditable(EvaluationTerm term, String action, Long studentId, Long categoryId) {
        if (!TermStatus.PUBLISHED.name().equals(term.getStatus())
                && !TermStatus.ARCHIVED.name().equals(term.getStatus())) {
            return;
        }
        Map<String, Object> detail = new LinkedHashMap<>();
        detail.put("termId", term.getId());
        detail.put("termStatus", term.getStatus());
        detail.put("studentId", studentId);
        detail.put("categoryId", categoryId);
        auditService.logBlocked("base_score", action, studentId, detail);
        throw new BizException(409, "This term is " + term.getStatus() + " and is frozen for base score changes");
    }

    private BigDecimal validateScore(BigDecimal score, EvaluationCategory category) {
        if (score.signum() < 0 || score.compareTo(category.getMaxScore()) > 0) {
            throw new BizException(400, "score out of range 0-" + category.getMaxScore().stripTrailingZeros().toPlainString());
        }
        return score.setScale(2, RoundingMode.HALF_UP);
    }

    private void validateHeader(Map<Integer, String> header, List<EvaluationCategory> categories) {
        List<String> expected = new ArrayList<>();
        expected.add("Student No.");
        expected.add("Name");
        for (EvaluationCategory category : categories) {
            expected.add(category.getName());
        }
        int totalColumns = header == null ? 0 : header.size();
        for (int i = 0; i < expected.size(); i++) {
            if (header == null) {
                throw new BizException(400, "The file header does not match the template");
            }
            String actual = header.get(i);
            if (actual == null || !expected.get(i).equals(actual.trim())) {
                throw new BizException(400, "The file header does not match the template");
            }
        }
        for (int i = expected.size(); i < totalColumns; i++) {
            String extra = header.get(i);
            if (extra != null && !extra.isBlank()) {
                throw new BizException(400, "The file header does not match the template");
            }
        }
    }

    private String cell(Map<Integer, String> row, int index) {
        String value = row.get(index);
        return value == null ? null : value.trim();
    }
}
