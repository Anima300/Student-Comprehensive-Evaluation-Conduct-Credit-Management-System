package com.campus.evaluation.dto;

import lombok.Data;

import java.util.List;

@Data
public class UserUpdateRequest {
    private String realName;
    private String role;
    private String status;
    private String password;
    private String studentNo;
    private Long classId;
    private Integer enrollmentYear;
    private List<Long> advisorClassIds;
}
