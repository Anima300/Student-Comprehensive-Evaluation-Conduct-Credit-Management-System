package com.campus.evaluation.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("advisor_class")
public class AdvisorClass {
    @TableId(type = IdType.AUTO)
    private Long id;
    private Long advisorId;
    private Long classId;
    private LocalDateTime createdAt;
}
