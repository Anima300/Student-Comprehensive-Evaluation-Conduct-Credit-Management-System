package com.campus.evaluation.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("term_status_transition")
public class TermStatusTransition {
    @TableId(type = IdType.AUTO)
    private Long id;
    private String fromStatus;
    private String toStatus;
    private String note;
    private LocalDateTime createdAt;
}
