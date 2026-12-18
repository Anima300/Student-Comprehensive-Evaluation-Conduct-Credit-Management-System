package com.campus.evaluation.controller;

import com.campus.evaluation.common.R;
import com.campus.evaluation.common.Role;
import com.campus.evaluation.security.RequireRole;
import com.campus.evaluation.service.StatsService;
import com.campus.evaluation.vo.StatsOverviewVO;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/stats")
@RequiredArgsConstructor
@RequireRole({Role.ADMIN, Role.ADVISOR, Role.REP})
public class StatsController {

    private final StatsService statsService;

    @GetMapping("/overview")
    public R<StatsOverviewVO> overview(@RequestParam(required = false) Long termId) {
        return R.ok(statsService.overview(termId));
    }
}
