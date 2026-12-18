package com.campus.evaluation.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDateTime;

@Data
@TableName("student_term_result")
public class StudentTermResult {
    @TableId(type = IdType.AUTO)
    private Long id;
    private Long studentId;
    private Long termId;
    private String studentNo;
    private String studentName;
    private Long classId;
    private Long majorId;
    private BigDecimal baseTotal;
    private BigDecimal bonusTotal;
    private BigDecimal deductionTotal;
    private BigDecimal finalScore;
    private String baseJson;
    private String bonusJson;
    private String deductionJson;
    private Integer classRank;
    private Integer majorRank;
    private LocalDateTime calculatedAt;
    private LocalDateTime updatedAt;
}
