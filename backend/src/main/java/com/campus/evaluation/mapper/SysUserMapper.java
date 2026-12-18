package com.campus.evaluation.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.baomidou.mybatisplus.core.metadata.IPage;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.campus.evaluation.entity.SysUser;
import com.campus.evaluation.vo.UserVO;
import org.apache.ibatis.annotations.Param;

public interface SysUserMapper extends BaseMapper<SysUser> {

    IPage<UserVO> selectUserPage(Page<UserVO> page,
                                 @Param("keyword") String keyword,
                                 @Param("role") String role,
                                 @Param("status") String status,
                                 @Param("classId") Long classId);

    UserVO selectUserVOById(@Param("id") Long id);
}
