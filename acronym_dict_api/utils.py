from typing import Dict, List, Tuple
import database
import parser


def build_token_map(
    tokens: List[str],
    acronym_dict: Dict[str, List[Dict]],
    combinations: List[List[Dict]],
) -> Dict[str, List[Dict]]:
    """
    토큰 리스트, 약어 딕셔너리, 조합 리스트로부터 토큰 맵 생성

    Args:
        tokens: 파싱된 토큰 리스트
        acronym_dict: {약어: [토큰 리스트]} 형태의 딕셔너리
        combinations: 가능한 모든 조합 리스트

    Returns:
        {약어: [토큰 객체 리스트]} 형태의 토큰 맵
    """
    token_map = {}
    for token in tokens:
        token_lower = token.lower()
        if token_lower in acronym_dict:
            # 중복 제거를 위해 Set 사용
            token_set = set()
            for comb in combinations:
                for t in comb:
                    if (
                        t
                        and t.get("acronym")
                        and t.get("acronym").lower() == token_lower
                    ):
                        token_key = (
                            t.get("id"),
                            t.get("acronym"),
                            t.get("original"),
                            t.get("meaning"),
                        )
                        token_set.add(token_key)

            # Set을 리스트로 변환
            token_map[token_lower] = []
            for token_key in token_set:
                token_id, acronym_val, original_val, meaning_val = token_key
                # acronym_dict에서 원본 객체 찾기
                for token_obj in acronym_dict[token_lower]:
                    if (
                        token_obj.get("id") == token_id
                        and token_obj.get("acronym") == acronym_val
                        and token_obj.get("original") == original_val
                        and token_obj.get("meaning") == meaning_val
                    ):
                        token_map[token_lower].append(token_obj)
                        break
    return token_map


def process_parse_word(
    word: str,
) -> Tuple[str, List[str], Dict[str, List[Dict]], List[str], List[List[Dict]]]:
    """
    단어를 파싱하고 관련 데이터를 처리

    Args:
        word: 파싱할 단어

    Returns:
        (case_type, tokens, acronym_dict, unregistered_tokens, combinations) 튜플
    """
    case_type, tokens = parser.detect_case_and_parse(word)

    if not tokens:
        return case_type, [], {}, [], []

    # 각 토큰에 대한 약어 토큰 조회
    acronym_dict = database.get_tokens_by_acronyms(tokens)

    # 등록되지 않은 약어 리스트 추출
    unregistered_tokens = [
        token for token in tokens if token.lower() not in acronym_dict
    ]

    # 가능한 모든 조합 생성
    combinations = parser.generate_combinations(tokens, acronym_dict)

    return case_type, tokens, acronym_dict, unregistered_tokens, combinations


def build_search_field_queries(
    data_source: Dict,
) -> Tuple[Dict[str, Dict[str, str]], bool, bool]:
    """
    검색 필드 쿼리 딕셔너리 생성

    Args:
        data_source: request.args 또는 request.get_json() 결과

    Returns:
        (field_queries, has_active_field, global_search) 튜플
    """
    # 전체검색 모드 확인
    global_search_value = data_source.get("global_search", False)
    if isinstance(global_search_value, str):
        global_search = global_search_value.lower() == "true"
    else:
        global_search = bool(global_search_value)

    if global_search:
        # 전체검색 모드일 때는 빈 쿼리 반환
        return {}, True, True

    field_queries = {}
    has_active_field = False

    for field in ["acronym", "original", "meaning"]:
        # GET 요청의 경우 "true" 문자열, POST 요청의 경우 boolean
        use_field_value = data_source.get(f"{field}_use", False)
        if isinstance(use_field_value, str):
            use_field = use_field_value.lower() == "true"
        else:
            use_field = bool(use_field_value)

        if use_field:
            term = data_source.get(f"{field}_term", "").strip()
            match_type = data_source.get(f"{field}_match", "partial")

            if term:
                has_active_field = True
                field_queries[field] = {"term": term, "match": match_type}

    return field_queries, has_active_field, False
