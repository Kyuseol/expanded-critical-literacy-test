/**
 * 극도로 제한적인 HTML 정화 함수
 * 오직 이미지와 표 태그만 허용
 */

// 허용된 태그와 속성 (화이트리스트)
const ALLOWED_TAGS = {
  // 텍스트 강조
  'b': [],
  'strong': [],
  'i': [],
  'em': [],
  'u': [],
  's': [],
  'mark': ['style'],
  'span': ['style'],
  
  // 코드 및 인용
  'code': [],
  'pre': [],
  'blockquote': ['cite'],
  
  // 제목
  'h1': ['style'], 'h2': ['style'], 'h3': ['style'],
  'h4': ['style'], 'h5': ['style'], 'h6': ['style'],
  
  // 목록
  'ul': [],
  'ol': ['start'],
  'li': [],
  
  // 이미지 태그
  'img': ['src', 'alt', 'width', 'height', 'style'],
  // 표 관련 태그
  'table': ['style', 'border', 'cellpadding', 'cellspacing'],
  'thead': [],
  'tbody': [],
  'tr': [],
  'th': ['style', 'colspan', 'rowspan'],
  'td': ['style', 'colspan', 'rowspan'],
  // 기본 포맷팅 (기존 상첨자 호환)
  'sup': [],
  'sub': [],
  'br': [],
  'p': ['style'],
  'div': ['style']
};

// 허용된 CSS 속성 (확장된 색깔 및 텍스트 스타일링)
const ALLOWED_CSS_PROPERTIES = [
  'width', 'height', 'max-width', 'max-height',
  'text-align', 'border', 'border-collapse',
  'padding', 'margin', 'font-size', 'font-weight',
  
  // 색깔 관련 속성들
  'color',
  'background-color',
  'border-color',
  'text-decoration-color',
  
  // 텍스트 스타일링
  'text-decoration',
  'text-decoration-line',
  'text-decoration-style',
  'font-style',
  'font-variant',
  'letter-spacing',
  'line-height',
  
  // 투명도 및 그림자
  'opacity',
  'text-shadow',
  
  // 추가 유용한 속성들
  'white-space',
  'word-spacing',
  'vertical-align'
];

// 위험한 URL 프로토콜 차단
const SAFE_URL_PROTOCOLS = ['http:', 'https:', 'data:'];

// 위험한 이벤트 핸들러 목록
const EVENT_HANDLERS = [
  'onclick', 'onload', 'onerror', 'onmouseover', 'onmouseout', 'onmousedown', 'onmouseup',
  'onfocus', 'onblur', 'onchange', 'onsubmit', 'onreset', 'onselect', 'onkeydown', 'onkeyup',
  'onkeypress', 'ondragstart', 'ondrop', 'ondragover', 'ondragenter', 'ondragleave'
];

/**
 * 완전한 HTML 문서에서 body 내용만 추출
 */
const extractBodyContent = (htmlString) => {
  if (!htmlString || typeof htmlString !== 'string') {
    return '';
  }
  
  try {
    // 🔍 완전한 HTML 문서 패턴 검사
    const doctypePattern = /<!DOCTYPE\s+html[^>]*>/i;
    const htmlTagPattern = /<html[^>]*>/i;
    const headPattern = /<head[^>]*>[\s\S]*?<\/head>/i;
    
    let cleanedContent = htmlString;
    
    // 1. DOCTYPE 선언 제거
    if (doctypePattern.test(cleanedContent)) {
      cleanedContent = cleanedContent.replace(doctypePattern, '');
      console.log('🔧 DOCTYPE 선언 제거됨');
    }
    
    // 2. <html> 태그 제거
    if (htmlTagPattern.test(cleanedContent)) {
      cleanedContent = cleanedContent.replace(/<html[^>]*>/i, '');
      cleanedContent = cleanedContent.replace(/<\/html>/i, '');
      console.log('🔧 HTML 태그 제거됨');
    }
    
    // 3. <head> 섹션 전체 제거
    if (headPattern.test(cleanedContent)) {
      cleanedContent = cleanedContent.replace(headPattern, '');
      console.log('🔧 HEAD 섹션 제거됨');
    }
    
    // 4. <body> 태그만 제거하고 내용 유지
    const bodyStartPattern = /<body[^>]*>/i;
    const bodyEndPattern = /<\/body>/i;
    
    if (bodyStartPattern.test(cleanedContent)) {
      cleanedContent = cleanedContent.replace(bodyStartPattern, '');
      console.log('🔧 BODY 시작 태그 제거됨');
    }
    
    if (bodyEndPattern.test(cleanedContent)) {
      cleanedContent = cleanedContent.replace(bodyEndPattern, '');
      console.log('🔧 BODY 종료 태그 제거됨');
    }
    
    // 5. 앞뒤 공백 정리
    cleanedContent = cleanedContent.trim();
    
    console.log(`🎯 HTML body 내용 추출 완료: "${cleanedContent.substring(0, 100)}..."`);
    return cleanedContent;
    
  } catch (error) {
    console.warn('🚫 HTML body 추출 실패, 원본 반환:', error);
    return htmlString;
  }
};

/**
 * HTML 콘텐츠를 안전하게 정화하는 함수
 */
export const sanitizeHTML = (html) => {
  if (!html || typeof html !== 'string') {
    return '';
  }

  try {
    // DOMParser를 사용하여 HTML 파싱
    const parser = new DOMParser();
    
    // 🔧 단순한 div 래핑
    const wrappedHTML = `<div>${html}</div>`;
    const doc = parser.parseFromString(wrappedHTML, 'text/html');

    const bodyContent = doc.body;
    if (bodyContent) {
      // 안전하지 않은 요소들 제거
      walkNodes(bodyContent);
      return bodyContent.innerHTML;
    }

    return html;
    
  } catch (error) {
    console.error('HTML 정화 중 오류:', error);
    return html; // 원본 반환
  }
};

/**
 * DOM 노드를 순회하며 안전하지 않은 요소 제거
 */
const walkNodes = (node) => {
  if (!node) return;
  
  // 텍스트 노드는 그대로 유지
  if (node.nodeType === Node.TEXT_NODE) {
    return;
  }
  
  // 요소 노드 처리
  if (node.nodeType === Node.ELEMENT_NODE) {
    const tagName = node.tagName.toLowerCase();
    
    // 허용되지 않은 태그 제거
    if (!ALLOWED_TAGS[tagName]) {
      const textContent = node.textContent || '';
      if (node.parentNode) {
        const textNode = node.ownerDocument.createTextNode(textContent);
        node.parentNode.replaceChild(textNode, node);
        return;
      }
    }
    
    // 허용된 속성만 유지
    const allowedAttrs = ALLOWED_TAGS[tagName] || [];
    const attributes = Array.from(node.attributes);
    
    attributes.forEach(attr => {
      const attrName = attr.name.toLowerCase();
      
      if (!allowedAttrs.includes(attrName)) {
        node.removeAttribute(attr.name);
        return;
      }
      
      // style 속성 정화
      if (attrName === 'style') {
        const cleanStyle = sanitizeStyle(attr.value);
        if (cleanStyle) {
          node.setAttribute('style', cleanStyle);
        } else {
          node.removeAttribute('style');
        }
      }
    });
    
    // 이벤트 핸들러 제거
    EVENT_HANDLERS.forEach(handler => {
      if (node.hasAttribute(handler)) {
        node.removeAttribute(handler);
      }
    });
  }
  
  // 자식 노드들 재귀적으로 처리
  if (node.childNodes && node.childNodes.length > 0) {
    const children = Array.from(node.childNodes);
    children.forEach(child => walkNodes(child));
  }
};

/**
 * URL 안전성 검사
 */
const isValidURL = (url) => {
  try {
    const urlObj = new URL(url);
    return SAFE_URL_PROTOCOLS.includes(urlObj.protocol);
  } catch (e) {
    // 상대 경로나 data: URL 허용
    return url.startsWith('data:image/') || 
           url.startsWith('/') || 
           url.startsWith('./');
  }
};

/**
 * CSS 스타일 정화
 */
const sanitizeStyle = (styleValue) => {
  if (!styleValue || typeof styleValue !== 'string') return '';
  
  try {
    const allowedProperties = ALLOWED_CSS_PROPERTIES;
    const properties = styleValue.split(';').filter(prop => prop.trim());
    
    const sanitizedProperties = properties
      .map(prop => {
        const [property, value] = prop.split(':').map(p => p.trim());
        
        if (!property || !value) return null;
        
        // 허용된 CSS 속성인지 확인
        if (!allowedProperties.includes(property.toLowerCase())) {
          console.warn(`🚫 허용되지 않은 CSS 속성 제거: ${property}`);
          return null;
        }
        
        // CSS 표현식 차단
        if (value.includes('expression(') || value.includes('javascript:')) {
          console.warn(`🚫 위험한 CSS 값 제거: ${property}: ${value}`);
          return null;
        }
        
        // url() 함수 제한적 허용 (이미지만)
        if (value.includes('url(') && !property.toLowerCase().includes('background')) {
          console.warn(`🚫 제한된 url() 사용 제거: ${property}: ${value}`);
          return null;
        }
        
        return `${property}: ${value}`;
      })
      .filter(Boolean);
    
    return sanitizedProperties.join('; ');
  } catch (error) {
    console.warn('CSS 정화 중 오류:', error);
    return '';
  }
};

/**
 * HTML 이스케이프 (폴백용)
 */
export const escapeHTML = (text) => {
  if (typeof text !== 'string') return '';
  
  return text
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#x27;');
};

/**
 * 텍스트에 제한적 HTML이 포함되어 있는지 검사
 */
export const hasLimitedHTML = (text) => {
  if (!text || typeof text !== 'string') return false;
  
  // 🔍 입력 텍스트 상세 분석
  console.log('🔍 hasLimitedHTML 호출:', {
    text_length: text.length,
    text_preview: text.substring(0, 100) + (text.length > 100 ? '...' : ''),
    contains_angle_brackets: text.includes('<') && text.includes('>'),
    contains_table_word: text.toLowerCase().includes('table'),
    contains_thead_tbody: text.toLowerCase().includes('thead') || text.toLowerCase().includes('tbody')
  });
  
  // 1. 테이블 관련 태그 우선 검사 (가장 강력한 조건)
  const tableTagPattern = /(<table[^>]*>|<\/table>|<thead[^>]*>|<\/thead>|<tbody[^>]*>|<\/tbody>|<tr[^>]*>|<\/tr>|<th[^>]*>|<\/th>|<td[^>]*>|<\/td>)/i;
  const hasTableTags = tableTagPattern.test(text);
  
  // 2. 테이블 문자열 패턴 검사 (더 관대한 조건)
  const tableStringPattern = /(table\s+border|<table|table>|thead>|tbody>|<tr>|<th>|<td>)/i;
  const hasTableStrings = tableStringPattern.test(text);
  
  if (hasTableTags || hasTableStrings) {
    console.log('🎯 테이블 관련 콘텐츠 감지, 무조건 HTML로 처리:', {
      has_table_tags: hasTableTags,
      has_table_strings: hasTableStrings,
      table_tag_matches: text.match(tableTagPattern) || [],
      table_string_matches: text.match(tableStringPattern) || []
    });
    return true;
  }
  
  // 3. HTML 문서 타입 선언 검사
  const doctypePattern = /<!DOCTYPE\s+html/i;
  const hasDoctype = doctypePattern.test(text);
  
  // 4. HTML 문서 구조 검사 (<html>, <head>, <body> 태그)
  const htmlStructurePattern = /<(html|head|body)[^>]*>/i;
  const hasHTMLStructure = htmlStructurePattern.test(text);
  
  // 5. 허용된 태그 패턴으로 검사
  const allowedTagPattern = new RegExp(`<(${Object.keys(ALLOWED_TAGS).join('|')})[^>]*>`, 'i');
  const hasAllowedHTML = allowedTagPattern.test(text);
  
  // 6. 실제로 의미있는 HTML 태그만 감지
  const meaningfulHTMLPattern = /<(img|div|span|p|h[1-6]|ul|ol|li|br|strong|em|b|i|u|s|mark|sup|sub)[^>]*>/i;
  const hasMeaningfulHTML = meaningfulHTMLPattern.test(text);
  
  // HTML 처리 조건
  const shouldRenderAsHTML = hasDoctype || hasHTMLStructure || hasAllowedHTML || hasMeaningfulHTML;
  
  // 🔍 HTML 감지 로깅
  if (shouldRenderAsHTML) {
    const reasons = [];
    if (hasDoctype) reasons.push('DOCTYPE');
    if (hasHTMLStructure) reasons.push('HTML구조');
    if (hasAllowedHTML) reasons.push('허용태그');
    if (hasMeaningfulHTML) reasons.push('의미태그');
    
    console.log(`✅ HTML 감지됨 (${reasons.join(', ')}): "${text.substring(0, 50)}..."`);
  } else if (text.includes('<') && text.includes('>')) {
    console.warn(`⚠️ HTML 같은 텍스트이지만 의미있는 태그 없어 일반 텍스트로 처리: "${text.substring(0, 50)}..."`);
    console.warn('🔍 각 조건 분석:', {
      hasDoctype,
      hasHTMLStructure,
      hasAllowedHTML,
      hasMeaningfulHTML,
      angle_bracket_content: text.match(/<[^>]*>/g)?.slice(0, 5) || []
    });
  }
  
  return shouldRenderAsHTML;
};

/**
 * 안전한 렌더링을 위한 컴포넌트 props 생성
 */
export const createSafeRenderProps = (content) => {
  if (!content) return { children: '' };
  
  if (hasLimitedHTML(content)) {
    return {
      dangerouslySetInnerHTML: { __html: sanitizeHTML(content) }
    };
  } else {
    return { children: content };
  }
}; 