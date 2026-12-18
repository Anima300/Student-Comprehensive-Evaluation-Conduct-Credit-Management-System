package com.campus.evaluation.common;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

@Data
@NoArgsConstructor
@AllArgsConstructor
public class LoginUser {

    private Long userId;
    private String username;
    private String realName;
    private String role;

    public boolean hasRole(Role... roles) {
        for (Role role : roles) {
            if (role.name().equals(this.role)) {
                return true;
            }
        }
        return false;
    }
}
