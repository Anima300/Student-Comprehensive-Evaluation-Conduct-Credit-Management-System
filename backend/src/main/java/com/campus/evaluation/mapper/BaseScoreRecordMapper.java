package com.campus.evaluation.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.campus.evaluation.entity.BaseScoreRecord;
import org.apache.ibatis.annotations.Param;

import java.math.BigDecimal;

public interface BaseScoreRecordMapper extends BaseMapper<BaseScoreRecord> {

    int upsert(@Param("studentId") Long studentId,
               @Param("termId") Long termId,
               @Param("categoryId") Long categoryId,
               @Param("score") BigDecimal score);
}
