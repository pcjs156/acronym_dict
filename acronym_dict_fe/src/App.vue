<template>
  <div>
    <SearchResultsPage
      v-if="showSearchResults"
      :tokens="searchResults"
      :search-fields="currentSearchFields"
      :total="searchTotal"
      :current-page="currentPage"
      :sort-by="sortBy"
      :sort-order="sortOrder"
      @go-to-main="goToMain"
      @search="handleSearch"
      @reset="handleSearchReset"
      @page-change="handlePageChange"
      @sort-change="handleSortChange"
    />

    <div v-else>
      <h1>약어 사전</h1>

      <SearchSection @search="handleSearch" @reset="handleSearchReset" />

      <el-divider />

      <RegisterSection />

      <el-divider />

      <ParseSection />
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from "vue";
import SearchSection from "./components/SearchSection.vue";
import RegisterSection from "./components/RegisterSection.vue";
import ParseSection from "./components/ParseSection.vue";
import SearchResultsPage from "./components/SearchResultsPage.vue";
import { tokenApi } from "./services/api";
import { ElMessage } from "element-plus";

const searchResults = ref([]);
const currentSearchFields = ref(null);
const hasSearched = ref(false);
const searchTotal = ref(0);
const currentPage = ref(1);
const sortBy = ref("acronym");
const sortOrder = ref("asc");
const currentSearchParams = ref(null);

const showSearchResults = computed(() => {
  return hasSearched.value;
});

async function performSearch(
  searchParams,
  page = 1,
  sortByValue = "acronym",
  sortOrderValue = "asc"
) {
  try {
    const response = await tokenApi.search(
      searchParams,
      page,
      50,
      sortByValue,
      sortOrderValue
    );
    searchResults.value = response.data.results;
    searchTotal.value = response.data.total;
    currentPage.value = response.data.page;
    sortBy.value = sortByValue;
    sortOrder.value = sortOrderValue;
    currentSearchParams.value = searchParams;
    hasSearched.value = true;
  } catch (error) {
    ElMessage.error(
      error.response?.data?.error || "검색 중 오류가 발생했습니다."
    );
  }
}

async function handleSearch(results, searchFields) {
  // SearchSection에서 이미 검색이 완료된 경우 (하위 호환성)
  if (results && Array.isArray(results)) {
    searchResults.value = results;
    currentSearchFields.value = searchFields;
    hasSearched.value = true;
    // 전체 개수는 알 수 없으므로 results.length로 설정
    searchTotal.value = results.length;
    currentPage.value = 1;
  } else {
    // SearchSection에서 검색 파라미터만 전달된 경우
    const searchParams = buildSearchParams(searchFields);
    await performSearch(searchParams, 1, sortBy.value, sortOrder.value);
    currentSearchFields.value = searchFields;
  }
}

function buildSearchParams(searchFields) {
  if (searchFields.globalSearch) {
    return {
      global_search: true,
    };
  }

  return {
    global_search: false,
    acronym_use: searchFields.acronym?.use || false,
    acronym_term: searchFields.acronym?.term || "",
    acronym_match: searchFields.acronym?.match || "partial",
    original_use: searchFields.original?.use || false,
    original_term: searchFields.original?.term || "",
    original_match: searchFields.original?.match || "partial",
    meaning_use: searchFields.meaning?.use || false,
    meaning_term: searchFields.meaning?.term || "",
    meaning_match: searchFields.meaning?.match || "partial",
  };
}

async function handlePageChange(page) {
  if (currentSearchParams.value) {
    await performSearch(
      currentSearchParams.value,
      page,
      sortBy.value,
      sortOrder.value
    );
  }
}

async function handleSortChange(sortByValue, sortOrderValue) {
  if (currentSearchParams.value) {
    await performSearch(
      currentSearchParams.value,
      1,
      sortByValue,
      sortOrderValue
    );
  }
}

function handleSearchReset() {
  searchResults.value = [];
  currentSearchFields.value = null;
  hasSearched.value = false;
  searchTotal.value = 0;
  currentPage.value = 1;
  sortBy.value = "acronym";
  sortOrder.value = "asc";
  currentSearchParams.value = null;
}

function goToMain() {
  searchResults.value = [];
  currentSearchFields.value = null;
  hasSearched.value = false;
  searchTotal.value = 0;
  currentPage.value = 1;
  sortBy.value = "acronym";
  sortOrder.value = "asc";
  currentSearchParams.value = null;
}
</script>
