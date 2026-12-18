package com.campus.evaluation.service;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.campus.evaluation.common.BizException;
import com.campus.evaluation.common.CategoryType;
import com.campus.evaluation.common.LoginUser;
import com.campus.evaluation.common.Role;
import com.campus.evaluation.common.TermStatus;
import com.campus.evaluation.common.UserContext;
import com.campus.evaluation.dto.DeductionRequest;
import com.campus.evaluation.entity.EvaluationCategory;
import com.campus.evaluation.entity.EvaluationTerm;
import com.campus.evaluation.entity.ScoringRule;
import com.campus.evaluation.entity.StudentProfile;
import com.campus.evaluation.entity.DeductionRecord;
import com.campus.evaluation.mapper.DeductionRecordMapper;
import com.campus.evaluation.mapper.EvaluationCategoryMapper;
import com.campus.evaluation.mapper.ScoringRuleMapper;
import com.campus.evaluation.mapper.StudentProfileMapper;
import com.campus.evaluation.vo.DeductionVO;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.LocalDateTime;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@Service
@RequiredArgsConstructor
public class DeductionService {

    private final DeductionRecordMapper deductionMapper;
    private final StudentProfileMapper studentProfileMapper;
    private final EvaluationCategoryMapper categoryMapper;
    private final ScoringRuleMapper ruleMapper;
    private final TermService termService;
    private final DataScopeService dataScopeService;
    private final FileStorageService fileStorageService;
    private final AuditService auditService;

    public List<DeductionVO> list(Long termId, Long classId, Long studentId) {
        LoginUser user = UserContext.get();
        Role role = Role.valueOf(user.getRole());
        List<Long> classIds;
        if (role == Role.ADMIN) {
            classIds = classId == null ? null : List.of(classId);
        } else if (role == Role.ADVISOR || role == Role.REP) {
            if (classId != null) {
                dataScopeService.assertCanAccessClass(classId);
                classIds = List.of(classId);
            } else {
                classIds = dataScopeService.visibleClassIds();
                if (classIds.isEmpty()) {
                    return List.of();
                }
            }
        } else {
            throw new BizException(403, "Deduction records are not available to this role");
        }
        if (studentId != null) {
            dataScopeService.assertCanAccessStudent(studentId);
        }
        return deductionMapper.selectDeductionVOs(termId, classIds, studentId);
    }

    @Transactional
    public DeductionVO create(DeductionRequest request) {
        if (request == null) {
            throw new BizException(400, "Request body is required");
        }
        if (request.getStudentId() == null || request.getTermId() == null || request.getCategoryId() == null
                || request.getRuleId() == null) {
            throw new BizException(400, "studentId, termId, categoryId and ruleId are required");
        }
        String reason = required(request.getReason(), "Reason is required");
        EvaluationTerm term = termService.requireTerm(request.getTermId());
        assertEditable(term, "CREATE", request.getStudentId());

        StudentProfile profile = studentProfileMapper.selectOne(new LambdaQueryWrapper<StudentProfile>()
                .eq(StudentProfile::getUserId, request.getStudentId()));
        if (profile == null) {
            throw new BizException(404, "Student not found");
        }
        dataScopeService.assertCanAccessStudent(profile.getUserId());

        EvaluationCategory category = categoryMapper.selectById(request.getCategoryId());
        if (category == null || !CategoryType.DEDUCTION.name().equals(category.getType())) {
            throw new BizException(400, "The selected category is not a deduction category");
        }
        if (!"ACTIVE".equals(category.getStatus())) {
            throw new BizException(400, "The selected category is disabled");
        }
        ScoringRule rule = ruleMapper.selectById(request.getRuleId());
        if (rule == null || !rule.getCategoryId().equals(category.getId())) {
            throw new BizException(400, "The selected rule does not belong to the category");
        }
        if (!"ACTIVE".equals(rule.getStatus())) {
            throw new BizException(400, "The selected rule is disabled");
        }
        BigDecimal points = request.getPoints() == null ? rule.getPoints() : request.getPoints();
        if (points == null) {
            throw new BizException(400, "Points are required");
        }
        if (points.signum() < 0) {
            throw new BizException(400, "Points must not be negative");
        }
        validateRange(points, rule.getMinPoints(), rule.getMaxPoints());
        points = points.setScale(2, RoundingMode.HALF_UP);
        fileStorageService.validateStoredUrl(request.getEvidenceUrl(), "Evidence");

        DeductionRecord record = new DeductionRecord();
        record.setStudentId(request.getStudentId());
        record.setTermId(term.getId());
        record.setCategoryId(category.getId());
        record.setRuleId(rule.getId());
        record.setPoints(points);
        record.setReason(reason);
        record.setEvidenceUrl(request.getEvidenceUrl());
        record.setEvidenceName(request.getEvidenceName());
        record.setRecordedBy(UserContext.get().getUserId());
        LocalDateTime now = LocalDateTime.now();
        record.setCreatedAt(now);
        record.setUpdatedAt(now);
        deductionMapper.insert(record);
        auditService.log("deduction", "CREATE", record.getId(), null, record);

        return deductionMapper.selectDeductionVOs(term.getId(), null, request.getStudentId())
                .stream().filter(d -> d.getId().equals(record.getId())).findFirst()
                .orElseThrow(() -> new BizException(404, "Deduction record was not found after creation"));
    }

    @Transactional
    public void delete(Long id) {
        DeductionRecord record = deductionMapper.selectById(id);
        if (record == null) {
            throw new BizException(404, "Deduction record not found");
        }
        dataScopeService.assertCanAccessStudent(record.getStudentId());
        EvaluationTerm term = termService.requireTerm(record.getTermId());
        assertEditable(term, "DELETE", record.getStudentId());
        deductionMapper.deleteById(id);
        auditService.log("deduction", "DELETE", id, record, null);
    }

    private void assertEditable(EvaluationTerm term, String action, Long studentId) {
        if (!TermStatus.PUBLISHED.name().equals(term.getStatus())
                && !TermStatus.ARCHIVED.name().equals(term.getStatus())) {
            return;
        }
        Map<String, Object> detail = new LinkedHashMap<>();
        detail.put("termId", term.getId());
        detail.put("termStatus", term.getStatus());
        detail.put("studentId", studentId);
        auditService.logBlocked("deduction", action, studentId, detail);
        throw new BizException(409, "This term is " + term.getStatus() + " and is frozen for deduction changes");
    }

    private void validateRange(BigDecimal points, BigDecimal min, BigDecimal max) {
        if (min != null && points.compareTo(min) < 0 || max != null && points.compareTo(max) > 0) {
            throw new BizException(400, "Points are outside the rule's allowed range");
        }
    }

    private String required(String value, String message) {
        if (value == null || value.isBlank()) {
            throw new BizException(400, message);
        }
        return value.trim();
    }
}
