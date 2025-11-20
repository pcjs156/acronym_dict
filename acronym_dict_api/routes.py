from flask import request, jsonify
import database
import parser
from utils import (
    build_search_field_queries,
    process_parse_word,
    build_token_map,
)


def register_routes(app):
    """라우트 등록 - JSON API만 제공"""

    @app.route("/api/tokens", methods=["POST"])
    def create_token():
        """약어 토큰 등록"""
        try:
            data = request.get_json()
            if not data:
                return jsonify({"error": "요청 데이터가 없습니다."}), 400

            acronym = data.get("acronym", "").strip()
            original = data.get("original", "").strip() or None
            meaning = data.get("meaning", "").strip()
            skip_duplicates = data.get("skip_duplicates", False)

            if not acronym or not meaning:
                return jsonify({"error": "약어와 해석은 필수입니다."}), 400

            # 중복 체크
            if database.check_duplicate_token(acronym, original, meaning):
                if skip_duplicates:
                    return (
                        jsonify({"message": "이미 등록된 토큰입니다. (중복 건너뜀)"}),
                        200,
                    )
                else:
                    return (
                        jsonify(
                            {
                                "error": f"이미 등록된 토큰입니다. (약어: {acronym}, 원문: {original or '(없음)'}, 해석: {meaning})"
                            }
                        ),
                        400,
                    )

            try:
                token_id = database.create_token(acronym, original, meaning)
                return (
                    jsonify(
                        {"message": "토큰이 등록되었습니다.", "created_ids": [token_id]}
                    ),
                    201,
                )
            except Exception as e:
                return (
                    jsonify({"error": f"토큰 등록 중 오류가 발생했습니다: {str(e)}"}),
                    500,
                )

        except Exception as e:
            return (
                jsonify({"error": f"예상치 못한 오류가 발생했습니다: {str(e)}"}),
                500,
            )

    @app.route("/api/tokens/batch-register", methods=["POST"])
    def batch_register_tokens():
        """일괄 등록"""
        try:
            data = request.get_json()
            if not data:
                return jsonify({"error": "요청 데이터가 없습니다."}), 400

            tokens_to_register = data.get("tokens", [])
            word = data.get("word", "").strip()

            if not tokens_to_register:
                return (
                    jsonify(
                        {"error": "등록할 항목이 없습니다. 약어와 해석을 입력해주세요."}
                    ),
                    400,
                )

            # 일괄 등록
            success_count = 0
            duplicate_count = 0

            for token in tokens_to_register:
                acronym = token.get("acronym", "").strip()
                original = token.get("original", "").strip() or None
                meaning = token.get("meaning", "").strip()

                if not acronym or not meaning:
                    continue

                try:
                    if database.check_duplicate_token(acronym, original, meaning):
                        duplicate_count += 1
                        continue

                    database.create_token(acronym, original, meaning)
                    success_count += 1
                except Exception as e:
                    return (
                        jsonify(
                            {"error": f"토큰 등록 중 오류가 발생했습니다: {str(e)}"}
                        ),
                        500,
                    )

            # 파싱 재검색을 위해 word 파라미터가 있으면 파싱 결과 반환
            if word:
                try:
                    (
                        case_type,
                        tokens,
                        acronym_dict,
                        unregistered_tokens,
                        combinations,
                    ) = process_parse_word(word)

                    # 토큰 맵 생성
                    token_map = build_token_map(tokens, acronym_dict, combinations)

                    # enabled_token_ids 생성
                    enabled_token_ids = [
                        str(t.get("id"))
                        for comb in combinations
                        for t in comb
                        if t and t.get("id")
                    ]

                    return (
                        jsonify(
                            {
                                "message": f"{success_count}개의 토큰이 등록되었습니다."
                                + (
                                    f" ({duplicate_count}개 중복 건너뜀)"
                                    if duplicate_count > 0
                                    else ""
                                ),
                                "parse_result": {
                                    "word": word,
                                    "case_type": case_type,
                                    "tokens": tokens,
                                    "token_map": token_map,
                                    "combinations": combinations,
                                    "unregistered_tokens": unregistered_tokens,
                                    "enabled_token_ids": enabled_token_ids,
                                },
                            }
                        ),
                        200,
                    )
                except Exception as e:
                    return (
                        jsonify(
                            {"error": f"파싱 처리 중 오류가 발생했습니다: {str(e)}"}
                        ),
                        500,
                    )

            message = f"{success_count}개의 토큰이 등록되었습니다."
            if duplicate_count > 0:
                message += f" ({duplicate_count}개 중복 건너뜀)"

            return jsonify({"message": message}), 200

        except Exception as e:
            return (
                jsonify({"error": f"예상치 못한 오류가 발생했습니다: {str(e)}"}),
                500,
            )

    @app.route("/api/search", methods=["POST"])
    def search_tokens():
        """약어 토큰 검색 (페이지네이션, 정렬 지원)"""
        try:
            data = request.get_json()
            if not data:
                return jsonify({"error": "요청 데이터가 없습니다."}), 400

            field_queries, has_active_field, global_search = build_search_field_queries(
                data
            )

            if not global_search and not has_active_field:
                return (
                    jsonify(
                        {
                            "error": "검색 필드를 최소 1개 선택하고 검색어를 입력해주세요."
                        }
                    ),
                    400,
                )

            # 페이지네이션 파라미터
            page = int(data.get("page", 1))
            per_page = int(data.get("per_page", 50))

            # 정렬 파라미터
            sort_by = data.get("sort_by", "acronym")
            sort_order = data.get("sort_order", "asc")

            try:
                results, total_count = database.search_tokens(
                    field_queries,
                    global_search,
                    page=page,
                    per_page=per_page,
                    sort_by=sort_by,
                    sort_order=sort_order,
                )
                return jsonify(
                    {
                        "results": results,
                        "total": total_count,
                        "page": page,
                        "per_page": per_page,
                    }
                )
            except Exception as e:
                return jsonify({"error": f"검색 중 오류가 발생했습니다: {str(e)}"}), 500

        except Exception as e:
            return jsonify({"error": f"예상치 못한 오류가 발생했습니다: {str(e)}"}), 500

    @app.route("/api/tokens/<int:token_id>", methods=["PUT"])
    def update_token(token_id):
        """약어 토큰 수정"""
        try:
            data = request.get_json()
            if not data:
                return jsonify({"error": "요청 데이터가 없습니다."}), 400

            acronym = data.get("acronym", "").strip()
            original = data.get("original", "").strip() or None
            meaning = data.get("meaning", "").strip()

            if not acronym or not meaning:
                return jsonify({"error": "약어와 해석은 필수입니다."}), 400

            success = database.update_token(token_id, acronym, original, meaning)

            if success:
                token = database.get_token(token_id)
                if token:
                    return (
                        jsonify({"message": "토큰이 수정되었습니다.", "token": token}),
                        200,
                    )
                return jsonify({"error": "토큰을 찾을 수 없습니다."}), 404
            else:
                return jsonify({"error": "토큰을 찾을 수 없습니다."}), 404

        except Exception as e:
            return (
                jsonify({"error": f"예상치 못한 오류가 발생했습니다: {str(e)}"}),
                500,
            )

    @app.route("/api/tokens/<int:token_id>", methods=["DELETE"])
    def delete_token(token_id):
        """약어 토큰 삭제"""
        try:
            success = database.delete_token(token_id)

            if success:
                return jsonify({"message": "토큰이 삭제되었습니다."}), 200
            else:
                return jsonify({"error": "토큰을 찾을 수 없습니다."}), 404

        except Exception as e:
            return (
                jsonify({"error": f"예상치 못한 오류가 발생했습니다: {str(e)}"}),
                500,
            )

    @app.route("/api/parse", methods=["POST"])
    def parse_word():
        """단어 파싱 및 해석 조합 생성"""
        try:
            data = request.get_json()
            if not data:
                return jsonify({"error": "요청 데이터가 없습니다."}), 400

            word = data.get("word", "").strip()

            if not word:
                return jsonify({"error": "단어를 입력해주세요."}), 400

            try:
                (
                    case_type,
                    tokens,
                    acronym_dict,
                    unregistered_tokens,
                    combinations,
                ) = process_parse_word(word)

                # 토큰 맵 생성
                token_map = build_token_map(tokens, acronym_dict, combinations)

                # enabled_token_ids 생성
                enabled_token_ids = [
                    str(t.get("id"))
                    for comb in combinations
                    for t in comb
                    if t and t.get("id")
                ]

                return (
                    jsonify(
                        {
                            "word": word,
                            "case_type": case_type,
                            "tokens": tokens,
                            "token_map": token_map,
                            "combinations": combinations,
                            "unregistered_tokens": unregistered_tokens,
                            "enabled_token_ids": enabled_token_ids,
                        }
                    ),
                    200,
                )
            except Exception as e:
                return (
                    jsonify({"error": f"파싱 처리 중 오류가 발생했습니다: {str(e)}"}),
                    500,
                )

        except Exception as e:
            return (
                jsonify({"error": f"예상치 못한 오류가 발생했습니다: {str(e)}"}),
                500,
            )
