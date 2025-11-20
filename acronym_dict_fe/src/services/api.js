import axios from 'axios'
import { ElMessage } from 'element-plus'

const API_BASE = '/api'

const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
})

// 응답 인터셉터: 모든 에러를 ElMessage로 표시
api.interceptors.response.use(
  (response) => response,
  (error) => {
    // 네트워크 에러 또는 서버 응답이 없는 경우
    if (!error.response) {
      ElMessage.error('네트워크 오류가 발생했습니다. 연결을 확인해주세요.');
      return Promise.reject(error);
    }

    // 서버에서 에러 메시지를 제공한 경우 (각 컴포넌트에서 처리하므로 여기서는 표시하지 않음)
    // 하지만 명시적으로 처리되지 않은 경우를 위해 기본 메시지 표시
    const status = error.response.status;
    if (status >= 500) {
      ElMessage.error('서버 오류가 발생했습니다. 잠시 후 다시 시도해주세요.');
    } else if (status === 404) {
      ElMessage.error('요청한 리소스를 찾을 수 없습니다.');
    } else if (status === 403) {
      ElMessage.error('접근 권한이 없습니다.');
    } else if (status === 401) {
      ElMessage.error('인증이 필요합니다.');
    }
    // 400번대 에러는 각 컴포넌트에서 처리하므로 여기서는 표시하지 않음

    return Promise.reject(error);
  }
)

export const tokenApi = {
  // 토큰 등록
  create(acronym, original, meaning, skipDuplicates = false) {
    return api.post('/tokens', {
      acronym,
      original,
      meaning,
      skip_duplicates: skipDuplicates,
    })
  },

  // 토큰 검색 (페이지네이션, 정렬 지원)
  search(searchParams, page = 1, perPage = 50, sortBy = 'acronym', sortOrder = 'asc') {
    return api.post('/search', {
      ...searchParams,
      page,
      per_page: perPage,
      sort_by: sortBy,
      sort_order: sortOrder,
    })
  },

  // 토큰 수정
  update(id, acronym, original, meaning) {
    return api.put(`/tokens/${id}`, {
      acronym,
      original,
      meaning,
    })
  },

  // 토큰 삭제
  delete(id) {
    return api.delete(`/tokens/${id}`)
  },

  // 일괄 등록
  batchRegister(tokens, word = '') {
    return api.post('/tokens/batch-register', {
      tokens,
      word,
    })
  },
}

export const parseApi = {
  // 단어 파싱
  parse(word) {
    return api.post('/parse', { word })
  },
}

export default api

