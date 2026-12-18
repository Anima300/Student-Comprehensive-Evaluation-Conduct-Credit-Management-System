package com.campus.evaluation.vo;

import lombok.Data;

import java.math.BigDecimal;

@Data
public class RankingRowVO {
    private Integer rank;
    private Integer classRank;
    private Integer majorRank;
    private Long studentId;
    private String studentNo;
    private String studentName;
    private Long classId;
    private String className;
    private Long majorId;
    private String majorName;
    private Long termId;
    private String termName;
    private BigDecimal baseTotal;
    private BigDecimal bonusTotal;
    private BigDecimal deductionTotal;
    private BigDecimal finalScore;
}
