package com.campus.evaluation.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.campus.evaluation.entity.DeductionRecord;
import com.campus.evaluation.vo.DeductionVO;
import org.apache.ibatis.annotations.Param;

import java.util.List;

public interface DeductionRecordMapper extends BaseMapper<DeductionRecord> {

    List<DeductionVO> selectDeductionVOs(@Param("termId") Long termId,
                                         @Param("classIds") List<Long> classIds,
                                         @Param("studentId") Long studentId);
}
