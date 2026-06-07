<template>
  <el-drawer
    :model-value="visible"
    :title="title"
    size="560px"
    append-to-body
    @close="emit('update:visible', false)"
  >
    <div class="history-drawer">
      <div v-if="subtitle" class="history-drawer__subtitle">{{ subtitle }}</div>

      <div class="history-drawer__toolbar">
        <div class="history-drawer__filters">
          <el-select
            v-model="filterStarred"
            placeholder="星标"
            clearable
            size="small"
            style="width: 110px"
          >
            <el-option label="仅星标" :value="true" />
            <el-option label="未星标" :value="false" />
          </el-select>
          <el-select
            v-if="availableModels.length > 1"
            v-model="filterModel"
            placeholder="模型"
            clearable
            size="small"
            style="width: 160px"
          >
            <el-option v-for="m in availableModels" :key="m" :label="m" :value="m" />
          </el-select>
        </div>
        <el-button text @click="emit('refresh')">刷新</el-button>
      </div>

      <div v-loading="loading" class="history-drawer__body">
        <el-empty
          v-if="!items.length"
          description="暂无历史记录"
        />
        <el-empty
          v-else-if="!filteredItems.length"
          description="没有符合筛选条件的记录"
        />

        <div v-else class="history-drawer__list">
          <article
            v-for="item in filteredItems"
            :key="item.id"
            class="history-card"
            :class="{ 'history-card--active': item.isActive }"
          >
            <div class="history-card__preview">
              <button
                class="history-card__star-btn"
                :class="{ 'history-card__star-btn--active': item.starred }"
                :title="item.starred ? '取消星标' : '添加星标'"
                @click.stop="emit('toggle-star', item)"
              >
                {{ item.starred ? '\u2605' : '\u2606' }}
              </button>
              <img
                v-if="mediaType === 'image' && item.previewUrl"
                :src="item.previewUrl"
                :alt="item.prompt || 'history preview'"
              />
              <video
                v-else-if="mediaType === 'video' && item.previewUrl"
                :src="item.previewUrl"
                controls
                playsinline
                preload="metadata"
              ></video>
              <div v-else class="history-card__empty-preview">无预览</div>
            </div>

            <div class="history-card__content">
              <div class="history-card__meta">
                <el-tag size="small" :type="item.isActive ? 'success' : 'info'">
                  {{ item.isActive ? '当前版本' : item.statusText }}
                </el-tag>
                <span class="history-card__time">{{ item.createdAtText }}</span>
              </div>

              <!-- 备注编辑态 -->
              <div v-if="editingNoteId === item.id" class="history-card__note-edit">
                <el-input
                  v-model="editingNoteText"
                  type="textarea"
                  :rows="2"
                  maxlength="500"
                  show-word-limit
                  placeholder="输入备注..."
                  size="small"
                />
                <div class="history-card__note-edit-actions">
                  <el-button size="small" @click="cancelNoteEdit()">取消</el-button>
                  <el-button type="primary" size="small" @click="confirmNoteEdit(item)">
                    保存
                  </el-button>
                </div>
              </div>
              <!-- 备注显示态 -->
              <div
                v-else-if="item.note"
                class="history-card__note"
                @click="startNoteEdit(item)"
              >
                {{ item.note }}
              </div>

              <div class="history-card__prompt">
                {{ item.prompt || '未记录提示词' }}
              </div>

              <div class="history-card__footer">
                <span class="history-card__model">{{ item.model || '未记录模型' }}</span>
                <div class="history-card__actions">
                  <el-button text size="small" @click="startNoteEdit(item)">
                    {{ item.note ? '编辑备注' : '添加备注' }}
                  </el-button>
                  <el-button
                    v-if="!item.isActive"
                    text
                    size="small"
                    type="danger"
                    :loading="deletingId === item.id"
                    @click="emit('delete', item)"
                  >
                    删除
                  </el-button>
                  <el-button
                    v-if="!item.isActive"
                    type="primary"
                    size="small"
                    :loading="selectingId === item.id"
                    @click="emit('select', item)"
                  >
                    使用此版本
                  </el-button>
                </div>
              </div>
            </div>
          </article>
        </div>
      </div>
    </div>
  </el-drawer>
</template>

<script setup>
  import { ref, computed } from 'vue'

  const props = defineProps({
    visible: { type: Boolean, default: false },
    title: { type: String, default: '历史记录' },
    subtitle: { type: String, default: '' },
    items: { type: Array, default: () => [] },
    loading: { type: Boolean, default: false },
    selectingId: { type: String, default: '' },
    deletingId: { type: String, default: '' },
    mediaType: {
      type: String,
      default: 'image',
      validator: (value) => ['image', 'video'].includes(value)
    }
  })

  const emit = defineEmits([
    'update:visible',
    'refresh',
    'select',
    'toggle-star',
    'update-note',
    'delete'
  ])

  const filterStarred = ref(null)
  const filterModel = ref('')
  const editingNoteId = ref('')
  const editingNoteText = ref('')

  const availableModels = computed(() => {
    const models = new Set()
    props.items.forEach((item) => {
      if (item.model) models.add(item.model)
    })
    return Array.from(models).sort()
  })

  const filteredItems = computed(() => {
    return props.items.filter((item) => {
      if (filterStarred.value !== null && item.starred !== filterStarred.value) return false
      if (filterModel.value && item.model !== filterModel.value) return false
      return true
    })
  })

  const startNoteEdit = (item) => {
    editingNoteId.value = item.id
    editingNoteText.value = item.note || ''
  }

  const cancelNoteEdit = () => {
    editingNoteId.value = ''
    editingNoteText.value = ''
  }

  const confirmNoteEdit = (item) => {
    emit('update-note', { ...item, newNote: editingNoteText.value })
    cancelNoteEdit()
  }
</script>

<style scoped>
  .history-drawer {
    display: flex;
    flex-direction: column;
    min-height: 100%;
  }

  .history-drawer__subtitle {
    margin-bottom: 12px;
    color: #5f6b85;
    font-size: 13px;
    line-height: 1.5;
  }

  .history-drawer__toolbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 12px;
    gap: 12px;
  }

  .history-drawer__filters {
    display: flex;
    gap: 8px;
  }

  .history-drawer__body {
    flex: 1;
    min-height: 240px;
  }

  .history-drawer__list {
    display: flex;
    flex-direction: column;
    gap: 14px;
  }

  .history-card {
    display: grid;
    grid-template-columns: 180px minmax(0, 1fr);
    gap: 14px;
    padding: 14px;
    border: 1px solid rgba(31, 49, 88, 0.12);
    border-radius: 18px;
    background: linear-gradient(
      180deg,
      rgba(255, 255, 255, 0.98),
      rgba(246, 249, 255, 0.95)
    );
  }

  .history-card--active {
    border-color: rgba(45, 170, 104, 0.5);
    box-shadow: inset 0 0 0 1px rgba(45, 170, 104, 0.18);
  }

  .history-card__preview {
    position: relative;
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 120px;
    border-radius: 14px;
    overflow: hidden;
    background: rgba(227, 234, 247, 0.7);
  }

  .history-card__preview img,
  .history-card__preview video {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }

  .history-card__empty-preview {
    color: #71809c;
    font-size: 13px;
  }

  .history-card__star-btn {
    position: absolute;
    top: 6px;
    left: 6px;
    z-index: 2;
    display: flex;
    align-items: center;
    justify-content: center;
    width: 28px;
    height: 28px;
    border: none;
    border-radius: 8px;
    background: rgba(255, 255, 255, 0.85);
    color: #a0aec0;
    font-size: 16px;
    cursor: pointer;
    transition: all 0.15s ease;
    backdrop-filter: blur(4px);
  }

  .history-card__star-btn:hover {
    background: rgba(255, 255, 255, 0.95);
    color: #eab308;
    transform: scale(1.1);
  }

  .history-card__star-btn--active {
    color: #eab308;
  }

  .history-card__content {
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .history-card__meta,
  .history-card__footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
  }

  .history-card__time,
  .history-card__model {
    color: #71809c;
    font-size: 12px;
  }

  .history-card__note {
    padding: 6px 10px;
    border-left: 3px solid rgba(59, 130, 246, 0.4);
    border-radius: 0 8px 8px 0;
    background: rgba(59, 130, 246, 0.06);
    color: #475569;
    font-size: 13px;
    line-height: 1.5;
    cursor: pointer;
    word-break: break-word;
    transition: background 0.15s ease;
  }

  .history-card__note:hover {
    background: rgba(59, 130, 246, 0.1);
  }

  .history-card__note-edit {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .history-card__note-edit-actions {
    display: flex;
    justify-content: flex-end;
    gap: 6px;
  }

  .history-card__prompt {
    color: #24314d;
    font-size: 14px;
    line-height: 1.6;
    word-break: break-word;
    display: -webkit-box;
    overflow: hidden;
    -webkit-line-clamp: 3;
    -webkit-box-orient: vertical;
  }

  .history-card__footer {
    flex-wrap: wrap;
  }

  .history-card__actions {
    display: flex;
    align-items: center;
    gap: 4px;
  }

  @media (max-width: 720px) {
    .history-card {
      grid-template-columns: 1fr;
    }
  }
</style>
