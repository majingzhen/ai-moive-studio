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
        <el-radio-group
          :model-value="activeFilter"
          size="small"
          @update:model-value="emit('filter-change', $event)"
        >
          <el-radio-button value="all">全部</el-radio-button>
          <el-radio-button value="starred">收藏</el-radio-button>
          <el-radio-button value="noted">有备注</el-radio-button>
        </el-radio-group>
        <el-button text @click="emit('refresh')">刷新</el-button>
      </div>

      <div v-loading="loading" class="history-drawer__body">
        <el-empty v-if="!items.length" description="暂无记录" />

        <div v-else class="history-drawer__list">
          <article
            v-for="item in items"
            :key="item.id"
            class="history-card"
            :class="{ 'history-card--active': item.isActive }"
          >
            <button
              class="history-card__star"
              :class="{ 'history-card__star--active': item.isStarred }"
              :disabled="starringId === item.id"
              :title="item.isStarred ? '取消收藏' : '收藏'"
              @click.stop="emit('toggle-star', item)"
            >
              <svg viewBox="0 0 24 24" width="18" height="18" fill="currentColor">
                <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z" />
              </svg>
            </button>

            <div class="history-card__preview">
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

              <div class="history-card__prompt">
                {{ item.prompt || '未记录提示词' }}
              </div>

              <div class="history-card__note">
                <el-input
                  v-model="noteDrafts[item.id]"
                  size="small"
                  placeholder="添加备注..."
                  maxlength="500"
                  clearable
                  @focus="initNoteDraft(item)"
                  @blur="commitNote(item)"
                  @keyup.enter="commitNote(item)"
                />
              </div>

              <div class="history-card__footer">
                <span class="history-card__model">{{
                  item.model || '未记录模型'
                }}</span>
                <div class="history-card__actions">
                  <el-tooltip
                    :content="item.isActive ? '当前版本不可删除' : '删除此版本'"
                    placement="top"
                  >
                    <el-button
                      text
                      size="small"
                      :disabled="item.isActive"
                      :loading="deletingId === item.id"
                      class="history-card__delete-btn"
                      @click.stop="handleDelete(item)"
                    >
                      <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
                        <path d="M6 19c0 1.1.9 2 2 2h8c1.1 0 2-.9 2-2V7H6v12zM19 4h-3.5l-1-1h-5l-1 1H5v2h14V4z" />
                      </svg>
                    </el-button>
                  </el-tooltip>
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
  import { reactive } from 'vue'
  import { ElMessageBox, ElMessage } from 'element-plus'

  const props = defineProps({
    visible: { type: Boolean, default: false },
    title: { type: String, default: '历史记录' },
    subtitle: { type: String, default: '' },
    items: { type: Array, default: () => [] },
    loading: { type: Boolean, default: false },
    selectingId: { type: String, default: '' },
    activeFilter: { type: String, default: 'all' },
    starringId: { type: String, default: '' },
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
    'delete',
    'filter-change'
  ])

  const noteDrafts = reactive({})

  const initNoteDraft = (item) => {
    if (noteDrafts[item.id] === undefined) {
      noteDrafts[item.id] = item.note || ''
    }
  }

  const commitNote = (item) => {
    const current = noteDrafts[item.id] ?? ''
    const original = item.note || ''
    if (current !== original) {
      emit('update-note', item, current)
    }
  }

  const handleDelete = async (item) => {
    if (item.isActive) return
    try {
      await ElMessageBox.confirm('确定要删除这个版本吗？此操作不可撤销。', '确认删除', {
        confirmButtonText: '删除',
        cancelButtonText: '取消',
        type: 'warning'
      })
      emit('delete', item)
    } catch {
      // user cancelled
    }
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
    position: relative;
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

  .history-card__star {
    position: absolute;
    top: 8px;
    right: 8px;
    z-index: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    width: 32px;
    height: 32px;
    border: none;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.85);
    color: #c0c4cc;
    cursor: pointer;
    transition: color 0.2s, background 0.2s, transform 0.15s;
    backdrop-filter: blur(4px);
  }

  .history-card__star:hover {
    color: #e6a23c;
    background: rgba(255, 255, 255, 1);
    transform: scale(1.1);
  }

  .history-card__star--active {
    color: #e6a23c;
  }

  .history-card__star--active:hover {
    color: #c0c4cc;
  }

  .history-card__star:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  .history-card__preview {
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

  .history-card__content {
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .history-card__meta,
  .history-card__footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
  }

  .history-card__actions {
    display: flex;
    align-items: center;
    gap: 4px;
  }

  .history-card__time,
  .history-card__model {
    color: #71809c;
    font-size: 12px;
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

  .history-card__note {
    margin-top: -2px;
  }

  .history-card__delete-btn {
    color: #909399;
  }

  .history-card__delete-btn:hover:not(:disabled) {
    color: #f56c6c;
  }

  .history-card__delete-btn:disabled {
    color: #c0c4cc;
    cursor: not-allowed;
  }

  @media (max-width: 720px) {
    .history-card {
      grid-template-columns: 1fr;
    }
  }
</style>
