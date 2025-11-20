import re
from typing import List, Tuple


def detect_case_and_parse(text: str) -> Tuple[str, List[str]]:
    """
    문자열의 case 타입을 자동 인식하고 토큰으로 파싱

    Args:
        text: 파싱할 문자열

    Returns:
        (case_type, tokens) 튜플
        case_type: 'snake_case', 'camelCase', 'PascalCase', 'unknown'
        tokens: 파싱된 토큰 리스트 (소문자로 변환)
    """
    if not text:
        return "unknown", []

    # snake_case 체크: 언더스코어가 있으면 snake_case로 처리
    # (소문자 snake_case, 대문자 UPPER_SNAKE_CASE 모두 포함)
    if "_" in text:
        # 언더스코어로 분리했을 때 각 부분이 단일 단어인지 확인
        parts = text.split("_")
        # 각 부분이 알파벳만 포함하고 있고, 언더스코어가 없으면 snake_case
        if all(part.isalpha() for part in parts if part):
            tokens = [token.lower() for token in parts if token]
            return "snake_case", tokens

    # PascalCase 체크: 첫 글자가 대문자
    if text[0].isupper():
        tokens = _split_camel_case(text)
        return "PascalCase", tokens

    # camelCase 체크: 첫 글자가 소문자이고 대문자가 포함됨
    if text[0].islower() and any(c.isupper() for c in text):
        tokens = _split_camel_case(text)
        return "camelCase", tokens

    # 단일 단어 또는 알 수 없는 형식
    return "unknown", [text.lower()]


def _split_camel_case(text: str) -> List[str]:
    """
    camelCase 또는 PascalCase를 토큰으로 분리

    Args:
        text: 파싱할 문자열

    Returns:
        소문자로 변환된 토큰 리스트
    """
    # 대문자 앞에 공백을 삽입한 후 소문자로 변환하고 공백으로 분리
    tokens = re.sub(r"([a-z])([A-Z])", r"\1 \2", text)
    tokens = tokens.lower().split()
    return [token for token in tokens if token]


def generate_combinations(tokens: List[str], acronym_dict: dict) -> List[List[dict]]:
    """
    토큰 리스트로부터 가능한 모든 해석 조합 생성

    Args:
        tokens: 파싱된 토큰 리스트
        acronym_dict: {약어: [토큰 리스트]} 형태의 딕셔너리

    Returns:
        가능한 모든 조합 리스트
        각 조합은 [{'acronym': ..., 'original': ..., 'meaning': ...}, ...] 형태
        등록되지 않은 약어는 빈 딕셔너리 {}로 표시됨
    """
    if not tokens:
        return []

    # 각 토큰에 대한 가능한 약어 토큰 리스트
    token_options = []
    for token in tokens:
        token_lower = token.lower()
        if token_lower in acronym_dict:
            token_options.append(acronym_dict[token_lower])
        else:
            # 약어를 찾을 수 없으면 빈 딕셔너리 하나를 가진 리스트 추가
            # 이렇게 하면 조합에서 해당 위치는 빈 값으로 처리됨
            token_options.append([{}])

    # 가능한 모든 조합 생성 (카테시안 곱)
    combinations = _cartesian_product(token_options)

    return combinations


def _cartesian_product(lists: List[List[dict]]) -> List[List[dict]]:
    """
    여러 리스트의 카테시안 곱 계산

    Args:
        lists: 리스트의 리스트 (빈 리스트가 있어도 처리함)

    Returns:
        가능한 모든 조합 리스트
    """
    if not lists:
        return [[]]

    # 빈 리스트가 있어도 처리 (빈 딕셔너리 {}로 처리됨)
    result = []
    for item in lists[0]:
        for rest in _cartesian_product(lists[1:]):
            result.append([item] + rest)

    return result
