<template>
  <div>
    <h1>약어 사전 - 검색 결과</h1>
    <el-button @click="goToMain" style="margin-bottom: 20px">
      메인으로 돌아가기
    </el-button>

    <SearchSection
      v-if="searchFields"
      :initial-fields="searchFields"
      @search="handleSearch"
      @reset="handleReset"
    />

    <el-divider />

    <el-card>
      <template #header>
        <div
          style="
            display: flex;
            justify-content: space-between;
            align-items: center;
          "
        >
          <h2 style="margin: 0">검색 결과</h2>
          <div style="display: flex; gap: 10px; align-items: center">
            <span>정렬:</span>
            <el-select
              v-model="localSortBy"
              style="width: 120px"
              @change="handleSortChange"
            >
              <el-option label="약어" value="acronym" />
              <el-option label="원문" value="original" />
              <el-option label="해석" value="meaning" />
            </el-select>
            <el-select
              v-model="localSortOrder"
              style="width: 100px"
              @change="handleSortChange"
            >
              <el-option label="오름차순" value="asc" />
              <el-option label="내림차순" value="desc" />
            </el-select>
          </div>
        </div>
      </template>
      <TokenList
        :tokens="tokens"
        @updated="handleTokenUpdated"
        @deleted="handleTokenDeleted"
      />
      <div
        v-if="total > 0"
        style="margin-top: 20px; display: flex; justify-content: center"
      >
        <el-pagination
          v-model:current-page="localCurrentPage"
          :page-size="50"
          :total="total"
          layout="total, prev, pager, next"
          @current-change="handlePageChange"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, watch } from "vue";
import SearchSection from "./SearchSection.vue";
import TokenList from "./TokenList.vue";
import { tokenApi } from "../services/api";
import { ElMessage } from "element-plus";

const props = defineProps({
  tokens: {
    type: Array,
    required: true,
  },
  searchFields: {
    type: Object,
    required: true,
  },
  total: {
    type: Number,
    default: 0,
  },
  currentPage: {
    type: Number,
    default: 1,
  },
  sortBy: {
    type: String,
    default: "acronym",
  },
  sortOrder: {
    type: String,
    default: "asc",
  },
});

const emit = defineEmits([
  "go-to-main",
  "search",
  "reset",
  "page-change",
  "sort-change",
]);

const localCurrentPage = ref(props.currentPage);
const localSortBy = ref(props.sortBy);
const localSortOrder = ref(props.sortOrder);

watch(
  () => props.currentPage,
  (newVal) => {
    localCurrentPage.value = newVal;
  }
);

watch(
  () => props.sortBy,
  (newVal) => {
    localSortBy.value = newVal;
  }
);

watch(
  () => props.sortOrder,
  (newVal) => {
    localSortOrder.value = newVal;
  }
);

function goToMain() {
  emit("go-to-main");
}

async function handleSearch(results, searchFields) {
  emit("search", results, searchFields);
}

function handleReset() {
  localCurrentPage.value = 1;
  emit("reset");
}

function handlePageChange(page) {
  localCurrentPage.value = page;
  emit("page-change", page);
}

function handleSortChange() {
  localCurrentPage.value = 1;
  emit("sort-change", localSortBy.value, localSortOrder.value);
}

function handleTokenUpdated() {
  // 검색 결과가 있으면 재검색 필요
  // 여기서는 간단히 처리하지 않고, 사용자가 다시 검색하도록 함
}

function handleTokenDeleted() {
  // 검색 결과가 있으면 재검색 필요
  // 여기서는 간단히 처리하지 않고, 사용자가 다시 검색하도록 함
}
</script>
