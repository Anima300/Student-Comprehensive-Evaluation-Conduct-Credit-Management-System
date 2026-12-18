package com.campus.evaluation.dto;

import lombok.Data;

import java.math.BigDecimal;

@Data
public class DeductionRequest {
    private Long studentId;
    private Long termId;
    private Long categoryId;
    private Long ruleId;
    private BigDecimal points;
    private String reason;
    private String evidenceUrl;
    private String evidenceName;
}
