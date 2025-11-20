import sqlite3
from typing import List, Dict, Optional, Tuple

DB_PATH = "acronym.db"


def get_db_connection():
    """SQLite 데이터베이스 연결 반환"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """데이터베이스 초기화 - 테이블 생성"""
    conn = get_db_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS acronym_tokens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            acronym TEXT NOT NULL,
            original TEXT,
            meaning TEXT NOT NULL
        )
    """
    )
    conn.commit()
    conn.close()


def check_duplicate_token(acronym: str, original: Optional[str], meaning: str) -> bool:
    """
    약어, 원문, 해석이 모두 같은 토큰이 이미 존재하는지 확인

    Args:
        acronym: 약어
        original: 원문 (None 가능)
        meaning: 해석

    Returns:
        중복이면 True, 아니면 False
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    acronym_normalized = acronym.lower()

    # 약어, 원문, 해석이 모두 같은지 확인
    # 원문이 None인 경우와 아닌 경우를 모두 처리
    if original:
        cursor.execute(
            "SELECT COUNT(*) FROM acronym_tokens WHERE acronym = ? AND original = ? AND meaning = ?",
            (acronym_normalized, original, meaning),
        )
    else:
        cursor.execute(
            "SELECT COUNT(*) FROM acronym_tokens WHERE acronym = ? AND original IS NULL AND meaning = ?",
            (acronym_normalized, meaning),
        )

    count = cursor.fetchone()[0]
    conn.close()
    return count > 0


def create_token(acronym: str, original: Optional[str], meaning: str) -> int:
    """약어 토큰 생성 (약어는 소문자로 정규화하여 저장)"""
    conn = get_db_connection()
    cursor = conn.cursor()
    # 약어를 소문자로 정규화
    acronym_normalized = acronym.lower()
    cursor.execute(
        "INSERT INTO acronym_tokens (acronym, original, meaning) VALUES (?, ?, ?)",
        (acronym_normalized, original, meaning),
    )
    token_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return token_id


def search_tokens(
    field_queries: Dict[str, Dict[str, str]],
    global_search: bool = False,
    page: int = 1,
    per_page: int = 50,
    sort_by: str = "acronym",
    sort_order: str = "asc",
) -> Tuple[List[Dict[str, str]], int]:
    """
    약어 토큰 검색 (필드별 검색어와 일치 타입, 페이지네이션, 정렬)
    약어 필드 검색 시 검색어는 소문자로 변환하여 검색

    Args:
        field_queries: {
            'acronym': {'term': '검색어', 'match': 'exact' 또는 'partial'},
            'original': {'term': '검색어', 'match': 'exact' 또는 'partial'},
            'meaning': {'term': '검색어', 'match': 'exact' 또는 'partial'}
        } 형태의 딕셔너리
        global_search: 전체검색 모드 여부 (True일 경우 모든 데이터 반환)
        page: 페이지 번호 (1부터 시작)
        per_page: 페이지당 항목 수
        sort_by: 정렬 필드 (acronym, original, meaning)
        sort_order: 정렬 방향 (asc, desc)

    Returns:
        (검색 결과 리스트, 전체 개수) 튜플
    """
    conn = get_db_connection()

    # 정렬 필드 검증
    valid_sort_fields = ["acronym", "original", "meaning"]
    if sort_by not in valid_sort_fields:
        sort_by = "acronym"

    # 정렬 방향 검증
    if sort_order.lower() not in ["asc", "desc"]:
        sort_order = "asc"
    else:
        sort_order = sort_order.lower()

    # 전체검색 모드일 때는 WHERE 조건 없이 모든 데이터 반환
    if global_search:
        # 전체 개수 조회
        count_query = "SELECT COUNT(*) FROM acronym_tokens"
        count_cursor = conn.execute(count_query)
        total_count = count_cursor.fetchone()[0]

        # 정렬 및 페이지네이션 적용
        offset = (page - 1) * per_page
        query = f"SELECT * FROM acronym_tokens ORDER BY {sort_by} {sort_order.upper()} LIMIT ? OFFSET ?"
        cursor = conn.execute(query, (per_page, offset))
        rows = cursor.fetchall()

        result = []
        for row in rows:
            result.append(
                {
                    "id": row["id"],
                    "acronym": row["acronym"],
                    "original": row["original"] or "",
                    "meaning": row["meaning"],
                }
            )

        conn.close()
        return result, total_count

    # 일반 검색 모드
    conditions = []
    params = []

    for field, query_info in field_queries.items():
        if not query_info.get("term"):
            continue

        term = query_info["term"]
        # 약어 필드 검색 시 검색어를 소문자로 변환
        if field == "acronym":
            term = term.lower()
        match_type = query_info.get("match", "partial")

        if match_type == "exact":
            conditions.append(f"{field} = ?")
            params.append(term)
        else:  # partial
            conditions.append(f"{field} LIKE ?")
            params.append(f"%{term}%")

    if not conditions:
        conn.close()
        return [], 0

    where_clause = " AND ".join(conditions)

    # 전체 개수 조회
    count_query = f"SELECT COUNT(*) FROM acronym_tokens WHERE {where_clause}"
    count_cursor = conn.execute(count_query, params)
    total_count = count_cursor.fetchone()[0]

    # 정렬 및 페이지네이션 적용
    offset = (page - 1) * per_page
    query = (
        f"SELECT * FROM acronym_tokens WHERE {where_clause} "
        f"ORDER BY {sort_by} {sort_order.upper()} LIMIT ? OFFSET ?"
    )
    params.extend([per_page, offset])

    cursor = conn.execute(query, params)
    rows = cursor.fetchall()

    result = []
    for row in rows:
        result.append(
            {
                "id": row["id"],
                "acronym": row["acronym"],
                "original": row["original"] or "",
                "meaning": row["meaning"],
            }
        )

    conn.close()
    return result, total_count


def get_tokens_by_acronyms(acronyms: List[str]) -> Dict[str, List[Dict[str, str]]]:
    """
    약어 리스트로 약어 토큰들을 조회
    입력된 약어 리스트는 소문자로 변환하여 조회

    Args:
        acronyms: 약어 리스트

    Returns:
        {약어: [토큰 리스트]} 형태의 딕셔너리
    """
    if not acronyms:
        return {}

    # 입력된 약어 리스트를 소문자로 변환
    acronyms_lower = [acronym.lower() for acronym in acronyms]

    conn = get_db_connection()
    placeholders = ",".join(["?"] * len(acronyms_lower))
    query = f"SELECT * FROM acronym_tokens WHERE acronym IN ({placeholders}) ORDER BY acronym, meaning"

    cursor = conn.execute(query, acronyms_lower)
    rows = cursor.fetchall()

    result: Dict[str, List[Dict[str, str]]] = {}
    for row in rows:
        acronym = row["acronym"].lower()
        if acronym not in result:
            result[acronym] = []
        result[acronym].append(
            {
                "id": row["id"],
                "acronym": row["acronym"],
                "original": row["original"] or "",
                "meaning": row["meaning"],
            }
        )

    conn.close()
    return result


def get_token(token_id: int) -> Optional[Dict[str, str]]:
    """ID로 토큰 조회"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM acronym_tokens WHERE id = ?", (token_id,))
    row = cursor.fetchone()
    conn.close()

    if row:
        return {
            "id": row["id"],
            "acronym": row["acronym"],
            "original": row["original"] or "",
            "meaning": row["meaning"],
        }
    return None


def update_token(
    token_id: int, acronym: str, original: Optional[str], meaning: str
) -> bool:
    """약어 토큰 수정 (약어는 소문자로 정규화하여 저장)"""
    conn = get_db_connection()
    cursor = conn.cursor()
    # 약어를 소문자로 정규화
    acronym_normalized = acronym.lower()
    cursor.execute(
        "UPDATE acronym_tokens SET acronym = ?, original = ?, meaning = ? WHERE id = ?",
        (acronym_normalized, original, meaning, token_id),
    )
    updated = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return updated


def delete_token(token_id: int) -> bool:
    """약어 토큰 삭제"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM acronym_tokens WHERE id = ?", (token_id,))
    deleted = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return deleted
