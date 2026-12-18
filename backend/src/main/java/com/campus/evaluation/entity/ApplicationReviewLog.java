package com.campus.evaluation.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDateTime;

@Data
@TableName("application_review_log")
public class ApplicationReviewLog {
    @TableId(type = IdType.AUTO)
    private Long id;
    private Long applicationId;
    private Integer tier;
    private String action;
    private BigDecimal pointsAfter;
    private String comment;
    private Long reviewerId;
    private LocalDateTime createdAt;
}
