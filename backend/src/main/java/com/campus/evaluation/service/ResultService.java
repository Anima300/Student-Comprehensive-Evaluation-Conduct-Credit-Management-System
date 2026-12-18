package com.campus.evaluation.service;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.campus.evaluation.common.AppStatus;
import com.campus.evaluation.common.BizException;
import com.campus.evaluation.common.CategoryType;
import com.campus.evaluation.common.LoginUser;
import com.campus.evaluation.common.Role;
import com.campus.evaluation.common.TermStatus;
import com.campus.evaluation.common.UserContext;
import com.campus.evaluation.entity.BaseScoreRecord;
import com.campus.evaluation.entity.BonusApplication;
import com.campus.evaluation.entity.ClassInfo;
import com.campus.evaluation.entity.DeductionRecord;
import com.campus.evaluation.entity.EvaluationCategory;
import com.campus.evaluation.entity.EvaluationTerm;
import com.campus.evaluation.entity.Major;
import com.campus.evaluation.entity.StudentProfile;
import com.campus.evaluation.entity.StudentTermResult;
import com.campus.evaluation.entity.SysUser;
import com.campus.evaluation.mapper.BaseScoreRecordMapper;
import com.campus.evaluation.mapper.BonusApplicationMapper;
import com.campus.evaluation.mapper.ClassInfoMapper;
import com.campus.evaluation.mapper.DeductionRecordMapper;
import com.campus.evaluation.mapper.EvaluationCategoryMapper;
import com.campus.evaluation.mapper.MajorMapper;
import com.campus.evaluation.mapper.StudentProfileMapper;
import com.campus.evaluation.mapper.StudentTermResultMapper;
import com.campus.evaluation.mapper.SysUserMapper;
import com.campus.evaluation.vo.CategoryBreakdownVO;
import com.campus.evaluation.vo.RankingRowVO;
import com.campus.evaluation.vo.ResultVO;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@Service
@RequiredArgsConstructor
public class ResultService {

    private static final BigDecimal ZERO = new BigDecimal("0.00");

    private final EvaluationCategoryMapper categoryMapper;
    private final StudentProfileMapper studentProfileMapper;
    private final SysUserMapper sysUserMapper;
    private final ClassInfoMapper classInfoMapper;
    private final MajorMapper majorMapper;
    private final BaseScoreRecordMapper baseScoreMapper;
    private final BonusApplicationMapper applicationMapper;
    private final DeductionRecordMapper deductionMapper;
    private final StudentTermResultMapper resultMapper;
    private final TermService termService;
    private final DataScopeService dataScopeService;
    private final AuditService auditService;
    private final ObjectMapper objectMapper;

    @Transactional
    public void calculate(Long termId) {
        EvaluationTerm term = termService.requireTerm(termId);
        if (TermStatus.PUBLISHED.name().equals(term.getStatus())
                || TermStatus.ARCHIVED.name().equals(term.getStatus())) {
            blockedCalculate(term, "This term is " + term.getStatus() + " and frozen; reopen it in REVIEW_L2 before recalculating");
        }
        if (!TermStatus.REVIEW_L2.name().equals(term.getStatus())) {
            blockedCalculate(term, "The term must be in REVIEW_L2 to calculate results (current status: " + term.getStatus() + ")");
        }
        termService.assertTransition(TermStatus.REVIEW_L2.name(), TermStatus.CALCULATED.name());

        List<EvaluationCategory> categories = categoryMapper.selectList(new LambdaQueryWrapper<EvaluationCategory>()
                .eq(EvaluationCategory::getStatus, "ACTIVE")
                .orderByAsc(EvaluationCategory::getSortOrder)
                .orderByAsc(EvaluationCategory::getId));
        List<StudentProfile> profiles = studentProfileMapper.selectList(null);
        Map<Long, SysUser> users = new HashMap<>();
        if (!profiles.isEmpty()) {
            for (SysUser user : sysUserMapper.selectBatchIds(profiles.stream().map(StudentProfile::getUserId).toList())) {
                users.put(user.getId(), user);
            }
        }

        Map<Long, List<BaseScoreRecord>> baseByStudent = new HashMap<>();
        for (BaseScoreRecord record : baseScoreMapper.selectList(new LambdaQueryWrapper<BaseScoreRecord>()
                .eq(BaseScoreRecord::getTermId, term.getId()))) {
            baseByStudent.computeIfAbsent(record.getStudentId(), k -> new ArrayList<>()).add(record);
        }
        Map<Long, List<BonusApplication>> bonusByStudent = new HashMap<>();
        for (BonusApplication application : applicationMapper.selectList(new LambdaQueryWrapper<BonusApplication>()
                .eq(BonusApplication::getTermId, term.getId())
                .eq(BonusApplication::getStatus, AppStatus.APPROVED.name()))) {
            bonusByStudent.computeIfAbsent(application.getStudentId(), k -> new ArrayList<>()).add(application);
        }
        Map<Long, List<DeductionRecord>> deductionByStudent = new HashMap<>();
        for (DeductionRecord record : deductionMapper.selectList(new LambdaQueryWrapper<DeductionRecord>()
                .eq(DeductionRecord::getTermId, term.getId()))) {
            deductionByStudent.computeIfAbsent(record.getStudentId(), k -> new ArrayList<>()).add(record);
        }

        for (StudentProfile profile : profiles) {
            List<CategoryBreakdownVO> baseItems = new ArrayList<>();
            List<CategoryBreakdownVO> bonusItems = new ArrayList<>();
            List<CategoryBreakdownVO> deductionItems = new ArrayList<>();
            BigDecimal baseTotal = ZERO;
            BigDecimal bonusTotal = ZERO;
            BigDecimal deductionTotal = ZERO;

            for (EvaluationCategory category : categories) {
                CategoryBreakdownVO item = new CategoryBreakdownVO();
                item.setCategoryId(category.getId());
                item.setCategoryName(category.getName());
                item.setType(category.getType());
                if (CategoryType.BASE.name().equals(category.getType())) {
                    BigDecimal raw = sumBase(baseByStudent.get(profile.getUserId()), category.getId());
                    BigDecimal capped = raw.min(category.getMaxScore());
                    BigDecimal contribution = scale(capped.multiply(category.getWeight()));
                    fill(item, raw, scale(raw), ZERO, category.getMaxScore(), capped, category.getWeight(), contribution);
                    baseItems.add(item);
                    baseTotal = baseTotal.add(contribution);
                } else if (CategoryType.BONUS.name().equals(category.getType())) {
                    BigDecimal raw = sumBonus(bonusByStudent.get(profile.getUserId()), category.getId());
                    BigDecimal capped = raw.min(category.getMaxScore());
                    BigDecimal contribution = scale(capped.multiply(category.getWeight()));
                    fill(item, raw, ZERO, scale(raw), category.getMaxScore(), capped, category.getWeight(), contribution);
                    bonusItems.add(item);
                    bonusTotal = bonusTotal.add(contribution);
                } else {
                    BigDecimal raw = sumDeduction(deductionByStudent.get(profile.getUserId()), category.getId());
                    fill(item, raw, ZERO, scale(raw), null, null, null, raw.negate());
                    item.setDeduction(scale(raw));
                    deductionItems.add(item);
                    deductionTotal = deductionTotal.add(raw);
                }
            }
            baseTotal = scale(baseTotal);
            bonusTotal = scale(bonusTotal);
            deductionTotal = scale(deductionTotal);
            BigDecimal finalScore = baseTotal.add(bonusTotal).subtract(deductionTotal);
            if (finalScore.signum() < 0) {
                finalScore = ZERO;
            }
            finalScore = scale(finalScore);

            SysUser user = users.get(profile.getUserId());
            StudentTermResult result = new StudentTermResult();
            result.setStudentId(profile.getUserId());
            result.setTermId(term.getId());
            result.setStudentNo(profile.getStudentNo());
            result.setStudentName(user == null ? "" : user.getRealName());
            result.setClassId(profile.getClassId());
            result.setMajorId(profile.getMajorId());
            result.setBaseTotal(baseTotal);
            result.setBonusTotal(bonusTotal);
            result.setDeductionTotal(deductionTotal);
            result.setFinalScore(finalScore);
            try {
                result.setBaseJson(objectMapper.writeValueAsString(baseItems));
                result.setBonusJson(objectMapper.writeValueAsString(bonusItems));
                result.setDeductionJson(objectMapper.writeValueAsString(deductionItems));
            } catch (Exception ex) {
                throw new BizException(500, "Failed to serialise the score breakdown");
            }
            resultMapper.upsertResult(result);
        }
        resultMapper.updateClassRanks(term.getId());
        resultMapper.updateMajorRanks(term.getId());

        String beforeStatus = term.getStatus();
        termService.setStatusOnly(term, TermStatus.CALCULATED);
        Map<String, Object> beforeDetail = new LinkedHashMap<>();
        beforeDetail.put("status", beforeStatus);
        Map<String, Object> afterDetail = new LinkedHashMap<>();
        afterDetail.put("status", TermStatus.CALCULATED.name());
        afterDetail.put("studentCount", profiles.size());
        auditService.log("result", "CALCULATE", term.getId(), beforeDetail, afterDetail);
        auditService.log("term", "STATUS_CHANGE", term.getId(),
                Map.of("status", beforeStatus), Map.of("status", TermStatus.CALCULATED.name()));
    }

    public List<RankingRowVO> ranking(Long termId, Long classId, Long majorId) {
        EvaluationTerm term = termService.requireTerm(termId);
        if (classId != null && majorId != null) {
            throw new BizException(400, "Specify either classId or majorId, not both");
        }
        LoginUser user = UserContext.get();
        Role role = Role.valueOf(user.getRole());

        if (classId == null && majorId == null) {
            if (role == Role.STUDENT || role == Role.REP) {
                List<Long> own = dataScopeService.visibleClassIds();
                if (own.isEmpty()) {
                    throw new BizException(403, "You do not have a class assignment");
                }
                classId = own.get(0);
            } else {
                throw new BizException(400, "classId or majorId is required");
            }
        }

        if (classId != null) {
            if (role == Role.STUDENT || role == Role.REP) {
                List<Long> own = dataScopeService.visibleClassIds();
                if (!own.contains(classId)) {
                    throw new BizException(403, "You may only view the ranking of your own class");
                }
            } else if (role == Role.ADVISOR) {
                dataScopeService.assertCanAccessClass(classId);
            } else if (classInfoMapper.selectById(classId) == null) {
                throw new BizException(404, "Class not found");
            }
            List<RankingRowVO> rows = resultMapper.selectRanking(term.getId(), classId, null, null);
            rows.forEach(row -> row.setRank(row.getClassRank()));
            return rows;
        }

        // Major ranking is not available to students or class representatives.
        if (role == Role.STUDENT || role == Role.REP) {
            throw new BizException(403, "Students may only view their own class ranking");
        }
        if (majorMapper.selectById(majorId) == null) {
            throw new BizException(404, "Major not found");
        }
        List<Long> classIds = null;
        if (role == Role.ADVISOR) {
            List<Long> advised = dataScopeService.visibleClassIds();
            List<Long> inMajor = classInfoMapper.selectList(new LambdaQueryWrapper<ClassInfo>()
                            .eq(ClassInfo::getMajorId, majorId).in(ClassInfo::getId, advised.isEmpty() ? List.of(-1L) : advised))
                    .stream().map(ClassInfo::getId).toList();
            if (inMajor.isEmpty()) {
                throw new BizException(403, "You have no advised class in this major");
            }
            classIds = inMajor;
        }
        List<RankingRowVO> rows = resultMapper.selectRanking(term.getId(), null, majorId, classIds);
        rows.forEach(row -> row.setRank(row.getMajorRank()));
        return rows;
    }

    public ResultVO me(Long termId) {
        LoginUser user = UserContext.get();
        StudentProfile profile = studentProfileMapper.selectOne(new LambdaQueryWrapper<StudentProfile>()
                .eq(StudentProfile::getUserId, user.getUserId()));
        if (profile == null) {
            throw new BizException(404, "Student profile not found");
        }
        Long resolvedTermId = termId;
        if (resolvedTermId == null) {
            StudentTermResult latest = resultMapper.selectOne(new LambdaQueryWrapper<StudentTermResult>()
                    .eq(StudentTermResult::getStudentId, user.getUserId())
                    .orderByDesc(StudentTermResult::getTermId).last("LIMIT 1"));
            if (latest == null) {
                throw new BizException(404, "No result has been calculated for this student yet");
            }
            resolvedTermId = latest.getTermId();
        }
        return buildResult(user.getUserId(), resolvedTermId);
    }

    public ResultVO byStudent(Long studentId, Long termId) {
        dataScopeService.assertCanAccessStudent(studentId);
        Long resolvedTermId = termId;
        if (resolvedTermId == null) {
            StudentTermResult latest = resultMapper.selectOne(new LambdaQueryWrapper<StudentTermResult>()
                    .eq(StudentTermResult::getStudentId, studentId)
                    .orderByDesc(StudentTermResult::getTermId).last("LIMIT 1"));
            if (latest == null) {
                throw new BizException(404, "No result has been calculated for this student yet");
            }
            resolvedTermId = latest.getTermId();
        }
        return buildResult(studentId, resolvedTermId);
    }

    private ResultVO buildResult(Long studentId, Long termId) {
        EvaluationTerm term = termService.requireTerm(termId);
        StudentTermResult result = resultMapper.selectOne(new LambdaQueryWrapper<StudentTermResult>()
                .eq(StudentTermResult::getStudentId, studentId)
                .eq(StudentTermResult::getTermId, term.getId()));
        if (result == null) {
            throw new BizException(404, "No result has been calculated for this term");
        }
        ResultVO vo = new ResultVO();
        vo.setStudentId(studentId);
        vo.setStudentNo(result.getStudentNo());
        vo.setStudentName(result.getStudentName());
        vo.setClassId(result.getClassId());
        vo.setMajorId(result.getMajorId());
        ClassInfo classInfo = classInfoMapper.selectById(result.getClassId());
        vo.setClassName(classInfo == null ? null : classInfo.getName());
        Major major = majorMapper.selectById(result.getMajorId());
        vo.setMajorName(major == null ? null : major.getName());
        vo.setTermId(term.getId());
        vo.setTermName(term.getName());
        vo.setBaseTotal(result.getBaseTotal());
        vo.setBonusTotal(result.getBonusTotal());
        vo.setDeductionTotal(result.getDeductionTotal());
        vo.setFinalScore(result.getFinalScore());
        vo.setClassRank(result.getClassRank());
        vo.setMajorRank(result.getMajorRank());
        vo.setCalculatedAt(result.getCalculatedAt());
        List<CategoryBreakdownVO> breakdown = new ArrayList<>();
        breakdown.addAll(parse(result.getBaseJson()));
        breakdown.addAll(parse(result.getBonusJson()));
        breakdown.addAll(parse(result.getDeductionJson()));
        vo.setBreakdown(breakdown);
        return vo;
    }

    private List<CategoryBreakdownVO> parse(String json) {
        if (json == null || json.isBlank()) {
            return List.of();
        }
        try {
            return objectMapper.readValue(json, new TypeReference<List<CategoryBreakdownVO>>() {
            });
        } catch (Exception ex) {
            throw new BizException(500, "Stored score breakdown is corrupt");
        }
    }

    private void fill(CategoryBreakdownVO item, BigDecimal raw, BigDecimal base, BigDecimal bonus,
                      BigDecimal cap, BigDecimal capped, BigDecimal weight, BigDecimal contribution) {
        item.setRaw(scale(raw));
        item.setBase(scale(base));
        item.setBonus(scale(bonus));
        item.setDeduction(ZERO);
        item.setCap(cap);
        item.setCapped(capped);
        item.setWeight(weight);
        item.setContribution(scale(contribution));
    }

    private BigDecimal sumBase(List<BaseScoreRecord> records, Long categoryId) {
        BigDecimal sum = ZERO;
        if (records != null) {
            for (BaseScoreRecord record : records) {
                if (categoryId.equals(record.getCategoryId())) {
                    sum = sum.add(record.getScore());
                }
            }
        }
        return sum;
    }

    private BigDecimal sumBonus(List<BonusApplication> records, Long categoryId) {
        BigDecimal sum = ZERO;
        if (records != null) {
            for (BonusApplication record : records) {
                if (categoryId.equals(record.getCategoryId()) && record.getAwardedPoints() != null) {
                    sum = sum.add(record.getAwardedPoints());
                }
            }
        }
        return sum;
    }

    private BigDecimal sumDeduction(List<DeductionRecord> records, Long categoryId) {
        BigDecimal sum = ZERO;
        if (records != null) {
            for (DeductionRecord record : records) {
                if (categoryId.equals(record.getCategoryId())) {
                    sum = sum.add(record.getPoints());
                }
            }
        }
        return sum;
    }

    private BigDecimal scale(BigDecimal value) {
        return value.setScale(2, RoundingMode.HALF_UP);
    }

    private void blockedCalculate(EvaluationTerm term, String message) {
        Map<String, Object> detail = new LinkedHashMap<>();
        detail.put("termId", term.getId());
        detail.put("termStatus", term.getStatus());
        detail.put("message", message);
        auditService.logBlocked("result", "CALCULATE", term.getId(), detail);
        throw new BizException(409, message);
    }
}
