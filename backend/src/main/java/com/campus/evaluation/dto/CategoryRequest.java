package com.campus.evaluation.dto;

import lombok.Data;

import java.math.BigDecimal;

@Data
public class CategoryRequest {
    private String name;
    private String code;
    private String type;
    private BigDecimal weight;
    private BigDecimal maxScore;
    private Integer sortOrder;
    private String status;
}
