package com.campus.evaluation.vo;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.math.BigDecimal;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;

@Data
public class StatsOverviewVO {
    private Long termId;
    private String termName;
    private String termStatus;
    private long totalStudents;
    private long resultCount;
    private BigDecimal averageScore;
    private Map<String, Long> applicationStatusCounts;
    private List<String> scoreBucketLabels;
    private List<StatusCount> statusFunnel;
    private List<CategoryStat> bonusByCategory;
    private List<ClassScoreDistribution> scoreDistribution;

    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    public static class StatusCount {
        private String status;
        private long count;
    }

    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    public static class CategoryStat {
        private Long categoryId;
        private String categoryName;
        private BigDecimal points;
    }

    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    public static class ClassScoreDistribution {
        private Long classId;
        private String className;
        private List<Long> buckets = new ArrayList<>();
        private long studentCount;
        private BigDecimal averageScore;
    }
}
