package com.campus.evaluation.controller;

import com.campus.evaluation.common.PageResult;
import com.campus.evaluation.common.R;
import com.campus.evaluation.common.Role;
import com.campus.evaluation.dto.UserCreateRequest;
import com.campus.evaluation.dto.UserUpdateRequest;
import com.campus.evaluation.security.RequireRole;
import com.campus.evaluation.service.OrgService;
import com.campus.evaluation.vo.UserVO;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/users")
@RequiredArgsConstructor
@RequireRole(Role.ADMIN)
public class UserController {

    private final OrgService orgService;

    @GetMapping
    public R<PageResult<UserVO>> list(@RequestParam(defaultValue = "1") long page,
                                      @RequestParam(defaultValue = "10") long size,
                                      @RequestParam(required = false) String keyword,
                                      @RequestParam(required = false) String role,
                                      @RequestParam(required = false) String status,
                                      @RequestParam(required = false) Long classId) {
        return R.ok(orgService.listUsers(page, size, keyword, role, status, classId));
    }

    @GetMapping("/{id}")
    public R<UserVO> get(@PathVariable Long id) {
        return R.ok(orgService.getUser(id));
    }

    @PostMapping
    public R<UserVO> create(@RequestBody UserCreateRequest request) {
        return R.ok(orgService.createUser(request));
    }

    @PutMapping("/{id}")
    public R<UserVO> update(@PathVariable Long id, @RequestBody UserUpdateRequest request) {
        return R.ok(orgService.updateUser(id, request));
    }

    @DeleteMapping("/{id}")
    public R<Void> delete(@PathVariable Long id) {
        orgService.deleteUser(id);
        return R.ok();
    }
}
