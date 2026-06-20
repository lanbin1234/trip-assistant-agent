<script setup lang="ts">
import type { FormInstance, Rule } from 'ant-design-vue/es/form'
import type { Dayjs } from 'dayjs'
import dayjs from 'dayjs'
import { message } from 'ant-design-vue'
import { ref } from 'vue'
import type { TripPlanRequest } from '@/types/api'
import BudgetInput from '@/components/planner/BudgetInput.vue'
import PreferenceSelector from '@/components/planner/PreferenceSelector.vue'

const formModel = defineModel<TripPlanRequest>({ required: true })

defineProps<{
  loading: boolean
}>()

const emit = defineEmits<{
  submit: []
  reset: []
  fillExample: []
}>()

const formRef = ref<FormInstance>()

const preferenceOptions = ['历史人文', '本地美食', '自然风景', '亲子休闲', '夜游体验', '拍照出片']
const paceOptions = ['轻松', '综合', '高效']
const hotelOptions = ['近地铁', '核心商圈', '近景点', '高铁站方便']

const rules: Record<string, Rule[]> = {
  origin: [{ required: true, message: '请输入出发地' }],
  destination: [{ required: true, message: '请输入目的地' }],
  departure_date: [{ required: true, message: '请选择出发日期' }],
  days: [
    { required: true, type: 'number', message: '请输入游玩天数' },
    { type: 'number', min: 1, max: 3, message: '当前版本仅支持 1 到 3 天短时攻略' },
  ],
}

async function handleSubmit(): Promise<void> {
  try {
    await formRef.value?.validate()
    emit('submit')
  } catch {
    message.warning('请先把必填项填写完整，再生成方案。')
  }
}

function disablePastDate(current: Dayjs): boolean {
  return current.isBefore(dayjs().startOf('day'))
}
</script>

<template>
  <a-form ref="formRef" layout="vertical" :model="formModel" :rules="rules">
    <div class="form-grid">
      <a-form-item label="出发地" name="origin">
        <a-input v-model:value="formModel.origin" size="large" placeholder="例如 广州" />
      </a-form-item>

      <a-form-item label="目的地" name="destination">
        <a-input v-model:value="formModel.destination" size="large" placeholder="例如 长沙" />
      </a-form-item>
    </div>

    <div class="form-grid">
      <a-form-item label="出发日期" name="departure_date">
        <a-date-picker
          v-model:value="formModel.departure_date"
          value-format="YYYY-MM-DD"
          style="width: 100%"
          size="large"
          :disabled-date="disablePastDate"
          :input-read-only="true"
        />
      </a-form-item>

      <a-form-item label="游玩天数" name="days">
        <a-input-number v-model:value="formModel.days" :min="1" :max="3" style="width: 100%" size="large" />
      </a-form-item>
    </div>

    <a-form-item label="总预算">
      <BudgetInput v-model="formModel.budget" />
    </a-form-item>

    <a-form-item label="旅行偏好">
      <PreferenceSelector v-model="formModel.preferences" :options="preferenceOptions" />
    </a-form-item>

    <div class="form-grid">
      <a-form-item label="行程节奏">
        <a-radio-group v-model:value="formModel.pace" button-style="solid">
          <a-radio-button v-for="item in paceOptions" :key="item" :value="item">
            {{ item }}
          </a-radio-button>
        </a-radio-group>
      </a-form-item>

      <a-form-item label="酒店位置偏好">
        <a-select v-model:value="formModel.hotel_location_preference" size="large" placeholder="选择更偏好的位置">
          <a-select-option v-for="item in hotelOptions" :key="item" :value="item">
            {{ item }}
          </a-select-option>
        </a-select>
      </a-form-item>
    </div>

    <div class="action-row">
      <a-space wrap>
        <a-button type="primary" size="large" :loading="loading" @click="handleSubmit">
          生成旅行计划
        </a-button>
        <a-button size="large" @click="emit('fillExample')">填入示例</a-button>
        <a-button size="large" @click="emit('reset')">清空重填</a-button>
      </a-space>
      <div class="hint-text">当前版本支持 1 到 3 天短途攻略。示例：我想从广州去长沙玩 2 天，偏历史人文，预算 2500。</div>
    </div>
  </a-form>
</template>

<style scoped>
.form-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
}

.action-row {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.hint-text {
  color: var(--text-subtle);
  font-size: 13px;
}

@media (max-width: 780px) {
  .form-grid {
    grid-template-columns: 1fr;
  }
}
</style>
