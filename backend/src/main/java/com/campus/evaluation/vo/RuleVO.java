package com.campus.evaluation.vo;

import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDateTime;

@Data
public class RuleVO {
    private Long id;
    private Long categoryId;
    private String categoryName;
    private String categoryType;
    private String name;
    private BigDecimal points;
    private BigDecimal minPoints;
    private BigDecimal maxPoints;
    private String description;
    private String status;
    private LocalDateTime createdAt;
    private LocalDateTime updatedAt;
}
