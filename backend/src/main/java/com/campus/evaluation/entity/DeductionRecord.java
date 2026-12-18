package com.campus.evaluation.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDateTime;

@Data
@TableName("deduction_record")
public class DeductionRecord {
    @TableId(type = IdType.AUTO)
    private Long id;
    private Long studentId;
    private Long termId;
    private Long categoryId;
    private Long ruleId;
    private BigDecimal points;
    private String reason;
    private String evidenceUrl;
    private String evidenceName;
    private Long recordedBy;
    private LocalDateTime createdAt;
    private LocalDateTime updatedAt;
}
