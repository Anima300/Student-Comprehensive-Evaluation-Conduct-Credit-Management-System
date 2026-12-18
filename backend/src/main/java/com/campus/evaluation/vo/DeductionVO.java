package com.campus.evaluation.vo;

import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDateTime;

@Data
public class DeductionVO {
    private Long id;
    private Long studentId;
    private String studentName;
    private String studentNo;
    private Long classId;
    private String className;
    private Long termId;
    private String termName;
    private Long categoryId;
    private String categoryName;
    private Long ruleId;
    private String ruleName;
    private BigDecimal points;
    private String reason;
    private String evidenceUrl;
    private String evidenceName;
    private Long recordedBy;
    private String recorderName;
    private LocalDateTime createdAt;
}
