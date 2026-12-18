package com.campus.evaluation.dto;

import lombok.Data;

import java.math.BigDecimal;

@Data
public class RuleRequest {
    private Long categoryId;
    private String name;
    private BigDecimal points;
    private BigDecimal minPoints;
    private BigDecimal maxPoints;
    private String description;
    private String status;
}
