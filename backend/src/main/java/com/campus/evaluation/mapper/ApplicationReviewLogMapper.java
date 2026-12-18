package com.campus.evaluation.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.campus.evaluation.entity.ApplicationReviewLog;
import com.campus.evaluation.vo.ReviewLogVO;
import org.apache.ibatis.annotations.Param;

import java.util.List;

public interface ApplicationReviewLogMapper extends BaseMapper<ApplicationReviewLog> {

    List<ReviewLogVO> selectVOsByApplicationIds(@Param("ids") List<Long> ids);
}
