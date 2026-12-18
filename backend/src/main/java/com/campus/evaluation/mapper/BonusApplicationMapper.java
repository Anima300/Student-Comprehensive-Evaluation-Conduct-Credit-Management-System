package com.campus.evaluation.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.baomidou.mybatisplus.core.metadata.IPage;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.campus.evaluation.entity.BonusApplication;
import com.campus.evaluation.vo.ApplicationVO;
import com.campus.evaluation.vo.ReviewStatsVO;
import org.apache.ibatis.annotations.Param;

import java.math.BigDecimal;
import java.util.List;

public interface BonusApplicationMapper extends BaseMapper<BonusApplication> {

    IPage<ApplicationVO> selectMyApplications(Page<ApplicationVO> page,
                                              @Param("studentId") Long studentId,
                                              @Param("termId") Long termId,
                                              @Param("status") String status,
                                              @Param("keyword") String keyword);

    IPage<ApplicationVO> selectReviewQueue(Page<ApplicationVO> page,
                                           @Param("tier") int tier,
                                           @Param("status") String status,
                                           @Param("keyword") String keyword,
                                           @Param("termId") Long termId,
                                           @Param("classIds") List<Long> classIds);

    ApplicationVO selectApplicationVOById(@Param("id") Long id);

    int updateForReview(@Param("id") Long id,
                        @Param("version") Integer version,
                        @Param("expectedStatus") String expectedStatus,
                        @Param("newStatus") String newStatus,
                        @Param("currentTier") Integer currentTier,
                        @Param("awardedPoints") BigDecimal awardedPoints);

    int updateForResubmit(@Param("id") Long id,
                          @Param("version") Integer version,
                          @Param("reason") String reason,
                          @Param("attachmentUrl") String attachmentUrl,
                          @Param("attachmentName") String attachmentName,
                          @Param("attachmentSize") Long attachmentSize,
                          @Param("attachmentType") String attachmentType);

    ReviewStatsVO selectReviewStats(@Param("termId") Long termId, @Param("classIds") List<Long> classIds);
}
