<template>
  <tr>
    <td v-if="showApplyCheckbox">
      <el-checkbox
        :model-value="isEnabled"
        @change="$emit('toggle', token.id)"
      />
    </td>
    <td>
      <span v-if="!isEditing">{{ token.acronym }}</span>
      <el-input v-else v-model="editData.acronym" size="small" />
    </td>
    <td>
      <span v-if="!isEditing">{{ token.original || "" }}</span>
      <el-input v-else v-model="editData.original" size="small" />
    </td>
    <td>
      <span v-if="!isEditing">{{ token.meaning }}</span>
      <el-input v-else v-model="editData.meaning" size="small" />
    </td>
    <td>
      <el-button
        v-if="!isEditing"
        size="small"
        type="primary"
        @click="startEdit"
      >
        수정
      </el-button>
      <template v-else>
        <el-button size="small" type="success" @click="save">저장</el-button>
        <el-button size="small" @click="cancel">취소</el-button>
      </template>
      <el-button
        v-if="!isEditing"
        size="small"
        type="danger"
        :loading="isDeleting"
        @click="handleDelete"
      >
        삭제
      </el-button>
    </td>
  </tr>
</template>

<script setup>
import { ref } from "vue";
import { ElMessage, ElMessageBox } from "element-plus";
import { tokenApi } from "../services/api";

const props = defineProps({
  token: {
    type: Object,
    required: true,
  },
  showApplyCheckbox: {
    type: Boolean,
    default: false,
  },
  isEnabled: {
    type: Boolean,
    default: true,
  },
});

const emit = defineEmits(["updated", "deleted", "toggle"]);

const isEditing = ref(false);
const isDeleting = ref(false);
const editData = ref({
  acronym: "",
  original: "",
  meaning: "",
});

function startEdit() {
  editData.value = {
    acronym: props.token.acronym,
    original: props.token.original || "",
    meaning: props.token.meaning,
  };
  isEditing.value = true;
}

function cancel() {
  isEditing.value = false;
}

async function save() {
  // 필수 필드 검증
  if (!editData.value.acronym || !editData.value.acronym.trim()) {
    ElMessage.warning("약어를 입력해주세요.");
    return;
  }

  if (!editData.value.meaning || !editData.value.meaning.trim()) {
    ElMessage.warning("해석을 입력해주세요.");
    return;
  }

  try {
    const response = await tokenApi.update(
      props.token.id,
      editData.value.acronym,
      editData.value.original || null,
      editData.value.meaning
    );
    emit("updated", response.data.token);
    isEditing.value = false;
    ElMessage.success("수정되었습니다.");
  } catch (error) {
    ElMessage.error(
      error.response?.data?.error || "수정 중 오류가 발생했습니다."
    );
  }
}

async function handleDelete() {
  try {
    await ElMessageBox.confirm("정말 삭제하시겠습니까?", "삭제 확인", {
      confirmButtonText: "삭제",
      cancelButtonText: "취소",
      type: "warning",
    });

    isDeleting.value = true;
    try {
      await tokenApi.delete(props.token.id);
      emit("deleted", props.token.id);
      ElMessage.success("삭제되었습니다.");
    } catch (error) {
      ElMessage.error(
        error.response?.data?.error || "삭제 중 오류가 발생했습니다."
      );
    } finally {
      isDeleting.value = false;
    }
  } catch {
    // 사용자가 취소한 경우
  }
}
</script>
