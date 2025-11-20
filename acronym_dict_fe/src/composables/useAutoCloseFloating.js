import { ref } from "vue";

/**
 * 플로팅 UI의 표시/숨김을 제어하는 composable
 * 
 * @returns {Object} - isVisible, open, close
 */
export function useAutoCloseFloating() {
  const isVisible = ref(false);

  /**
   * 플로팅 UI를 엽니다
   */
  function open() {
    isVisible.value = true;
  }

  /**
   * 플로팅 UI를 닫습니다
   */
  function close() {
    isVisible.value = false;
  }

  return {
    isVisible,
    open,
    close,
  };
}
