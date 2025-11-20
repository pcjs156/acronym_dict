<template>
  <el-card>
    <template #header>
      <h2 style="margin: 0">약어 검색</h2>
    </template>
    <el-form @submit.prevent="handleSearch">
      <template v-if="!globalSearch">
        <el-form-item label="약어">
          <el-checkbox
            v-model="searchFields.acronym.use"
            @change="handleFieldToggle('acronym')"
          />
          <el-input
            v-model="searchFields.acronym.term"
            :disabled="!searchFields.acronym.use"
            placeholder="약어 입력"
            style="width: 200px; margin-left: 10px"
          />
          <el-radio-group
            v-model="searchFields.acronym.match"
            :disabled="!searchFields.acronym.use"
            style="margin-left: 10px"
          >
            <el-radio value="exact">일치</el-radio>
            <el-radio value="partial">포함</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="원문">
          <el-checkbox
            v-model="searchFields.original.use"
            @change="handleFieldToggle('original')"
          />
          <el-input
            v-model="searchFields.original.term"
            :disabled="!searchFields.original.use"
            placeholder="원문 입력"
            style="width: 200px; margin-left: 10px"
          />
          <el-radio-group
            v-model="searchFields.original.match"
            :disabled="!searchFields.original.use"
            style="margin-left: 10px"
          >
            <el-radio value="exact">일치</el-radio>
            <el-radio value="partial">포함</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="해석">
          <el-checkbox
            v-model="searchFields.meaning.use"
            @change="handleFieldToggle('meaning')"
          />
          <el-input
            v-model="searchFields.meaning.term"
            :disabled="!searchFields.meaning.use"
            placeholder="해석 입력"
            style="width: 200px; margin-left: 10px"
          />
          <el-radio-group
            v-model="searchFields.meaning.match"
            :disabled="!searchFields.meaning.use"
            style="margin-left: 10px"
          >
            <el-radio value="exact">일치</el-radio>
            <el-radio value="partial">포함</el-radio>
          </el-radio-group>
        </el-form-item>
      </template>
      <el-form-item v-if="!globalSearch">
        <el-button type="primary" @click="handleSearch">검색</el-button>
        <el-button @click="handleGlobalSearch">전체검색</el-button>
        <el-button @click="handleReset">초기화</el-button>
      </el-form-item>
      <el-form-item v-else>
        <el-button @click="handleSwitchToNormalSearch"
          >일반검색으로 전환</el-button
        >
      </el-form-item>
    </el-form>
  </el-card>
</template>

<script setup>
import { ref, watch } from "vue";
import { ElMessage } from "element-plus";
import { tokenApi } from "../services/api";

const props = defineProps({
  initialFields: {
    type: Object,
    default: null,
  },
});

const emit = defineEmits(["search", "reset"]);

const getDefaultFields = () => ({
  acronym: {
    use: false,
    term: "",
    match: "partial",
  },
  original: {
    use: false,
    term: "",
    match: "partial",
  },
  meaning: {
    use: false,
    term: "",
    match: "partial",
  },
});

const searchFields = ref(
  props.initialFields ? { ...props.initialFields } : getDefaultFields()
);

const globalSearch = ref(props.initialFields?.globalSearch || false);

watch(
  () => props.initialFields,
  (newFields) => {
    if (newFields) {
      searchFields.value = { ...newFields };
      globalSearch.value = newFields.globalSearch || false;
    } else {
      searchFields.value = getDefaultFields();
      globalSearch.value = false;
    }
  },
  { deep: true }
);

async function handleGlobalSearch() {
  globalSearch.value = true;
  // 전체검색 모드로 전환 시 모든 필드 비활성화
  searchFields.value.acronym.use = false;
  searchFields.value.acronym.term = "";
  searchFields.value.original.use = false;
  searchFields.value.original.term = "";
  searchFields.value.meaning.use = false;
  searchFields.value.meaning.term = "";

  // 전체검색 실행
  const searchParams = {
    global_search: true,
  };

  try {
    const response = await tokenApi.search(searchParams);
    emit("search", response.data.results, {
      ...searchFields.value,
      globalSearch: true,
    });
  } catch (error) {
    ElMessage.error(
      error.response?.data?.error || "검색 중 오류가 발생했습니다."
    );
  }
}

function handleFieldToggle(field) {
  if (!searchFields.value[field].use) {
    searchFields.value[field].term = "";
  }
}

async function handleSearch() {
  // 일반 검색 모드
  globalSearch.value = false;

  const hasActiveField = Object.values(searchFields.value).some(
    (field) => field.use && field.term.trim()
  );

  if (!hasActiveField) {
    ElMessage.warning("검색 필드를 최소 1개 선택하고 검색어를 입력해주세요.");
    return;
  }

  const searchParams = {
    global_search: false,
    acronym_use: searchFields.value.acronym.use,
    acronym_term: searchFields.value.acronym.term,
    acronym_match: searchFields.value.acronym.match,
    original_use: searchFields.value.original.use,
    original_term: searchFields.value.original.term,
    original_match: searchFields.value.original.match,
    meaning_use: searchFields.value.meaning.use,
    meaning_term: searchFields.value.meaning.term,
    meaning_match: searchFields.value.meaning.match,
  };

  try {
    const response = await tokenApi.search(searchParams);
    emit("search", response.data.results, {
      ...searchFields.value,
      globalSearch: false,
    });
  } catch (error) {
    ElMessage.error(
      error.response?.data?.error || "검색 중 오류가 발생했습니다."
    );
  }
}

function handleReset() {
  globalSearch.value = false;
  searchFields.value = {
    acronym: { use: false, term: "", match: "partial" },
    original: { use: false, term: "", match: "partial" },
    meaning: { use: false, term: "", match: "partial" },
  };
  emit("reset");
}

function handleSwitchToNormalSearch() {
  globalSearch.value = false;
}
</script>
