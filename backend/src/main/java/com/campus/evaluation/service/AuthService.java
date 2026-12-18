package com.campus.evaluation.service;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.campus.evaluation.common.BizException;
import com.campus.evaluation.common.LoginUser;
import com.campus.evaluation.common.UserContext;
import com.campus.evaluation.common.UserStatus;
import com.campus.evaluation.dto.LoginRequest;
import com.campus.evaluation.entity.AdvisorClass;
import com.campus.evaluation.entity.ClassInfo;
import com.campus.evaluation.entity.Major;
import com.campus.evaluation.entity.StudentProfile;
import com.campus.evaluation.entity.SysUser;
import com.campus.evaluation.mapper.AdvisorClassMapper;
import com.campus.evaluation.mapper.ClassInfoMapper;
import com.campus.evaluation.mapper.MajorMapper;
import com.campus.evaluation.mapper.StudentProfileMapper;
import com.campus.evaluation.mapper.SysUserMapper;
import com.campus.evaluation.security.JwtUtil;
import com.campus.evaluation.vo.CurrentUserVO;
import com.campus.evaluation.vo.LoginResultVO;
import lombok.RequiredArgsConstructor;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;

import java.util.ArrayList;
import java.util.List;

@Service
@RequiredArgsConstructor
public class AuthService {

    private final SysUserMapper sysUserMapper;
    private final StudentProfileMapper studentProfileMapper;
    private final ClassInfoMapper classInfoMapper;
    private final MajorMapper majorMapper;
    private final AdvisorClassMapper advisorClassMapper;
    private final PasswordEncoder passwordEncoder;
    private final JwtUtil jwtUtil;

    public LoginResultVO login(LoginRequest request) {
        if (request == null || request.getUsername() == null || request.getUsername().isBlank()
                || request.getPassword() == null || request.getPassword().isEmpty()) {
            throw new BizException(400, "Username and password are required");
        }
        SysUser user = sysUserMapper.selectOne(new LambdaQueryWrapper<SysUser>()
                .eq(SysUser::getUsername, request.getUsername().trim()));
        if (user == null || !UserStatus.ACTIVE.name().equals(user.getStatus())
                || !passwordEncoder.matches(request.getPassword(), user.getPassword())) {
            throw new BizException(401, "Invalid username or password");
        }
        LoginUser tokenUser = new LoginUser(user.getId(), user.getUsername(), user.getRealName(), user.getRole());
        LoginResultVO result = new LoginResultVO();
        result.setToken(jwtUtil.generateToken(tokenUser));
        result.setUser(buildCurrentUserVO(user));
        return result;
    }

    public CurrentUserVO currentUser() {
        LoginUser loginUser = UserContext.get();
        SysUser user = sysUserMapper.selectById(loginUser.getUserId());
        if (user == null || !UserStatus.ACTIVE.name().equals(user.getStatus())) {
            throw new BizException(401, "Account is not available");
        }
        return buildCurrentUserVO(user);
    }

    private CurrentUserVO buildCurrentUserVO(SysUser user) {
        CurrentUserVO vo = new CurrentUserVO();
        vo.setId(user.getId());
        vo.setUsername(user.getUsername());
        vo.setRealName(user.getRealName());
        vo.setRole(user.getRole());

        StudentProfile profile = studentProfileMapper.selectOne(new LambdaQueryWrapper<StudentProfile>()
                .eq(StudentProfile::getUserId, user.getId()));
        if (profile != null) {
            vo.setStudentNo(profile.getStudentNo());
            vo.setClassId(profile.getClassId());
            vo.setMajorId(profile.getMajorId());
            ClassInfo classInfo = classInfoMapper.selectById(profile.getClassId());
            if (classInfo != null) {
                vo.setClassName(classInfo.getName());
            }
            Major major = majorMapper.selectById(profile.getMajorId());
            if (major != null) {
                vo.setMajorName(major.getName());
            }
        } else if ("REP".equals(user.getRole())) {
            ClassInfo repClass = classInfoMapper.selectOne(new LambdaQueryWrapper<ClassInfo>()
                    .eq(ClassInfo::getRepUserId, user.getId()));
            if (repClass != null) {
                vo.setClassId(repClass.getId());
                vo.setClassName(repClass.getName());
                vo.setMajorId(repClass.getMajorId());
                Major major = majorMapper.selectById(repClass.getMajorId());
                if (major != null) {
                    vo.setMajorName(major.getName());
                }
            }
        }

        if ("ADVISOR".equals(user.getRole())) {
            List<AdvisorClass> links = advisorClassMapper.selectList(new LambdaQueryWrapper<AdvisorClass>()
                    .eq(AdvisorClass::getAdvisorId, user.getId()));
            List<Long> ids = new ArrayList<>();
            List<String> names = new ArrayList<>();
            for (AdvisorClass link : links) {
                ClassInfo classInfo = classInfoMapper.selectById(link.getClassId());
                if (classInfo != null) {
                    ids.add(classInfo.getId());
                    names.add(classInfo.getName());
                }
            }
            vo.setAdvisorClassIds(ids);
            vo.setAdvisorClassNames(names);
        }
        return vo;
    }
}
