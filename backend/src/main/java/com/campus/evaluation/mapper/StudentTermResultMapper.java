package com.campus.evaluation.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.campus.evaluation.entity.StudentTermResult;
import com.campus.evaluation.vo.RankingRowVO;
import org.apache.ibatis.annotations.Param;

import java.util.List;

public interface StudentTermResultMapper extends BaseMapper<StudentTermResult> {

    int upsertResult(StudentTermResult result);

    int updateClassRanks(@Param("termId") Long termId);

    int updateMajorRanks(@Param("termId") Long termId);

    List<RankingRowVO> selectRanking(@Param("termId") Long termId,
                                     @Param("classId") Long classId,
                                     @Param("majorId") Long majorId,
                                     @Param("classIds") List<Long> classIds);
}
