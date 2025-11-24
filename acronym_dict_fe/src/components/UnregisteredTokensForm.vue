<template>
  <el-card v-if="unregisteredTokens.length > 0" style="margin-top: 20px">
    <template #header>
      <h4 style="margin: 0">등록되지 않은 약어 일괄 등록</h4>
    </template>
    <el-table :data="tableData" border style="width: 100%">
      <el-table-column label="선택" width="80" align="center">
        <template #default="{ row }">
          <el-checkbox
            v-model="selectedTokens[row.index]"
            @change="handleToggle(row.index)"
          />
        </template>
      </el-table-column>
      <el-table-column label="약어" width="150">
        <template #default="{ row }">
          <el-input :value="row.token" readonly disabled />
        </template>
      </el-table-column>
      <el-table-column label="원문">
        <template #default="{ row }">
          <el-input
            v-model="formData[row.index].original"
            :disabled="!selectedTokens[row.index]"
            placeholder="원문 입력(생략 시 약어와 동일)"
          />
        </template>
      </el-table-column>
      <el-table-column label="해석">
        <template #default="{ row }">
          <el-input
            v-model="formData[row.index].meaning"
            :disabled="!selectedTokens[row.index]"
            placeholder="해석 입력"
          />
        </template>
      </el-table-column>
    </el-table>
    <div style="margin-top: 20px">
      <el-button
        type="primary"
        :loading="isSubmitting"
        :disabled="!hasSelected"
        @click="handleBatchRegister"
      >
        일괄 등록
      </el-button>
    </div>
  </el-card>
</template>

<script setup>
import { ref, computed, watch } from "vue";
import { ElMessage } from "element-plus";
import { tokenApi } from "../services/api";

const props = defineProps({
  unregisteredTokens: {
    type: Array,
    default: () => [],
  },
  word: {
    type: String,
    default: "",
  },
});

const emit = defineEmits(["registered"]);

const selectedTokens = ref({});
const formData = ref({});
const isSubmitting = ref(false);

const tableData = computed(() => {
  return props.unregisteredTokens.map((token, index) => ({
    token,
    index,
  }));
});

// 초기화
watch(
  () => props.unregisteredTokens,
  (tokens) => {
    selectedTokens.value = {};
    formData.value = {};
    tokens.forEach((token, index) => {
      selectedTokens.value[index] = false;
      formData.value[index] = {
        original: "",
        meaning: "",
      };
    });
  },
  { immediate: true }
);

const hasSelected = computed(() => {
  return Object.values(selectedTokens.value).some((selected) => selected);
});

function handleToggle(index) {
  if (!selectedTokens.value[index]) {
    formData.value[index].original = "";
    formData.value[index].meaning = "";
  }
}

async function handleBatchRegister() {
  const tokensToRegister = [];

  props.unregisteredTokens.forEach((token, index) => {
    if (selectedTokens.value[index]) {
      const original = formData.value[index].original?.trim() || token;
      const meaning = formData.value[index].meaning?.trim();

      if (token && meaning) {
        tokensToRegister.push({
          acronym: token,
          original,
          meaning,
        });
      }
    }
  });

  if (tokensToRegister.length === 0) {
    ElMessage.warning("등록할 항목이 없습니다. 약어와 해석을 입력해주세요.");
    return;
  }

  isSubmitting.value = true;

  try {
    const response = await tokenApi.batchRegister(tokensToRegister, props.word);
    ElMessage.success(response.data.message);

    // 등록 성공 후 재검색
    if (response.data.parse_result) {
      emit("registered", response.data.parse_result);
    } else {
      emit("registered");
    }
  } catch (error) {
    const errorMsg =
      error.response?.data?.error || "등록 중 오류가 발생했습니다.";
    ElMessage.error(errorMsg);
  } finally {
    isSubmitting.value = false;
  }
}
</script>
