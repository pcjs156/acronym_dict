<template>
  <el-empty v-if="tokens.length === 0" description="토큰이 없습니다." />
  <el-table v-else :data="tokens" border style="width: 100%">
    <el-table-column
      v-if="showApplyCheckbox"
      label="적용"
      width="80"
      align="center"
    >
      <template #default="{ row }">
        <el-checkbox
          :model-value="enabledTokenIds.includes(String(row.id))"
          @change="handleToggle(row.id)"
        />
      </template>
    </el-table-column>
    <el-table-column prop="acronym" label="약어" />
    <el-table-column prop="original" label="원문" />
    <el-table-column prop="meaning" label="해석" />
    <el-table-column label="작업" width="200">
      <template #default="{ row }">
        <TokenRowActions
          :token="row"
          @updated="handleUpdated"
          @deleted="handleDeleted"
        />
      </template>
    </el-table-column>
  </el-table>
</template>

<script setup>
import { defineProps, defineEmits } from "vue";
import TokenRowActions from "./TokenRowActions.vue";

const props = defineProps({
  tokens: {
    type: Array,
    default: () => [],
  },
  showApplyCheckbox: {
    type: Boolean,
    default: false,
  },
  enabledTokenIds: {
    type: Array,
    default: () => [],
  },
});

const emit = defineEmits(["updated", "deleted", "toggle"]);

function handleUpdated(token) {
  emit("updated", token);
}

function handleDeleted(tokenId) {
  emit("deleted", tokenId);
}

function handleToggle(tokenId) {
  emit("toggle", tokenId);
}
</script>
