/**
 * 문자열 파싱 유틸리티
 * Python parser.py의 로직을 JavaScript로 포팅
 */

/**
 * camelCase 또는 PascalCase를 토큰으로 분리
 */
function splitCamelCase(text) {
  // 대문자 앞에 공백을 삽입한 후 소문자로 변환하고 공백으로 분리
  const tokens = text.replace(/([a-z])([A-Z])/g, '$1 $2')
  return tokens
    .toLowerCase()
    .split(/\s+/)
    .filter((token) => token)
}

/**
 * 문자열의 case 타입을 자동 인식하고 토큰으로 파싱
 * @param {string} text - 파싱할 문자열
 * @returns {{caseType: string, tokens: string[]}} case 타입과 파싱된 토큰 리스트
 */
export function detectCaseAndParse(text) {
  if (!text) {
    return { caseType: 'unknown', tokens: [] }
  }

  // snake_case 체크: 언더스코어가 있으면 snake_case로 처리
  if (text.includes('_')) {
    const parts = text.split('_')
    // 각 부분이 알파벳만 포함하고 있으면 snake_case
    if (parts.every((part) => !part || /^[a-zA-Z]+$/.test(part))) {
      const tokens = parts.filter((token) => token).map((token) => token.toLowerCase())
      return { caseType: 'snake_case', tokens }
    }
  }

  // PascalCase 체크: 첫 글자가 대문자
  if (text[0] && text[0] === text[0].toUpperCase() && text[0] !== text[0].toLowerCase()) {
    const tokens = splitCamelCase(text)
    return { caseType: 'PascalCase', tokens }
  }

  // camelCase 체크: 첫 글자가 소문자이고 대문자가 포함됨
  if (text[0] && text[0] === text[0].toLowerCase() && /[A-Z]/.test(text)) {
    const tokens = splitCamelCase(text)
    return { caseType: 'camelCase', tokens }
  }

  // 단일 단어 또는 알 수 없는 형식
  return { caseType: 'unknown', tokens: [text.toLowerCase()] }
}

/**
 * 토큰 리스트로부터 가능한 모든 해석 조합 생성 (카테시안 곱)
 * @param {string[]} tokens - 파싱된 토큰 리스트
 * @param {Object<string, Array>} acronymDict - {약어: [토큰 리스트]} 형태의 딕셔너리
 * @returns {Array<Array>} 가능한 모든 조합 리스트
 */
export function generateCombinations(tokens, acronymDict) {
  if (!tokens || tokens.length === 0) {
    return []
  }

  // 각 토큰에 대한 가능한 약어 토큰 리스트
  const tokenOptions = []
  for (const token of tokens) {
    const tokenLower = token.toLowerCase()
    if (acronymDict[tokenLower]) {
      tokenOptions.push(acronymDict[tokenLower])
    } else {
      // 약어를 찾을 수 없으면 빈 객체 하나를 가진 리스트 추가
      tokenOptions.push([{}])
    }
  }

  // 가능한 모든 조합 생성 (카테시안 곱)
  return cartesianProduct(tokenOptions)
}

/**
 * 여러 리스트의 카테시안 곱 계산
 * @param {Array<Array>} lists - 리스트의 리스트
 * @returns {Array<Array>} 가능한 모든 조합 리스트
 */
function cartesianProduct(lists) {
  if (!lists || lists.length === 0) {
    return [[]]
  }

  const result = []
  for (const item of lists[0]) {
    for (const rest of cartesianProduct(lists.slice(1))) {
      result.push([item, ...rest])
    }
  }
  return result
}

