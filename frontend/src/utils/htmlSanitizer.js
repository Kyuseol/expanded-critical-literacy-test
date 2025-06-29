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
 * HTML 문자열을 정화하여 안전한 HTML만 남김
 */
export const sanitizeHTML = (html) => {
  if (!html || typeof html !== 'string') return '';
  
  // 🔍 완전한 HTML 문서인 경우 body 내용만 추출
  const doctypePattern = /<!DOCTYPE\s+html/i;
  const htmlStructurePattern = /<(html|head|body)[^>]*>/i;
  
  let processedHTML = html;
  if (doctypePattern.test(html) || htmlStructurePattern.test(html)) {
    console.log('🔍 완전한 HTML 문서 감지, body 내용 추출 중...');
    processedHTML = extractBodyContent(html);
    console.log(`📄 추출된 내용: "${processedHTML.substring(0, 100)}..."`);
  }
  
  try {
    // DOMParser를 사용하여 HTML 파싱
    const parser = new DOMParser();
    
    // HTML 구조를 보장하기 위해 완전한 HTML로 래핑
    const wrappedHTML = processedHTML.includes('<body>') || processedHTML.includes('<html>') 
      ? processedHTML 
      : `<html><body>${processedHTML}</body></html>`;
      
    const doc = parser.parseFromString(wrappedHTML, 'text/html');
    
    // 모든 요소를 순회하며 정화
    const walkNodes = (node) => {
      // null이나 undefined 노드 체크
      if (!node) {
        console.warn('⚠️ walkNodes: null 노드 발견, 건너뜀');
        return;
      }
      
      // 텍스트 노드는 그대로 유지
      if (node.nodeType === Node.TEXT_NODE) {
        return;
      }
      
      // 요소 노드 처리
      if (node.nodeType === Node.ELEMENT_NODE) {
        const tagName = node.tagName.toLowerCase();
        
        // 🔧 안전한 태그 처리: 허용되지 않은 태그도 DOM 구조를 파괴하지 않고 안전하게 처리
        if (!ALLOWED_TAGS[tagName]) {
          // body, html, head 같은 구조 태그는 보존하되 내용만 처리
          if (['html', 'head', 'body'].includes(tagName)) {
            console.log(`🏗️ 구조 태그 ${tagName} 보존, 내용만 처리`);
            // 구조 태그는 제거하지 않고 자식들만 처리
          } else {
            // 일반 태그는 내용은 보존하되 태그만 제거
            const textContent = node.textContent || '';
            if (node.parentNode && textContent.trim()) {
              const textNode = doc.createTextNode(textContent);
              try {
                node.parentNode.replaceChild(textNode, node);
                console.log(`🔄 태그 제거됨: <${tagName}> → "${textContent.substring(0, 50)}..."`);
                return; // 교체된 노드는 더 이상 처리하지 않음
              } catch (error) {
                console.warn(`⚠️ 노드 교체 실패 (${tagName}):`, error);
                // 교체 실패 시 속성만 제거하고 태그는 유지
                Array.from(node.attributes).forEach(attr => {
                  node.removeAttribute(attr.name);
                });
              }
            }
          }
        }
        
        // 허용된 속성만 유지
        const allowedAttrs = ALLOWED_TAGS[tagName] || [];
        const attributes = Array.from(node.attributes);
        
        attributes.forEach(attr => {
          const attrName = attr.name.toLowerCase();
          
          // 허용되지 않은 속성 제거
          if (!allowedAttrs.includes(attrName)) {
            node.removeAttribute(attr.name);
            return;
          }
          
          // URL 속성 검증 (src, href 등)
          if (['src', 'href'].includes(attrName)) {
            const url = attr.value.trim();
            if (!isValidURL(url)) {
              node.removeAttribute(attr.name);
              console.warn(`🚫 부적절한 URL 제거: ${url}`);
              return;
            }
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
        
        // 이벤트 핸들러 속성 완전 제거
        EVENT_HANDLERS.forEach(handler => {
          if (node.hasAttribute(handler)) {
            node.removeAttribute(handler);
            console.warn(`🚫 이벤트 핸들러 제거: ${handler}`);
          }
        });
      }
      
      // 자식 노드들 재귀적으로 처리
      if (node.childNodes && node.childNodes.length > 0) {
        const children = Array.from(node.childNodes);
        children.forEach(child => {
          if (child) {
            walkNodes(child);
          }
        });
      }
    };
    
    // body가 존재하는지 확인 후 정화
    if (!doc.body) {
      console.warn('⚠️ HTML 파싱 후 body 요소가 없음, documentElement 사용');
      // body가 없는 경우 documentElement나 대안 사용
      if (doc.documentElement) {
        walkNodes(doc.documentElement);
        const result = doc.documentElement.innerHTML;
        return result;
      } else {
        // 완전히 파싱에 실패한 경우 안전하게 이스케이프
        console.warn('⚠️ HTML 파싱 완전 실패, 이스케이프 처리');
        return escapeHTML(processedHTML);
      }
    }
    
    // body의 innerHTML을 미리 백업
    let bodyBackup = doc.body.innerHTML;
    console.log('💾 body 내용 백업 완료');
    
    // body 전체를 정화
    walkNodes(doc.body);
    
    let result;
    // 정화된 HTML 반환 (다시 한 번 안전성 체크)
    if (!doc.body) {
      console.warn('⚠️ walkNodes 실행 후 body가 null이 됨, 백업된 내용으로 다시 처리');
      // 백업된 내용을 새로운 body에 다시 파싱
      const newDoc = new DOMParser().parseFromString(`<body>${bodyBackup}</body>`, 'text/html');
      if (newDoc.body) {
        walkNodes(newDoc.body);
        result = newDoc.body.innerHTML;
        console.log('🔄 백업 내용으로 재처리 성공');
      } else {
        console.warn('⚠️ 백업 내용 재처리도 실패, 안전한 HTML 반환');
        // 최후의 수단: 간단한 태그 정화만 실행
        result = bodyBackup
          .replace(/<script[^>]*>.*?<\/script>/gi, '')
          .replace(/<iframe[^>]*>.*?<\/iframe>/gi, '')
          .replace(/on\w+="[^"]*"/gi, '')
          .replace(/javascript:/gi, '');
      }
    } else {
      try {
        result = doc.body.innerHTML;
      } catch (innerError) {
        console.warn('⚠️ body.innerHTML 접근 실패, 백업 사용:', innerError);
        result = bodyBackup;
      }
    }
    
    // 🔍 정화 결과 로깅
    if (result !== processedHTML) {
      console.log(`🧹 HTML 정화 완료: "${result.substring(0, 100)}..."`);
    }
    
    return result;
    
  } catch (error) {
    console.error('HTML 정화 중 오류 발생:', error);
    // 오류 발생 시 안전하게 HTML 태그 제거
    return escapeHTML(processedHTML);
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