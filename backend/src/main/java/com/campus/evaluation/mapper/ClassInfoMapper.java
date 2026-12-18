package com.campus.evaluation.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.campus.evaluation.entity.ClassInfo;
import com.campus.evaluation.vo.ClassVO;
import org.apache.ibatis.annotations.Param;

import java.util.List;

public interface ClassInfoMapper extends BaseMapper<ClassInfo> {

    List<ClassVO> selectClassVOs(@Param("classIds") List<Long> classIds);

    ClassVO selectClassVOById(@Param("id") Long id);
}
