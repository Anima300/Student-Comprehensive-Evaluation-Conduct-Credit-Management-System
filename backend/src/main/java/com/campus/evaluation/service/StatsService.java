package com.campus.evaluation.service;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.campus.evaluation.common.AppStatus;
import com.campus.evaluation.common.BizException;
import com.campus.evaluation.common.CategoryType;
import com.campus.evaluation.common.Role;
import com.campus.evaluation.common.UserContext;
import com.campus.evaluation.entity.BonusApplication;
import com.campus.evaluation.entity.EvaluationCategory;
import com.campus.evaluation.entity.EvaluationTerm;
import com.campus.evaluation.entity.StudentTermResult;
import com.campus.evaluation.mapper.BonusApplicationMapper;
import com.campus.evaluation.mapper.ClassInfoMapper;
import com.campus.evaluation.mapper.EvaluationCategoryMapper;
import com.campus.evaluation.mapper.StudentTermResultMapper;
import com.campus.evaluation.vo.ClassVO;
import com.campus.evaluation.vo.StatsOverviewVO;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@Service
@RequiredArgsConstructor
public class StatsService {

    private static final String[] BUCKET_LABELS = {"0-59", "60-69", "70-79", "80-89", "90+"};

    private final ClassInfoMapper classInfoMapper;
    private final EvaluationCategoryMapper categoryMapper;
    private final BonusApplicationMapper applicationMapper;
    private final StudentTermResultMapper resultMapper;
    private final TermService termService;
    private final DataScopeService dataScopeService;

    public StatsOverviewVO overview(Long termId) {
        Role role = Role.valueOf(UserContext.get().getRole());
        if (role != Role.ADMIN && role != Role.ADVISOR && role != Role.REP) {
            throw new BizException(403, "Dashboard statistics are only available to staff roles");
        }
        EvaluationTerm term = termService.resolveTerm(termId);
        List<Long> classIds = null;
        if (role != Role.ADMIN) {
            classIds = dataScopeService.visibleClassIds();
            if (classIds.isEmpty()) {
                StatsOverviewVO empty = new StatsOverviewVO();
                empty.setTermId(term.getId());
                empty.setTermName(term.getName());
                empty.setTermStatus(term.getStatus());
                empty.setAverageScore(new BigDecimal("0.00"));
                empty.setScoreBucketLabels(List.of(BUCKET_LABELS));
                empty.setApplicationStatusCounts(statusZeroMap());
                empty.setStatusFunnel(List.of());
                empty.setBonusByCategory(List.of());
                empty.setScoreDistribution(List.of());
                return empty;
            }
        }
        List<ClassVO> classes = classInfoMapper.selectClassVOs(classIds);

        List<Long> studentIds = dataScopeService.visibleStudentIds();
        List<BonusApplication> applications = List.of();
        if (!studentIds.isEmpty()) {
            applications = applicationMapper.selectList(new LambdaQueryWrapper<BonusApplication>()
                    .eq(BonusApplication::getTermId, term.getId())
                    .in(BonusApplication::getStudentId, studentIds));
        }
        Map<String, Long> statusCounts = statusZeroMap();
        for (BonusApplication application : applications) {
            statusCounts.merge(application.getStatus(), 1L, Long::sum);
        }

        List<StudentTermResult> results;
        if (role == Role.ADMIN) {
            results = resultMapper.selectList(new LambdaQueryWrapper<StudentTermResult>()
                    .eq(StudentTermResult::getTermId, term.getId()));
        } else {
            results = resultMapper.selectList(new LambdaQueryWrapper<StudentTermResult>()
                    .eq(StudentTermResult::getTermId, term.getId())
                    .in(StudentTermResult::getClassId, classIds));
        }
        Map<Long, List<StudentTermResult>> resultsByClass = new HashMap<>();
        for (StudentTermResult result : results) {
            resultsByClass.computeIfAbsent(result.getClassId(), k -> new ArrayList<>()).add(result);
        }

        StatsOverviewVO vo = new StatsOverviewVO();
        vo.setTermId(term.getId());
        vo.setTermName(term.getName());
        vo.setTermStatus(term.getStatus());
        vo.setTotalStudents(studentIds.size());
        vo.setResultCount(results.size());
        vo.setAverageScore(average(results));
        vo.setApplicationStatusCounts(statusCounts);
        vo.setScoreBucketLabels(List.of(BUCKET_LABELS));

        List<StatsOverviewVO.StatusCount> funnel = new ArrayList<>();
        for (AppStatus status : List.of(AppStatus.PENDING_L1, AppStatus.PENDING_L2, AppStatus.APPROVED)) {
            funnel.add(new StatsOverviewVO.StatusCount(status.name(), statusCounts.getOrDefault(status.name(), 0L)));
        }
        vo.setStatusFunnel(funnel);

        Map<Long, EvaluationCategory> categories = new HashMap<>();
        for (EvaluationCategory category : categoryMapper.selectList(null)) {
            categories.put(category.getId(), category);
        }
        Map<Long, BigDecimal> bonusByCategory = new LinkedHashMap<>();
        for (BonusApplication application : applications) {
            if (!AppStatus.APPROVED.name().equals(application.getStatus())
                    || application.getAwardedPoints() == null) {
                continue;
            }
            EvaluationCategory category = categories.get(application.getCategoryId());
            if (category == null || !CategoryType.BONUS.name().equals(category.getType())) {
                continue;
            }
            bonusByCategory.merge(category.getId(), application.getAwardedPoints(), BigDecimal::add);
        }
        List<StatsOverviewVO.CategoryStat> categoryStats = new ArrayList<>();
        for (EvaluationCategory category : categories.values().stream()
                .sorted((a, b) -> Integer.compare(a.getSortOrder() == null ? 0 : a.getSortOrder(),
                        b.getSortOrder() == null ? 0 : b.getSortOrder())).toList()) {
            BigDecimal points = bonusByCategory.get(category.getId());
            if (points != null) {
                categoryStats.add(new StatsOverviewVO.CategoryStat(category.getId(), category.getName(),
                        points.setScale(2, RoundingMode.HALF_UP)));
            }
        }
        vo.setBonusByCategory(categoryStats);

        List<StatsOverviewVO.ClassScoreDistribution> distribution = new ArrayList<>();
        for (ClassVO classVO : classes) {
            List<StudentTermResult> classResults = resultsByClass.getOrDefault(classVO.getId(), List.of());
            long[] buckets = new long[BUCKET_LABELS.length];
            for (StudentTermResult result : classResults) {
                buckets[bucketIndex(result.getFinalScore())]++;
            }
            List<Long> bucketList = new ArrayList<>();
            for (long bucket : buckets) {
                bucketList.add(bucket);
            }
            StatsOverviewVO.ClassScoreDistribution item = new StatsOverviewVO.ClassScoreDistribution();
            item.setClassId(classVO.getId());
            item.setClassName(classVO.getName());
            item.setBuckets(bucketList);
            item.setStudentCount(classResults.size());
            item.setAverageScore(average(classResults));
            distribution.add(item);
        }
        vo.setScoreDistribution(distribution);
        return vo;
    }

    private Map<String, Long> statusZeroMap() {
        Map<String, Long> map = new LinkedHashMap<>();
        for (AppStatus status : AppStatus.values()) {
            map.put(status.name(), 0L);
        }
        return map;
    }

    private BigDecimal average(List<StudentTermResult> results) {
        if (results.isEmpty()) {
            return new BigDecimal("0.00");
        }
        BigDecimal sum = BigDecimal.ZERO;
        for (StudentTermResult result : results) {
            sum = sum.add(result.getFinalScore());
        }
        return sum.divide(BigDecimal.valueOf(results.size()), 2, RoundingMode.HALF_UP);
    }

    private int bucketIndex(BigDecimal score) {
        if (score.compareTo(new BigDecimal("60")) < 0) {
            return 0;
        }
        if (score.compareTo(new BigDecimal("70")) < 0) {
            return 1;
        }
        if (score.compareTo(new BigDecimal("80")) < 0) {
            return 2;
        }
        if (score.compareTo(new BigDecimal("90")) < 0) {
            return 3;
        }
        return 4;
    }
}
