package com.campus.evaluation.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.campus.evaluation.entity.ScoringRule;
import com.campus.evaluation.vo.RuleVO;
import org.apache.ibatis.annotations.Param;

import java.util.List;

public interface ScoringRuleMapper extends BaseMapper<ScoringRule> {

    List<RuleVO> selectRuleVOs(@Param("categoryId") Long categoryId,
                               @Param("type") String type,
                               @Param("status") String status);

    RuleVO selectRuleVOById(@Param("id") Long id);
}
