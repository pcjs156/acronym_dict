<template>
  <el-card style="margin-top: 20px">
    <template #header>
      <h4 style="margin: 0">
        가능한 해석 조합 ({{ filteredCombinations.length }}개)
      </h4>
    </template>
    <el-empty
      v-if="filteredCombinations.length === 0"
      description="가능한 해석 조합이 없습니다."
    />
    <el-table v-else :data="filteredCombinations" border style="width: 100%">
      <el-table-column
        v-for="(token, index) in parseTokens"
        :key="index"
        :label="token"
      >
        <template #default="{ row }">
          <span v-if="row[index] && row[index].id">
            <span v-if="showOriginal && row[index].original">
              ({{ row[index].original }})
            </span>
            <span v-if="showMeaning">{{ row[index].meaning }}</span>
            <span v-if="!showOriginal && !showMeaning">-</span>
          </span>
          <span v-else>-</span>
        </template>
      </el-table-column>
    </el-table>
  </el-card>
</template>

<script setup>
import { computed } from "vue";

const props = defineProps({
  parseTokens: {
    type: Array,
    default: () => [],
  },
  combinations: {
    type: Array,
    default: () => [],
  },
  enabledTokenIds: {
    type: Array,
    default: () => [],
  },
  showOriginal: {
    type: Boolean,
    default: true,
  },
  showMeaning: {
    type: Boolean,
    default: true,
  },
});

const filteredCombinations = computed(() => {
  if (props.enabledTokenIds.length === 0) {
    return props.combinations;
  }

  return props.combinations.filter((combination) => {
    return combination.every((token) => {
      if (!token || !token.id) {
        return true; // 빈 토큰은 포함
      }
      return props.enabledTokenIds.includes(String(token.id));
    });
  });
});
</script>
