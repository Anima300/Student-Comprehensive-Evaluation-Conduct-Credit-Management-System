package com.campus.evaluation.controller;

import com.campus.evaluation.common.R;
import com.campus.evaluation.common.Role;
import com.campus.evaluation.dto.TermRequest;
import com.campus.evaluation.dto.TermStatusRequest;
import com.campus.evaluation.security.RequireRole;
import com.campus.evaluation.service.TermService;
import com.campus.evaluation.vo.TermVO;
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
@RequestMapping("/api/terms")
@RequiredArgsConstructor
public class TermController {

    private final TermService termService;

    @GetMapping
    public R<List<TermVO>> list() {
        return R.ok(termService.listTerms());
    }

    @GetMapping("/{id}")
    public R<TermVO> get(@PathVariable Long id) {
        return R.ok(termService.getTerm(id));
    }

    @PostMapping
    @RequireRole(Role.ADMIN)
    public R<TermVO> create(@RequestBody TermRequest request) {
        return R.ok(termService.createTerm(request));
    }

    @PutMapping("/{id}")
    @RequireRole(Role.ADMIN)
    public R<TermVO> update(@PathVariable Long id, @RequestBody TermRequest request) {
        return R.ok(termService.updateTerm(id, request));
    }

    @DeleteMapping("/{id}")
    @RequireRole(Role.ADMIN)
    public R<Void> delete(@PathVariable Long id) {
        termService.deleteTerm(id);
        return R.ok();
    }

    @PostMapping("/{id}/status")
    @RequireRole(Role.ADMIN)
    public R<TermVO> changeStatus(@PathVariable Long id, @RequestBody TermStatusRequest request) {
        return R.ok(termService.changeStatus(id, request == null ? null : request.getStatus()));
    }
}
