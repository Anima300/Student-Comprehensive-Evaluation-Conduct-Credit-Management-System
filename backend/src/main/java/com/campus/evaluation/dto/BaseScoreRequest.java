package com.campus.evaluation.dto;

import lombok.Data;

import java.math.BigDecimal;

@Data
public class BaseScoreRequest {
    private Long studentId;
    private Long termId;
    private Long categoryId;
    private BigDecimal score;
}
