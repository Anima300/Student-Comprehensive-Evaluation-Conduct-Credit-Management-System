package com.campus.evaluation.controller;

import com.campus.evaluation.common.PageResult;
import com.campus.evaluation.common.R;
import com.campus.evaluation.common.Role;
import com.campus.evaluation.dto.BatchApproveRequest;
import com.campus.evaluation.dto.ReviewActionRequest;
import com.campus.evaluation.dto.ReviewApproveRequest;
import com.campus.evaluation.security.RequireRole;
import com.campus.evaluation.service.ReviewService;
import com.campus.evaluation.vo.ApplicationVO;
import com.campus.evaluation.vo.ReviewStatsVO;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/api/reviews")
@RequiredArgsConstructor
@RequireRole({Role.REP, Role.ADVISOR, Role.ADMIN})
public class ReviewController {

    private final ReviewService reviewService;

    @GetMapping("/queue")
    public R<PageResult<ApplicationVO>> queue(@RequestParam(defaultValue = "1") int tier,
                                              @RequestParam(required = false) String status,
                                              @RequestParam(required = false) String keyword,
                                              @RequestParam(required = false) Long termId,
                                              @RequestParam(defaultValue = "1") long page,
                                              @RequestParam(defaultValue = "10") long size) {
        return R.ok(reviewService.queue(tier, status, keyword, termId, page, size));
    }

    @GetMapping("/stats")
    public R<ReviewStatsVO> stats(@RequestParam(required = false) Long termId) {
        return R.ok(reviewService.stats(termId));
    }

    @PostMapping("/{id}/approve")
    public R<ApplicationVO> approve(@PathVariable Long id,
                                    @RequestBody(required = false) ReviewApproveRequest request) {
        return R.ok(reviewService.approve(id, request));
    }

    @PostMapping("/{id}/reject")
    public R<ApplicationVO> reject(@PathVariable Long id,
                                   @RequestBody(required = false) ReviewActionRequest request) {
        return R.ok(reviewService.reject(id, request));
    }

    @PostMapping("/{id}/return")
    public R<ApplicationVO> returnApplication(@PathVariable Long id,
                                              @RequestBody(required = false) ReviewActionRequest request) {
        return R.ok(reviewService.returnApplication(id, request));
    }

    @PostMapping("/batch-approve")
    public R<List<ApplicationVO>> batchApprove(@RequestBody BatchApproveRequest request) {
        return R.ok(reviewService.batchApprove(request));
    }
}
