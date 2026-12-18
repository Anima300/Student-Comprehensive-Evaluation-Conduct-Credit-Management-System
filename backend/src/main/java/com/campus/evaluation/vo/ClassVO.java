package com.campus.evaluation.vo;

import lombok.Data;

import java.time.LocalDateTime;

@Data
public class ClassVO {
    private Long id;
    private String name;
    private Long majorId;
    private String majorName;
    private Integer grade;
    private Long repUserId;
    private String repName;
    private Long studentCount;
    private LocalDateTime createdAt;
}
