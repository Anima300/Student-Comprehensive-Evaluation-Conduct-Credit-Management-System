package com.campus.evaluation.service;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.campus.evaluation.common.BizException;
import com.campus.evaluation.common.LoginUser;
import com.campus.evaluation.common.Role;
import com.campus.evaluation.common.UserContext;
import com.campus.evaluation.entity.AdvisorClass;
import com.campus.evaluation.entity.ClassInfo;
import com.campus.evaluation.entity.StudentProfile;
import com.campus.evaluation.mapper.AdvisorClassMapper;
import com.campus.evaluation.mapper.ClassInfoMapper;
import com.campus.evaluation.mapper.StudentProfileMapper;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.util.ArrayList;
import java.util.List;
import java.util.Objects;

/**
 * Single source of truth for role-based data isolation. Class assignments are
 * always read live from the database so reassigning a class takes effect
 * immediately.
 */
@Service
@RequiredArgsConstructor
public class DataScopeService {

    private final StudentProfileMapper studentProfileMapper;
    private final ClassInfoMapper classInfoMapper;
    private final AdvisorClassMapper advisorClassMapper;

    public List<Long> visibleClassIds() {
        LoginUser user = UserContext.get();
        Role role = Role.valueOf(user.getRole());
        if (role == Role.ADMIN) {
            List<Long> ids = new ArrayList<>();
            classInfoMapper.selectList(null).forEach(c -> ids.add(c.getId()));
            return ids;
        }
        if (role == Role.ADVISOR) {
            List<Long> ids = new ArrayList<>();
            advisorClassMapper.selectList(new LambdaQueryWrapper<AdvisorClass>()
                            .eq(AdvisorClass::getAdvisorId, user.getUserId()))
                    .forEach(ac -> ids.add(ac.getClassId()));
            return ids;
        }
        if (role == Role.REP) {
            List<Long> ids = new ArrayList<>();
            classInfoMapper.selectList(new LambdaQueryWrapper<ClassInfo>()
                            .eq(ClassInfo::getRepUserId, user.getUserId()))
                    .forEach(c -> ids.add(c.getId()));
            return ids;
        }
        if (role == Role.STUDENT) {
            StudentProfile profile = studentProfileMapper.selectOne(new LambdaQueryWrapper<StudentProfile>()
                    .eq(StudentProfile::getUserId, user.getUserId()));
            return profile == null ? List.of() : List.of(profile.getClassId());
        }
        return List.of();
    }

    public List<Long> visibleStudentIds() {
        LoginUser user = UserContext.get();
        Role role = Role.valueOf(user.getRole());
        if (role == Role.ADMIN) {
            List<Long> ids = new ArrayList<>();
            studentProfileMapper.selectList(null).forEach(p -> ids.add(p.getUserId()));
            return ids;
        }
        if (role == Role.STUDENT) {
            StudentProfile profile = studentProfileMapper.selectOne(new LambdaQueryWrapper<StudentProfile>()
                    .eq(StudentProfile::getUserId, user.getUserId()));
            return profile == null ? List.of() : List.of(user.getUserId());
        }
        List<Long> classIds = visibleClassIds();
        if (classIds.isEmpty()) {
            return List.of();
        }
        List<Long> ids = new ArrayList<>();
        studentProfileMapper.selectList(new LambdaQueryWrapper<StudentProfile>()
                        .in(StudentProfile::getClassId, classIds))
                .forEach(p -> ids.add(p.getUserId()));
        return ids;
    }

    public boolean canAccessStudent(Long studentId) {
        if (studentId == null) {
            return false;
        }
        LoginUser user = UserContext.get();
        Role role = Role.valueOf(user.getRole());
        StudentProfile profile = studentProfileMapper.selectOne(new LambdaQueryWrapper<StudentProfile>()
                .eq(StudentProfile::getUserId, studentId));
        if (profile == null) {
            return role == Role.ADMIN;
        }
        if (role == Role.ADMIN) {
            return true;
        }
        if (role == Role.STUDENT) {
            return Objects.equals(user.getUserId(), studentId);
        }
        return visibleClassIds().contains(profile.getClassId());
    }

    public void assertCanAccessStudent(Long studentId) {
        if (!canAccessStudent(studentId)) {
            throw new BizException(403, "You do not have access to this student");
        }
    }

    public boolean canAccessClass(Long classId) {
        if (classId == null) {
            return false;
        }
        LoginUser user = UserContext.get();
        if (Role.ADMIN.name().equals(user.getRole())) {
            return classInfoMapper.selectById(classId) != null;
        }
        return visibleClassIds().contains(classId);
    }

    public void assertCanAccessClass(Long classId) {
        if (!canAccessClass(classId)) {
            throw new BizException(403, "You do not have access to this class");
        }
    }

    public Long studentClassId(Long studentId) {
        StudentProfile profile = studentProfileMapper.selectOne(new LambdaQueryWrapper<StudentProfile>()
                .eq(StudentProfile::getUserId, studentId));
        return profile == null ? null : profile.getClassId();
    }
}
