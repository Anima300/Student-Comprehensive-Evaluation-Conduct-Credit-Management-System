package com.campus.evaluation.dto;

import lombok.Data;

import java.util.List;

@Data
public class UserCreateRequest {
    private String username;
    private String password;
    private String realName;
    private String role;
    private String studentNo;
    private Long classId;
    private Integer enrollmentYear;
    private List<Long> advisorClassIds;
    private String status;
}
