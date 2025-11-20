<template>
  <el-card>
    <template #header>
      <h2 style="margin: 0">복합어 해설</h2>
    </template>
    <el-form @submit.prevent="handleParse">
      <el-form-item>
        <el-input
          v-model="word"
          placeholder="(snake_case, camelCase, PascalCase 지원)"
          style="width: 300px"
        />
        <el-button
          type="primary"
          :loading="isParsing"
          @click="handleParse"
          style="margin-left: 10px"
        >
          검색
        </el-button>
      </el-form-item>
    </el-form>

    <div v-if="parseResult">
      <el-card style="margin-top: 20px">
        <p><strong>인식된 Case 타입:</strong> {{ parseResult.case_type }}</p>
        <p><strong>파싱된 토큰:</strong> {{ parseResult.tokens.join(", ") }}</p>
      </el-card>

      <div v-if="parseResult.tokens.length > 0">
        <h4 style="margin-top: 20px">파싱된 토큰 목록</h4>
        <TokenList
          :tokens="flattenedTokens"
          :show-apply-checkbox="true"
          :enabled-token-ids="enabledTokenIds"
          @updated="handleTokenUpdated"
          @deleted="handleTokenDeleted"
          @toggle="handleTokenToggle"
        />

        <div style="margin-top: 20px">
          <el-checkbox v-model="showOriginal" @change="updateCombinations">
            원문 표시
          </el-checkbox>
          <el-checkbox
            v-model="showMeaning"
            @change="updateCombinations"
            style="margin-left: 20px"
          >
            해석 표시
          </el-checkbox>
        </div>

        <CombinationsTable
          :parse-tokens="parseResult.tokens"
          :combinations="parseResult.combinations"
          :enabled-token-ids="enabledTokenIds"
          :show-original="showOriginal"
          :show-meaning="showMeaning"
        />

        <UnregisteredTokensForm
          :unregistered-tokens="parseResult.unregistered_tokens"
          :word="word"
          @registered="handleRegistered"
        />
      </div>
    </div>
  </el-card>
</template>

<script setup>
import { ref, computed } from "vue";
import { ElMessage } from "element-plus";
import { parseApi } from "../services/api";
import TokenList from "./TokenList.vue";
import CombinationsTable from "./CombinationsTable.vue";
import UnregisteredTokensForm from "./UnregisteredTokensForm.vue";

const word = ref("");
const isParsing = ref(false);
const parseResult = ref(null);
const showOriginal = ref(false);
const showMeaning = ref(true);
const enabledTokenIds = ref([]);

const flattenedTokens = computed(() => {
  if (!parseResult.value || !parseResult.value.token_map) return [];

  const tokens = [];
  // token_map은 {약어: [토큰 리스트]} 형태
  for (const tokenList of Object.values(parseResult.value.token_map)) {
    if (Array.isArray(tokenList)) {
      tokens.push(...tokenList);
    }
  }
  return tokens;
});

async function handleParse() {
  if (!word.value.trim()) {
    ElMessage.warning("단어를 입력해주세요.");
    return;
  }

  isParsing.value = true;
  try {
    const response = await parseApi.parse(word.value.trim());
    parseResult.value = response.data;
    enabledTokenIds.value = [...parseResult.value.enabled_token_ids];
    showOriginal.value = false;
    showMeaning.value = true;
  } catch (error) {
    ElMessage.error(
      error.response?.data?.error || "파싱 중 오류가 발생했습니다."
    );
  } finally {
    isParsing.value = false;
  }
}

function handleTokenUpdated(token) {
  // 토큰 업데이트 후 재검색
  handleParse();
}

function handleTokenDeleted() {
  // 토큰 삭제 후 재검색
  handleParse();
}

function handleTokenToggle(tokenId) {
  const idStr = String(tokenId);
  const index = enabledTokenIds.value.indexOf(idStr);
  if (index > -1) {
    enabledTokenIds.value.splice(index, 1);
  } else {
    enabledTokenIds.value.push(idStr);
  }
  updateCombinations();
}

function updateCombinations() {
  // 조합 테이블이 자동으로 업데이트됨 (computed)
}

async function handleRegistered(parseResultData) {
  if (parseResultData) {
    parseResult.value = parseResultData;
    enabledTokenIds.value = [...parseResultData.enabled_token_ids];
  } else {
    // 재검색
    await handleParse();
  }
}
</script>
