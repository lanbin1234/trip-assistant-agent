<script setup lang="ts">
import { message } from 'ant-design-vue'
import { useRouter } from 'vue-router'
import AppCard from '@/components/common/AppCard.vue'
import SectionHeader from '@/components/common/SectionHeader.vue'
import TripPlanForm from '@/components/planner/TripPlanForm.vue'
import { useTripPlanner } from '@/composables/useTripPlanner'

const router = useRouter()
const { formState, loading, fillExample, resetForm, submitPlan } = useTripPlanner()

async function handleSubmit(): Promise<void> {
  const loadingKey = 'trip-plan-loading'
  try {
    message.loading({ content: '正在生成旅行计划，请稍等...', key: loadingKey, duration: 0 })
    const result = await submitPlan()
    if (result.plans.length > 0) {
      message.success({ content: '旅行计划已生成，正在进入结果页', key: loadingKey })
    } else {
      message.info({ content: '结果已返回，当前未形成完整计划，正在进入详情页', key: loadingKey })
    }
    await router.push({
      name: 'result',
      params: {
        requestId: result.request_id,
      },
    })
  } catch (error) {
    message.destroy(loadingKey)
    message.error(error instanceof Error ? error.message : '生成旅行计划失败')
  }
}
</script>

<template>
  <div class="home-layout">
    <div class="left-column">
      <SectionHeader
        title="开始一次新的旅行规划"
        subtitle="填写出发地、目的地、日期和偏好，我们会生成一份适合直接参考的短途攻略。"
      />

      <AppCard title="旅行需求表单" subtitle="信息越清楚，结果通常越稳定。">
        <TripPlanForm
          v-model="formState"
          :loading="loading"
          @submit="handleSubmit"
          @reset="resetForm"
          @fill-example="fillExample"
        />
      </AppCard>
    </div>

    <div class="right-column">
      <AppCard title="填写建议" subtitle="先把最关键的几项定下来，会更容易出结果。">
        <div class="preview-list">
          <div class="preview-item subtle-card">
            <div class="preview-title">先定目的地和天数</div>
            <div class="preview-desc">当前版本更适合 1 到 3 天的短途旅行规划。</div>
          </div>
          <div class="preview-item subtle-card">
            <div class="preview-title">偏好不用选太多</div>
            <div class="preview-desc">2 到 3 个偏好通常就够了，结果会更集中。</div>
          </div>
          <div class="preview-item subtle-card">
            <div class="preview-title">预算可以先填大概值</div>
            <div class="preview-desc">预算是软参考，不会因为你少填一点就无法生成。</div>
          </div>
        </div>
      </AppCard>

      <AppCard title="示例输入" subtitle="可以先用这些句式试一遍，再按自己的需求调整。">
        <div class="example-box">
          <div class="example-label">示例 1</div>
          <div class="example-text">我想从广州去长沙玩 2 天，偏历史人文，预算 2500。</div>
        </div>
        <div class="example-box">
          <div class="example-label">示例 2</div>
          <div class="example-text">从杭州去苏州玩 3 天，节奏轻松一点，酒店希望靠地铁，想多吃本地美食。</div>
        </div>
      </AppCard>
    </div>
  </div>
</template>

<style scoped>
.home-layout {
  display: grid;
  grid-template-columns: minmax(0, 1.25fr) minmax(320px, 0.75fr);
  gap: 22px;
}

.preview-list {
  display: grid;
  gap: 12px;
}

.preview-item,
.example-box {
  padding: 16px;
  border-radius: 18px;
}

.preview-title {
  font-weight: 700;
}

.preview-desc,
.example-text {
  margin-top: 8px;
  color: var(--text-subtle);
  line-height: 1.8;
}

.example-label {
  color: var(--brand);
  font-size: 13px;
  font-weight: 700;
}

@media (max-width: 1024px) {
  .home-layout {
    grid-template-columns: 1fr;
  }
}
</style>
