<template>
  <!-- 중복 토큰 알림 토글 -->
  <div style="margin-bottom: 20px">
    <el-switch
      v-model="showDuplicateNotification"
      active-text="중복 토큰 알림"
    />
  </div>

  <el-card>
    <template #header>
      <h2 style="margin: 0">토큰 등록</h2>
    </template>
    <el-form @submit.prevent="handleRegister">
      <el-form-item label="약어" required>
        <el-input
          ref="acronymInputRef"
          v-model="formData.acronym"
          placeholder="약어 입력"
          style="width: 300px"
          @input="handleAcronymInput"
        />
      </el-form-item>
      <el-form-item label="원문">
        <el-input
          v-model="formData.original"
          placeholder="원문 입력(생략 시 약어와 동일)"
          style="width: 300px"
        />
      </el-form-item>
      <el-form-item label="해석" required>
        <el-input
          v-model="formData.meaning"
          placeholder="해석 입력"
          style="width: 300px"
        />
      </el-form-item>
      <el-form-item>
        <el-button
          type="primary"
          :loading="isSubmitting"
          @click="handleRegister"
        >
          등록
        </el-button>
      </el-form-item>
    </el-form>
  </el-card>

  <!-- 플로팅 UI: 중복 토큰 알림 -->
  <el-card
    v-if="
      showDuplicateNotification &&
      floatingControl.isVisible.value &&
      similarTokens.length > 0
    "
    class="similar-tokens-card"
    shadow="always"
  >
    <template #header>
      <div
        style="
          display: flex;
          justify-content: space-between;
          align-items: center;
        "
      >
        <h3 style="margin: 0">중복 토큰 알림</h3>
        <el-button
          text
          type="primary"
          @click="floatingControl.close"
          style="padding: 0; min-height: auto"
        >
          ✕
        </el-button>
      </div>
    </template>
    <div>
      <div style="font-weight: bold; margin-bottom: 12px; font-size: 16px">
        {{ currentSearchAcronym }}
      </div>
      <div
        v-for="(token, index) in similarTokens"
        :key="index"
        style="
          margin-bottom: 12px;
          padding-bottom: 12px;
          border-bottom: 1px solid #ebeef5;
        "
      >
        <div style="color: #909399; font-size: 12px; margin-bottom: 4px">
          원문: {{ token.original || "(없음)" }}
        </div>
        <div style="color: #303133; font-size: 14px">
          해석: {{ token.meaning }}
        </div>
      </div>
    </div>
  </el-card>
</template>

<script setup>
import { ref, onUnmounted, nextTick } from "vue";
import { ElMessage } from "element-plus";
import { debounce } from "lodash";
import { tokenApi } from "../services/api";
import { useAutoCloseFloating } from "../composables/useAutoCloseFloating";

const formData = ref({
  acronym: "",
  original: "",
  meaning: "",
});

const isSubmitting = ref(false);
const similarTokens = ref([]);
const currentSearchAcronym = ref("");
const showDuplicateNotification = ref(true);
const acronymInputRef = ref(null);

// 플로팅 UI 제어
const floatingControl = useAutoCloseFloating();

/**
 * 약어로 중복 토큰 검색
 */
async function performSearch(acronym) {
  if (!acronym || !acronym.trim()) {
    floatingControl.close();
    similarTokens.value = [];
    return;
  }

  try {
    const searchParams = {
      global_search: false,
      acronym_use: true,
      acronym_term: acronym.trim(),
      acronym_match: "exact",
      original_use: false,
      original_term: "",
      original_match: "partial",
      meaning_use: false,
      meaning_term: "",
      meaning_match: "partial",
    };

    const response = await tokenApi.search(searchParams, 1, 50);
    const results = response.data.results || [];

    if (results.length > 0) {
      similarTokens.value = results;
      currentSearchAcronym.value = acronym.trim();
      floatingControl.open();
    } else {
      floatingControl.close();
      similarTokens.value = [];
    }
  } catch (error) {
    // 검색 실패 시 플로팅 UI 숨김
    floatingControl.close();
    similarTokens.value = [];
  }
}

// debounce된 검색 함수 (0.5초 지연)
const debouncedSearch = debounce(performSearch, 500);

function handleAcronymInput() {
  const acronym = formData.value.acronym;
  if (acronym && acronym.trim()) {
    debouncedSearch(acronym);
  } else {
    debouncedSearch.cancel();
    floatingControl.close();
    similarTokens.value = [];
  }
}

async function handleRegister() {
  // 필수 필드 검증
  if (!formData.value.acronym || !formData.value.acronym.trim()) {
    ElMessage.warning("약어를 입력해주세요.");
    return;
  }

  if (!formData.value.meaning || !formData.value.meaning.trim()) {
    ElMessage.warning("해석을 입력해주세요.");
    return;
  }

  isSubmitting.value = true;

  // 등록 버튼 클릭 시 중복 토큰 알림 UI 숨김
  floatingControl.close();

  try {
    const original = formData.value.original?.trim() || formData.value.acronym.trim();
    const response = await tokenApi.create(
      formData.value.acronym,
      original,
      formData.value.meaning
    );
    ElMessage.success(response.data.message);
    // 폼 초기화
    formData.value = {
      acronym: "",
      original: "",
      meaning: "",
    };
    // 약어 입력 필드로 포커스 이동
    await nextTick();
    if (acronymInputRef.value) {
      acronymInputRef.value.focus();
    }
  } catch (error) {
    const errorMsg =
      error.response?.data?.error || "등록 중 오류가 발생했습니다.";
    ElMessage.error(errorMsg);
  } finally {
    isSubmitting.value = false;
  }
}

// 컴포넌트 언마운트 시 debounce 취소
onUnmounted(() => {
  debouncedSearch.cancel();
});
</script>

<style scoped>
.similar-tokens-card {
  position: fixed;
  right: 20px;
  bottom: 20px;
  width: 400px;
  max-height: 500px;
  overflow-y: auto;
  z-index: 1000;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}
</style>
