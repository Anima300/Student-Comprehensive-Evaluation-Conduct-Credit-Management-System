package com.campus.evaluation.vo;

import lombok.Data;

import java.util.List;

@Data
public class CurrentUserVO {
    private Long id;
    private String username;
    private String realName;
    private String role;
    private String studentNo;
    private Long classId;
    private String className;
    private Long majorId;
    private String majorName;
    private List<Long> advisorClassIds;
    private List<String> advisorClassNames;
}
