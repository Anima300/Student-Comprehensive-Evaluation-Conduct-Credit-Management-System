package com.campus.evaluation.controller;

import com.campus.evaluation.common.R;
import com.campus.evaluation.common.Role;
import com.campus.evaluation.dto.CategoryRequest;
import com.campus.evaluation.entity.EvaluationCategory;
import com.campus.evaluation.security.RequireRole;
import com.campus.evaluation.service.CategoryService;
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
@RequestMapping("/api/categories")
@RequiredArgsConstructor
public class CategoryController {

    private final CategoryService categoryService;

    @GetMapping
    public R<List<EvaluationCategory>> list(@RequestParam(required = false) String type) {
        return R.ok(categoryService.listCategories(type));
    }

    @PostMapping
    @RequireRole(Role.ADMIN)
    public R<EvaluationCategory> create(@RequestBody CategoryRequest request) {
        return R.ok(categoryService.createCategory(request));
    }

    @PutMapping("/{id}")
    @RequireRole(Role.ADMIN)
    public R<EvaluationCategory> update(@PathVariable Long id, @RequestBody CategoryRequest request) {
        return R.ok(categoryService.updateCategory(id, request));
    }

    @DeleteMapping("/{id}")
    @RequireRole(Role.ADMIN)
    public R<Void> delete(@PathVariable Long id) {
        categoryService.deleteCategory(id);
        return R.ok();
    }
}
