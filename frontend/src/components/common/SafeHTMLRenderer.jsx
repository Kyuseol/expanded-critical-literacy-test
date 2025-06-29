import React from 'react';
import { Typography, Box } from '@mui/material';
import { sanitizeHTML, hasLimitedHTML } from '../../utils/htmlSanitizer';

/**
 * 일반 텍스트 또는 제한된 HTML을 안전하게 렌더링하는 컴포넌트
 *
 * @param {object} props
 * @param {string} props.content - 표시할 텍스트 또는 HTML 문자열
 * @param {string} [props.variant='body1'] - Typography 컴포넌트의 variant
 * @param {object} [props.sx] - 스타일 오버라이드를 위한 sx prop
 */
const SafeHTMLRenderer = ({ content, variant = 'body1', sx, ...props }) => {
  // content가 유효한 문자열이 아니거나 비어있으면 렌더링하지 않음
  if (typeof content !== 'string' || !content.trim()) {
    console.log('🚫 SafeHTMLRenderer: 빈 콘텐츠로 인해 렌더링하지 않음');
    return null;
  }

  // 🔍 더 상세한 HTML 패턴 분석
  const hasHTMLTags = /<[a-zA-Z][a-zA-Z0-9]*[^>]*>/g.test(content);
  const hasImageTags = /<img[^>]*>/gi.test(content);
  const hasLinkTags = /<a[^>]*>/gi.test(content);
  const hasTableTags = /<table[^>]*>/gi.test(content);
  const htmlTagMatches = content.match(/<[a-zA-Z][a-zA-Z0-9]*[^>]*>/g) || [];
  
  const isHTML = hasLimitedHTML(content);
  
  // 🔍 SafeHTMLRenderer 상세 디버깅 로그
  console.log('🎨 SafeHTMLRenderer 상세 분석:', {
    content_length: content.length,
    content_preview: content.substring(0, 200) + (content.length > 200 ? '...' : ''),
    detected_as_html: isHTML,
    contains_html_tags: hasHTMLTags,
    contains_img_tags: hasImageTags,
    contains_link_tags: hasLinkTags,
    contains_table_tags: hasTableTags,
    html_tag_count: htmlTagMatches.length,
    html_tags_found: htmlTagMatches.slice(0, 5), // 최대 5개만 로깅
    variant: variant
  });

  // 강제로 HTML 감지 시도 (임시 테스트)
  const forceAsHTML = hasHTMLTags && (hasImageTags || hasLinkTags || hasTableTags);
  const shouldRenderAsHTML = isHTML || forceAsHTML;
  
  if (forceAsHTML && !isHTML) {
    console.warn('⚠️ hasLimitedHTML이 감지 못했지만 HTML 태그 발견, 강제로 HTML 렌더링 시도');
  }

  if (shouldRenderAsHTML) {
    // HTML이 포함된 경우, 정화 후 dangerouslySetInnerHTML을 사용해 렌더링
    console.log('🔧 HTML 정화 시작...');
    
    let sanitizedHTML;
    try {
      sanitizedHTML = sanitizeHTML(content);
      console.log('🧹 HTML 정화 성공:', {
        original_length: content.length,
        sanitized_length: sanitizedHTML ? sanitizedHTML.length : 0,
        original_preview: content.substring(0, 100) + (content.length > 100 ? '...' : ''),
        sanitized_preview: sanitizedHTML ? sanitizedHTML.substring(0, 100) + (sanitizedHTML.length > 100 ? '...' : '') : 'null'
      });
    } catch (sanitizeError) {
      console.error('🚨 HTML 정화 실패:', sanitizeError);
      console.log('📝 HTML 정화 실패로 순수 텍스트로 대체 렌더링');
      return (
        <Typography variant={variant} sx={sx} {...props} style={{ whiteSpace: 'pre-wrap' }}>
          {content}
        </Typography>
      );
    }
    
    // 정화된 HTML이 비어있거나 null인 경우 대체 처리
    if (!sanitizedHTML || sanitizedHTML.trim() === '') {
      console.warn('⚠️ 정화 후 HTML이 비어있음, 순수 텍스트로 대체');
      return (
        <Typography variant={variant} sx={sx} {...props} style={{ whiteSpace: 'pre-wrap' }}>
          {content}
        </Typography>
      );
    }
    
    return (
      <Box
        component="div"
        sx={{
          ...sx,
          '& p': { margin: 0 }, // p 태그의 기본 마진 제거
          lineHeight: '1.6',
        }}
        dangerouslySetInnerHTML={{ __html: sanitizedHTML }}
        {...props}
      />
    );
  } else {
    // 순수 텍스트인 경우, Typography로 렌더링
    console.log('📝 순수 텍스트로 렌더링');
    return (
      <Typography variant={variant} sx={sx} {...props} style={{ whiteSpace: 'pre-wrap' }}>
        {content}
      </Typography>
    );
  }
};

export default SafeHTMLRenderer; 