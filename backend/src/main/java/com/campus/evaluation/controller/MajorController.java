package com.campus.evaluation.controller;

import com.campus.evaluation.common.R;
import com.campus.evaluation.common.Role;
import com.campus.evaluation.dto.MajorRequest;
import com.campus.evaluation.entity.Major;
import com.campus.evaluation.security.RequireRole;
import com.campus.evaluation.service.OrgService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/api/majors")
@RequiredArgsConstructor
public class MajorController {

    private final OrgService orgService;

    @GetMapping
    public R<List<Major>> list() {
        return R.ok(orgService.listMajors());
    }

    @PostMapping
    @RequireRole(Role.ADMIN)
    public R<Major> create(@RequestBody MajorRequest request) {
        return R.ok(orgService.createMajor(request));
    }

    @PutMapping("/{id}")
    @RequireRole(Role.ADMIN)
    public R<Major> update(@PathVariable Long id, @RequestBody MajorRequest request) {
        return R.ok(orgService.updateMajor(id, request));
    }

    @DeleteMapping("/{id}")
    @RequireRole(Role.ADMIN)
    public R<Void> delete(@PathVariable Long id) {
        orgService.deleteMajor(id);
        return R.ok();
    }
}
