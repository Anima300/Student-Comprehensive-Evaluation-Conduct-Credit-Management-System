package com.campus.evaluation.vo;

import lombok.Data;

import java.math.BigDecimal;

@Data
public class BaseScoreVO {
    private Long id;
    private Long studentId;
    private String studentNo;
    private String studentName;
    private Long termId;
    private Long classId;
    private String className;
    private Long categoryId;
    private String categoryName;
    private Integer sortOrder;
    private BigDecimal score;
}
