package com.campus.evaluation.vo;

import lombok.Data;

import java.math.BigDecimal;

@Data
public class CategoryBreakdownVO {
    private Long categoryId;
    private String categoryName;
    private String type;
    private BigDecimal raw;
    private BigDecimal base;
    private BigDecimal bonus;
    private BigDecimal deduction;
    private BigDecimal cap;
    private BigDecimal capped;
    private BigDecimal weight;
    private BigDecimal contribution;
}
