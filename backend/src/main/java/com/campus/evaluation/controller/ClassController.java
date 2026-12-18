package com.campus.evaluation.controller;

import com.campus.evaluation.common.R;
import com.campus.evaluation.common.Role;
import com.campus.evaluation.dto.ClassRequest;
import com.campus.evaluation.security.RequireRole;
import com.campus.evaluation.service.OrgService;
import com.campus.evaluation.vo.ClassVO;
import com.campus.evaluation.vo.StudentOptionVO;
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

import java.util.List;

@RestController
@RequestMapping("/api/classes")
@RequiredArgsConstructor
public class ClassController {

    private final OrgService orgService;

    @GetMapping
    public R<List<ClassVO>> list(@RequestParam(required = false) Long majorId) {
        return R.ok(orgService.listClasses(majorId));
    }

    @GetMapping("/{id}/students")
    @RequireRole({Role.ADMIN, Role.ADVISOR, Role.REP})
    public R<List<StudentOptionVO>> students(@PathVariable Long id) {
        return R.ok(orgService.listStudents(id));
    }

    @PostMapping
    @RequireRole(Role.ADMIN)
    public R<ClassVO> create(@RequestBody ClassRequest request) {
        return R.ok(orgService.createClass(request));
    }

    @PutMapping("/{id}")
    @RequireRole(Role.ADMIN)
    public R<ClassVO> update(@PathVariable Long id, @RequestBody ClassRequest request) {
        return R.ok(orgService.updateClass(id, request));
    }

    @DeleteMapping("/{id}")
    @RequireRole(Role.ADMIN)
    public R<Void> delete(@PathVariable Long id) {
        orgService.deleteClass(id);
        return R.ok();
    }
}
