package com.campus.evaluation.service;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.campus.evaluation.common.BizException;
import com.campus.evaluation.common.PageResult;
import com.campus.evaluation.common.Role;
import com.campus.evaluation.common.UserContext;
import com.campus.evaluation.common.UserStatus;
import com.campus.evaluation.dto.ClassRequest;
import com.campus.evaluation.dto.MajorRequest;
import com.campus.evaluation.dto.UserCreateRequest;
import com.campus.evaluation.dto.UserUpdateRequest;
import com.campus.evaluation.entity.AdvisorClass;
import com.campus.evaluation.entity.ClassInfo;
import com.campus.evaluation.entity.Major;
import com.campus.evaluation.entity.StudentProfile;
import com.campus.evaluation.entity.SysUser;
import com.campus.evaluation.mapper.AdvisorClassMapper;
import com.campus.evaluation.mapper.ApplicationReviewLogMapper;
import com.campus.evaluation.mapper.BaseScoreRecordMapper;
import com.campus.evaluation.mapper.BonusApplicationMapper;
import com.campus.evaluation.mapper.ClassInfoMapper;
import com.campus.evaluation.mapper.DeductionRecordMapper;
import com.campus.evaluation.mapper.MajorMapper;
import com.campus.evaluation.mapper.StudentProfileMapper;
import com.campus.evaluation.mapper.StudentTermResultMapper;
import com.campus.evaluation.mapper.SysUserMapper;
import com.campus.evaluation.vo.ClassVO;
import com.campus.evaluation.vo.StudentOptionVO;
import com.campus.evaluation.vo.UserVO;
import lombok.RequiredArgsConstructor;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

@Service
@RequiredArgsConstructor
public class OrgService {

    private final MajorMapper majorMapper;
    private final ClassInfoMapper classInfoMapper;
    private final SysUserMapper sysUserMapper;
    private final StudentProfileMapper studentProfileMapper;
    private final AdvisorClassMapper advisorClassMapper;
    private final PasswordEncoder passwordEncoder;
    private final DataScopeService dataScopeService;
    private final AuditService auditService;
    private final BonusApplicationMapper bonusApplicationMapper;
    private final BaseScoreRecordMapper baseScoreRecordMapper;
    private final DeductionRecordMapper deductionRecordMapper;
    private final StudentTermResultMapper studentTermResultMapper;
    private final ApplicationReviewLogMapper applicationReviewLogMapper;

    // ------------------------------------------------------------------
    // Majors
    // ------------------------------------------------------------------
    public List<Major> listMajors() {
        return majorMapper.selectList(new LambdaQueryWrapper<Major>().orderByAsc(Major::getName));
    }

    @Transactional
    public Major createMajor(MajorRequest request) {
        String name = required(request == null ? null : request.getName(), "Major name is required");
        String code = required(request.getCode(), "Major code is required");
        if (majorMapper.selectCount(new LambdaQueryWrapper<Major>().eq(Major::getName, name)) > 0) {
            throw new BizException(400, "A major with this name already exists");
        }
        if (majorMapper.selectCount(new LambdaQueryWrapper<Major>().eq(Major::getCode, code)) > 0) {
            throw new BizException(400, "A major with this code already exists");
        }
        Major major = new Major();
        major.setName(name);
        major.setCode(code);
        majorMapper.insert(major);
        auditService.log("major", "CREATE", major.getId(), null, major);
        return major;
    }

    @Transactional
    public Major updateMajor(Long id, MajorRequest request) {
        Major major = majorMapper.selectById(id);
        if (major == null) {
            throw new BizException(404, "Major not found");
        }
        String name = required(request == null ? null : request.getName(), "Major name is required");
        String code = required(request.getCode(), "Major code is required");
        if (majorMapper.selectCount(new LambdaQueryWrapper<Major>()
                .eq(Major::getName, name).ne(Major::getId, id)) > 0) {
            throw new BizException(400, "A major with this name already exists");
        }
        if (majorMapper.selectCount(new LambdaQueryWrapper<Major>()
                .eq(Major::getCode, code).ne(Major::getId, id)) > 0) {
            throw new BizException(400, "A major with this code already exists");
        }
        Major before = copyMajor(major);
        major.setName(name);
        major.setCode(code);
        majorMapper.updateById(major);
        auditService.log("major", "UPDATE", id, before, major);
        return majorMapper.selectById(id);
    }

    @Transactional
    public void deleteMajor(Long id) {
        Major major = majorMapper.selectById(id);
        if (major == null) {
            throw new BizException(404, "Major not found");
        }
        if (classInfoMapper.selectCount(new LambdaQueryWrapper<ClassInfo>()
                .eq(ClassInfo::getMajorId, id)) > 0) {
            throw new BizException(400, "Cannot delete a major that still has classes");
        }
        majorMapper.deleteById(id);
        auditService.log("major", "DELETE", id, major, null);
    }

    // ------------------------------------------------------------------
    // Classes
    // ------------------------------------------------------------------
    public List<ClassVO> listClasses(Long majorId) {
        List<Long> classIds = null;
        if (!Role.ADMIN.name().equals(UserContext.get().getRole())) {
            classIds = dataScopeService.visibleClassIds();
            if (classIds.isEmpty()) {
                return List.of();
            }
            if (majorId != null) {
                classIds = new ArrayList<>(classInfoMapper.selectList(new LambdaQueryWrapper<ClassInfo>()
                                .in(ClassInfo::getId, classIds).eq(ClassInfo::getMajorId, majorId))
                        .stream().map(ClassInfo::getId).toList());
                if (classIds.isEmpty()) {
                    return List.of();
                }
            }
        }
        List<ClassVO> classes = classInfoMapper.selectClassVOs(classIds);
        if (majorId != null && Role.ADMIN.name().equals(UserContext.get().getRole())) {
            classes = classes.stream().filter(c -> majorId.equals(c.getMajorId())).toList();
        }
        return classes;
    }

    @Transactional
    public ClassVO createClass(ClassRequest request) {
        String name = required(request == null ? null : request.getName(), "Class name is required");
        if (request.getMajorId() == null || majorMapper.selectById(request.getMajorId()) == null) {
            throw new BizException(400, "A valid major is required");
        }
        if (classInfoMapper.selectCount(new LambdaQueryWrapper<ClassInfo>()
                .eq(ClassInfo::getMajorId, request.getMajorId()).eq(ClassInfo::getName, name)) > 0) {
            throw new BizException(400, "A class with this name already exists in the major");
        }
        ClassInfo classInfo = new ClassInfo();
        classInfo.setName(name);
        classInfo.setMajorId(request.getMajorId());
        classInfo.setGrade(request.getGrade());
        classInfo.setRepUserId(null);
        if (request.getRepUserId() != null) {
            SysUser rep = requireRep(request.getRepUserId());
            classInfoMapper.insert(classInfo);
            assignRepresentative(rep.getId(), classInfo.getId());
        } else {
            classInfoMapper.insert(classInfo);
        }
        ClassInfo created = classInfoMapper.selectById(classInfo.getId());
        auditService.log("class", "CREATE", created.getId(), null, created);
        return classInfoMapper.selectClassVOById(created.getId());
    }

    @Transactional
    public ClassVO updateClass(Long id, ClassRequest request) {
        ClassInfo classInfo = classInfoMapper.selectById(id);
        if (classInfo == null) {
            throw new BizException(404, "Class not found");
        }
        String name = required(request == null ? null : request.getName(), "Class name is required");
        if (request.getMajorId() == null || majorMapper.selectById(request.getMajorId()) == null) {
            throw new BizException(400, "A valid major is required");
        }
        if (classInfoMapper.selectCount(new LambdaQueryWrapper<ClassInfo>()
                .eq(ClassInfo::getMajorId, request.getMajorId())
                .eq(ClassInfo::getName, name)
                .ne(ClassInfo::getId, id)) > 0) {
            throw new BizException(400, "A class with this name already exists in the major");
        }
        ClassInfo before = copyClass(classInfo);
        if (request.getRepUserId() != null) {
            requireRep(request.getRepUserId());
        }
        classInfo.setName(name);
        classInfo.setMajorId(request.getMajorId());
        classInfo.setGrade(request.getGrade());
        classInfo.setRepUserId(null);
        classInfoMapper.updateById(classInfo);
        if (request.getRepUserId() != null) {
            assignRepresentative(request.getRepUserId(), id);
        } else {
            clearRepresentative(id);
        }
        ClassInfo after = classInfoMapper.selectById(id);
        auditService.log("class", "UPDATE", id, before, after);
        return classInfoMapper.selectClassVOById(id);
    }

    /**
     * Student selector for staff pages such as deductions. The class-level data
     * scope is enforced, so an advisor only sees students of advised classes.
     */
    public List<StudentOptionVO> listStudents(Long classId) {
        if (classId == null) {
            throw new BizException(400, "classId is required");
        }
        ClassInfo classInfo = classInfoMapper.selectById(classId);
        if (classInfo == null) {
            throw new BizException(404, "Class not found");
        }
        if (!Role.ADMIN.name().equals(UserContext.get().getRole())) {
            dataScopeService.assertCanAccessClass(classId);
        }
        List<StudentProfile> profiles = studentProfileMapper.selectList(new LambdaQueryWrapper<StudentProfile>()
                .eq(StudentProfile::getClassId, classId)
                .orderByAsc(StudentProfile::getStudentNo));
        if (profiles.isEmpty()) {
            return List.of();
        }
        Map<Long, SysUser> users = new LinkedHashMap<>();
        for (SysUser user : sysUserMapper.selectBatchIds(profiles.stream().map(StudentProfile::getUserId).toList())) {
            users.put(user.getId(), user);
        }
        List<StudentOptionVO> result = new ArrayList<>();
        for (StudentProfile profile : profiles) {
            StudentOptionVO vo = new StudentOptionVO();
            vo.setUserId(profile.getUserId());
            vo.setStudentNo(profile.getStudentNo());
            SysUser user = users.get(profile.getUserId());
            vo.setStudentName(user == null ? "" : user.getRealName());
            vo.setClassId(classId);
            vo.setClassName(classInfo.getName());
            result.add(vo);
        }
        return result;
    }

    @Transactional
    public void deleteClass(Long id) {
        ClassInfo classInfo = classInfoMapper.selectById(id);
        if (classInfo == null) {
            throw new BizException(404, "Class not found");
        }
        if (studentProfileMapper.selectCount(new LambdaQueryWrapper<StudentProfile>()
                .eq(StudentProfile::getClassId, id)) > 0) {
            throw new BizException(400, "Cannot delete a class that still has students");
        }
        if (studentTermResultMapper.selectCount(new LambdaQueryWrapper<com.campus.evaluation.entity.StudentTermResult>()
                .eq(com.campus.evaluation.entity.StudentTermResult::getClassId, id)) > 0) {
            throw new BizException(400, "Cannot delete a class that has calculated results");
        }
        advisorClassMapper.delete(new LambdaQueryWrapper<AdvisorClass>().eq(AdvisorClass::getClassId, id));
        classInfoMapper.deleteById(id);
        auditService.log("class", "DELETE", id, classInfo, null);
    }

    // ------------------------------------------------------------------
    // Users
    // ------------------------------------------------------------------
    public PageResult<UserVO> listUsers(long page, long size, String keyword, String role,
                                        String status, Long classId) {
        long current = Math.max(1, page);
        long pageSize = Math.min(200, Math.max(1, size));
        if (role != null && !role.isBlank()) {
            try {
                Role.valueOf(role.trim());
            } catch (IllegalArgumentException ex) {
                throw new BizException(400, "Unknown role: " + role);
            }
        }
        Page<UserVO> result = (Page<UserVO>) sysUserMapper.selectUserPage(
                new Page<>(current, pageSize), blankToNull(keyword), blankToNull(role),
                blankToNull(status), classId);
        enrichAdvisorClasses(result.getRecords());
        return PageResult.of(result);
    }

    public UserVO getUser(Long id) {
        UserVO user = sysUserMapper.selectUserVOById(id);
        if (user == null) {
            throw new BizException(404, "User not found");
        }
        enrichAdvisorClasses(List.of(user));
        return user;
    }

    @Transactional
    public UserVO createUser(UserCreateRequest request) {
        if (request == null) {
            throw new BizException(400, "Request body is required");
        }
        String username = required(request.getUsername(), "Username is required");
        String realName = required(request.getRealName(), "Real name is required");
        Role role = parseRole(request.getRole());
        UserStatus status = parseStatus(request.getStatus(), UserStatus.ACTIVE);
        if (sysUserMapper.selectCount(new LambdaQueryWrapper<SysUser>()
                .eq(SysUser::getUsername, username)) > 0) {
            throw new BizException(400, "Username already exists");
        }
        String rawPassword = request.getPassword() == null || request.getPassword().isBlank()
                ? "123456" : request.getPassword();

        SysUser user = new SysUser();
        user.setUsername(username);
        user.setPassword(passwordEncoder.encode(rawPassword));
        user.setRealName(realName);
        user.setRole(role.name());
        user.setStatus(status.name());
        sysUserMapper.insert(user);

        applyRoleAssignments(user, role, request.getClassId(), request.getStudentNo(),
                request.getEnrollmentYear(), request.getAdvisorClassIds(), false);
        UserVO vo = getUser(user.getId());
        auditService.log("user", "CREATE", user.getId(), null, auditView(user));
        return vo;
    }

    @Transactional
    public UserVO updateUser(Long id, UserUpdateRequest request) {
        if (request == null) {
            throw new BizException(400, "Request body is required");
        }
        SysUser user = sysUserMapper.selectById(id);
        if (user == null) {
            throw new BizException(404, "User not found");
        }
        Map<String, Object> before = auditView(user);
        Role oldRole = parseRole(user.getRole());
        Role newRole = request.getRole() == null || request.getRole().isBlank()
                ? oldRole : parseRole(request.getRole());
        UserStatus newStatus = request.getStatus() == null || request.getStatus().isBlank()
                ? UserStatus.valueOf(user.getStatus()) : parseStatus(request.getStatus(), UserStatus.ACTIVE);

        if (newStatus == UserStatus.DISABLED && id.equals(UserContext.get().getUserId())) {
            throw new BizException(400, "You cannot disable your own account");
        }
        if (newRole != oldRole) {
            ensureNoEvaluationRecords(id);
        }

        if (request.getRealName() != null && !request.getRealName().isBlank()) {
            user.setRealName(request.getRealName().trim());
        }
        if (request.getPassword() != null && !request.getPassword().isBlank()) {
            user.setPassword(passwordEncoder.encode(request.getPassword()));
        }
        user.setStatus(newStatus.name());
        user.setRole(newRole.name());
        sysUserMapper.updateById(user);

        if (newRole != oldRole) {
            clearOldRoleAssignments(id, oldRole);
            // A role change must carry enough data for the new role.
            if (newRole == Role.STUDENT) {
                if (request.getStudentNo() == null || request.getClassId() == null) {
                    throw new BizException(400, "Student number and class are required for the STUDENT role");
                }
            } else if (newRole == Role.REP) {
                if (request.getClassId() == null) {
                    throw new BizException(400, "A class is required for the REP role");
                }
            }
        }
        applyRoleAssignments(user, newRole, request.getClassId(), request.getStudentNo(),
                request.getEnrollmentYear(), request.getAdvisorClassIds(), true);

        UserVO vo = getUser(id);
        auditService.log("user", "UPDATE", id, before, auditView(sysUserMapper.selectById(id)));
        return vo;
    }

    @Transactional
    public void deleteUser(Long id) {
        SysUser user = sysUserMapper.selectById(id);
        if (user == null) {
            throw new BizException(404, "User not found");
        }
        if (id.equals(UserContext.get().getUserId())) {
            throw new BizException(400, "You cannot delete your own account");
        }
        ensureNoEvaluationRecords(id);
        if (deductionRecordMapper.selectCount(new LambdaQueryWrapper<com.campus.evaluation.entity.DeductionRecord>()
                .eq(com.campus.evaluation.entity.DeductionRecord::getRecordedBy, id)) > 0) {
            throw new BizException(400, "This account recorded deductions and cannot be deleted; disable it instead");
        }
        Map<String, Object> before = auditView(user);
        studentProfileMapper.delete(new LambdaQueryWrapper<StudentProfile>().eq(StudentProfile::getUserId, id));
        advisorClassMapper.delete(new LambdaQueryWrapper<AdvisorClass>().eq(AdvisorClass::getAdvisorId, id));
        clearAllRepresentativeLinks(id);
        sysUserMapper.deleteById(id);
        auditService.log("user", "DELETE", id, before, null);
    }

    private void applyRoleAssignments(SysUser user, Role role, Long classId, String studentNo,
                                      Integer enrollmentYear, List<Long> advisorClassIds, boolean update) {
        if (role == Role.STUDENT) {
            StudentProfile profile = studentProfileMapper.selectOne(new LambdaQueryWrapper<StudentProfile>()
                    .eq(StudentProfile::getUserId, user.getId()));
            Long effectiveClassId = classId != null ? classId : profile == null ? null : profile.getClassId();
            String effectiveStudentNo = studentNo != null && !studentNo.isBlank()
                    ? studentNo.trim() : profile == null ? null : profile.getStudentNo();
            if (effectiveClassId == null) {
                throw new BizException(400, "Class is required for a student");
            }
            if (effectiveStudentNo == null || effectiveStudentNo.isBlank()) {
                throw new BizException(400, "Student number is required for a student");
            }
            ClassInfo classInfo = classInfoMapper.selectById(effectiveClassId);
            if (classInfo == null) {
                throw new BizException(400, "Class not found");
            }
            if (studentProfileMapper.selectCount(new LambdaQueryWrapper<StudentProfile>()
                    .eq(StudentProfile::getStudentNo, effectiveStudentNo)
                    .ne(StudentProfile::getUserId, user.getId())) > 0) {
                throw new BizException(400, "Student number already exists");
            }
            if (profile == null) {
                profile = new StudentProfile();
                profile.setUserId(user.getId());
            }
            profile.setStudentNo(effectiveStudentNo);
            profile.setClassId(effectiveClassId);
            profile.setMajorId(classInfo.getMajorId());
            profile.setEnrollmentYear(enrollmentYear != null ? enrollmentYear : profile.getEnrollmentYear());
            if (profile.getId() == null) {
                studentProfileMapper.insert(profile);
            } else {
                studentProfileMapper.updateById(profile);
            }
            // A student cannot keep advisor/rep links.
            advisorClassMapper.delete(new LambdaQueryWrapper<AdvisorClass>()
                    .eq(AdvisorClass::getAdvisorId, user.getId()));
            clearAllRepresentativeLinks(user.getId());
        } else if (role == Role.REP) {
            ClassInfo existingRepClass = classInfoMapper.selectOne(new LambdaQueryWrapper<ClassInfo>()
                    .eq(ClassInfo::getRepUserId, user.getId()));
            Long effectiveClassId = classId != null ? classId : existingRepClass == null ? null : existingRepClass.getId();
            if (effectiveClassId == null) {
                throw new BizException(400, "Class is required for a class representative");
            }
            assignRepresentative(user.getId(), effectiveClassId);
        } else if (role == Role.ADVISOR) {
            List<Long> effective = advisorClassIds;
            if (effective == null) {
                effective = advisorClassMapper.selectList(new LambdaQueryWrapper<AdvisorClass>()
                                .eq(AdvisorClass::getAdvisorId, user.getId()))
                        .stream().map(AdvisorClass::getClassId).toList();
            }
            replaceAdvisorClasses(user.getId(), effective);
        } else {
            // ADMIN has no org links.
            advisorClassMapper.delete(new LambdaQueryWrapper<AdvisorClass>()
                    .eq(AdvisorClass::getAdvisorId, user.getId()));
            clearAllRepresentativeLinks(user.getId());
        }
    }

    private void clearOldRoleAssignments(Long userId, Role oldRole) {
        if (oldRole == Role.STUDENT) {
            studentProfileMapper.delete(new LambdaQueryWrapper<StudentProfile>().eq(StudentProfile::getUserId, userId));
        } else if (oldRole == Role.REP) {
            clearAllRepresentativeLinks(userId);
        } else if (oldRole == Role.ADVISOR) {
            advisorClassMapper.delete(new LambdaQueryWrapper<AdvisorClass>().eq(AdvisorClass::getAdvisorId, userId));
        }
    }

    private void ensureNoEvaluationRecords(Long userId) {
        boolean hasData = bonusApplicationMapper.selectCount(new LambdaQueryWrapper<com.campus.evaluation.entity.BonusApplication>()
                .eq(com.campus.evaluation.entity.BonusApplication::getStudentId, userId)) > 0
                || baseScoreRecordMapper.selectCount(new LambdaQueryWrapper<com.campus.evaluation.entity.BaseScoreRecord>()
                .eq(com.campus.evaluation.entity.BaseScoreRecord::getStudentId, userId)) > 0
                || deductionRecordMapper.selectCount(new LambdaQueryWrapper<com.campus.evaluation.entity.DeductionRecord>()
                .eq(com.campus.evaluation.entity.DeductionRecord::getStudentId, userId)) > 0
                || studentTermResultMapper.selectCount(new LambdaQueryWrapper<com.campus.evaluation.entity.StudentTermResult>()
                .eq(com.campus.evaluation.entity.StudentTermResult::getStudentId, userId)) > 0
                || applicationReviewLogMapper.selectCount(new LambdaQueryWrapper<com.campus.evaluation.entity.ApplicationReviewLog>()
                .eq(com.campus.evaluation.entity.ApplicationReviewLog::getReviewerId, userId)) > 0;
        if (hasData) {
            throw new BizException(400, "This account already has evaluation records; its role cannot be changed or it cannot be deleted. Disable it instead.");
        }
    }

    private void assignRepresentative(Long userId, Long classId) {
        ClassInfo target = classInfoMapper.selectById(classId);
        if (target == null) {
            throw new BizException(400, "Class not found");
        }
        clearAllRepresentativeLinks(userId);
        // A class has exactly one representative. Overwriting the target class's
        // rep also releases any previous representative of that class.
        ClassInfo current = classInfoMapper.selectById(classId);
        current.setRepUserId(userId);
        classInfoMapper.updateById(current);
    }

    private void clearRepresentative(Long classId) {
        ClassInfo classInfo = classInfoMapper.selectById(classId);
        if (classInfo != null && classInfo.getRepUserId() != null) {
            classInfo.setRepUserId(null);
            classInfoMapper.updateById(classInfo);
        }
    }

    private void clearAllRepresentativeLinks(Long userId) {
        List<ClassInfo> classes = classInfoMapper.selectList(new LambdaQueryWrapper<ClassInfo>()
                .eq(ClassInfo::getRepUserId, userId));
        for (ClassInfo classInfo : classes) {
            classInfo.setRepUserId(null);
            classInfoMapper.updateById(classInfo);
        }
    }

    private void replaceAdvisorClasses(Long advisorId, List<Long> classIds) {
        Set<Long> unique = new LinkedHashSet<>(classIds == null ? List.of() : classIds);
        for (Long classId : unique) {
            if (classId == null || classInfoMapper.selectById(classId) == null) {
                throw new BizException(400, "Class not found: " + classId);
            }
        }
        advisorClassMapper.delete(new LambdaQueryWrapper<AdvisorClass>().eq(AdvisorClass::getAdvisorId, advisorId));
        for (Long classId : unique) {
            AdvisorClass link = new AdvisorClass();
            link.setAdvisorId(advisorId);
            link.setClassId(classId);
            advisorClassMapper.insert(link);
        }
    }

    private SysUser requireRep(Long userId) {
        SysUser rep = sysUserMapper.selectById(userId);
        if (rep == null) {
            throw new BizException(400, "Representative not found");
        }
        if (!Role.REP.name().equals(rep.getRole())) {
            throw new BizException(400, "The selected user is not a class representative");
        }
        return rep;
    }

    private void enrichAdvisorClasses(List<UserVO> users) {
        if (users == null || users.isEmpty()) {
            return;
        }
        List<Long> advisorIds = users.stream().filter(u -> Role.ADVISOR.name().equals(u.getRole()))
                .map(UserVO::getId).toList();
        if (advisorIds.isEmpty()) {
            return;
        }
        Map<Long, List<Long>> links = new LinkedHashMap<>();
        for (AdvisorClass link : advisorClassMapper.selectList(new LambdaQueryWrapper<AdvisorClass>()
                .in(AdvisorClass::getAdvisorId, advisorIds))) {
            links.computeIfAbsent(link.getAdvisorId(), k -> new ArrayList<>()).add(link.getClassId());
        }
        Set<Long> classIds = new LinkedHashSet<>();
        links.values().forEach(classIds::addAll);
        Map<Long, String> names = new LinkedHashMap<>();
        if (!classIds.isEmpty()) {
            for (ClassInfo classInfo : classInfoMapper.selectBatchIds(classIds)) {
                names.put(classInfo.getId(), classInfo.getName());
            }
        }
        for (UserVO user : users) {
            if (!Role.ADVISOR.name().equals(user.getRole())) {
                continue;
            }
            List<Long> ids = links.getOrDefault(user.getId(), List.of());
            user.setAdvisorClassIds(ids);
            user.setAdvisorClassNames(ids.stream().map(names::get).filter(java.util.Objects::nonNull).toList());
        }
    }

    private Map<String, Object> auditView(SysUser user) {
        Map<String, Object> view = new LinkedHashMap<>();
        view.put("id", user.getId());
        view.put("username", user.getUsername());
        view.put("realName", user.getRealName());
        view.put("role", user.getRole());
        view.put("status", user.getStatus());
        return view;
    }

    private Major copyMajor(Major major) {
        Major copy = new Major();
        copy.setId(major.getId());
        copy.setName(major.getName());
        copy.setCode(major.getCode());
        copy.setCreatedAt(major.getCreatedAt());
        copy.setUpdatedAt(major.getUpdatedAt());
        return copy;
    }

    private ClassInfo copyClass(ClassInfo classInfo) {
        ClassInfo copy = new ClassInfo();
        copy.setId(classInfo.getId());
        copy.setName(classInfo.getName());
        copy.setMajorId(classInfo.getMajorId());
        copy.setGrade(classInfo.getGrade());
        copy.setRepUserId(classInfo.getRepUserId());
        copy.setCreatedAt(classInfo.getCreatedAt());
        copy.setUpdatedAt(classInfo.getUpdatedAt());
        return copy;
    }

    private String required(String value, String message) {
        if (value == null || value.isBlank()) {
            throw new BizException(400, message);
        }
        return value.trim();
    }

    private String blankToNull(String value) {
        return value == null || value.isBlank() ? null : value.trim();
    }

    private Role parseRole(String value) {
        if (value == null || value.isBlank()) {
            throw new BizException(400, "Role is required");
        }
        try {
            return Role.valueOf(value.trim());
        } catch (IllegalArgumentException ex) {
            throw new BizException(400, "Unknown role: " + value);
        }
    }

    private UserStatus parseStatus(String value, UserStatus defaultValue) {
        if (value == null || value.isBlank()) {
            return defaultValue;
        }
        try {
            return UserStatus.valueOf(value.trim());
        } catch (IllegalArgumentException ex) {
            throw new BizException(400, "Unknown user status: " + value);
        }
    }
}
