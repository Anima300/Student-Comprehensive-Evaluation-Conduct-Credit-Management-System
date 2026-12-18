package com.campus.evaluation.controller;

import com.campus.evaluation.common.R;
import com.campus.evaluation.common.Role;
import com.campus.evaluation.security.RequireRole;
import com.campus.evaluation.service.ResultService;
import com.campus.evaluation.vo.RankingRowVO;
import com.campus.evaluation.vo.ResultVO;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/api/results")
@RequiredArgsConstructor
public class ResultController {

    private final ResultService resultService;

    @PostMapping("/calculate")
    @RequireRole(Role.ADMIN)
    public R<Void> calculate(@RequestParam Long termId) {
        resultService.calculate(termId);
        return R.ok();
    }

    @GetMapping("/ranking")
    public R<List<RankingRowVO>> ranking(@RequestParam Long termId,
                                         @RequestParam(required = false) Long classId,
                                         @RequestParam(required = false) Long majorId) {
        return R.ok(resultService.ranking(termId, classId, majorId));
    }

    @GetMapping("/me")
    @RequireRole(Role.STUDENT)
    public R<ResultVO> me(@RequestParam(required = false) Long termId) {
        return R.ok(resultService.me(termId));
    }

    @GetMapping("/{studentId}")
    public R<ResultVO> byStudent(@PathVariable Long studentId,
                                 @RequestParam(required = false) Long termId) {
        return R.ok(resultService.byStudent(studentId, termId));
    }
}
