import React, { useMemo } from 'react';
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
  // 🔧 useMemo로 중복 호출 방지 및 캐싱 최적화
  const processedContent = useMemo(() => {
    if (typeof content !== 'string' || !content.trim()) {
      return { type: 'empty' };
    }

    // HTML 감지
    const isHTML = hasLimitedHTML(content);
    
    if (isHTML) {
      try {
        const sanitizedHTML = sanitizeHTML(content);
        if (sanitizedHTML && sanitizedHTML.trim()) {
          return { type: 'html', content: sanitizedHTML };
        }
      } catch (error) {
        console.error('HTML 정화 실패:', error);
      }
    }
    
    return { type: 'text', content };
  }, [content]);

  // 빈 콘텐츠
  if (processedContent.type === 'empty') {
    return null;
  }

  // HTML 렌더링
  if (processedContent.type === 'html') {
    return (
      <div
        style={{
          ...sx,
          lineHeight: '1.6',
        }}
        dangerouslySetInnerHTML={{ __html: processedContent.content }}
        {...props}
      />
    );
  }

  // 텍스트 렌더링
  return (
    <Typography variant={variant} sx={sx} {...props} style={{ whiteSpace: 'pre-wrap' }}>
      {processedContent.content}
    </Typography>
  );
};

export default SafeHTMLRenderer; 