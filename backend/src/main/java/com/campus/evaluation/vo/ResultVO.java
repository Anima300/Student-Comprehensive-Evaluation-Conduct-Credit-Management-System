package com.campus.evaluation.vo;

import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.util.List;

@Data
public class ResultVO {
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
    private Integer classRank;
    private Integer majorRank;
    private LocalDateTime calculatedAt;
    private List<CategoryBreakdownVO> breakdown;
}
