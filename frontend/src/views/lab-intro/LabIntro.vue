<template>
  <div class="lab-intro-container">
    <div class="page-header">
      <h2 class="page-title">实验室介绍</h2>
      <el-button v-if="userStore.isTeacher || userStore.isAdmin" type="primary" @click="handleManage">
        <el-icon><Setting /></el-icon>
        管理
      </el-button>
    </div>

    <el-tabs v-model="activeTab" class="intro-tabs">
      <el-tab-pane label="实验室概况" name="overview">
        <div v-if="currentProfile" class="overview-section">
          <el-card class="profile-card">
            <template #header>
              <div class="card-header">
                <div class="lab-basic-info">
                  <div class="lab-logo" v-if="currentProfile.logo_url">
                    <img :src="currentProfile.logo_url" :alt="currentProfile.name" />
                  </div>
                  <div class="lab-logo-placeholder" v-else>
                    <el-icon :size="48"><OfficeBuilding /></el-icon>
                  </div>
                  <div class="lab-info-text">
                    <h2 class="lab-name">{{ currentProfile.name }}</h2>
                    <p class="lab-name-en" v-if="currentProfile.name_en">{{ currentProfile.name_en }}</p>
                    <div class="lab-tags">
                      <el-tag v-if="currentProfile.established_year" type="info">
                        成立于 {{ currentProfile.established_year }} 年
                      </el-tag>
                      <el-tag v-if="currentProfile.director" type="primary">
                        {{ currentProfile.director_title || '主任' }}：{{ currentProfile.director }}
                      </el-tag>
                    </div>
                  </div>
                </div>
              </div>
            </template>
            
            <div class="profile-content">
              <div class="info-grid">
                <div class="info-item" v-if="currentProfile.location || currentProfile.building || currentProfile.room">
                  <div class="info-icon">
                    <el-icon :size="20"><Location /></el-icon>
                  </div>
                  <div class="info-detail">
                    <label>地理位置</label>
                    <span>{{ currentProfile.location || '' }} {{ currentProfile.building || '' }} {{ currentProfile.room || '' }}</span>
                  </div>
                </div>
                <div class="info-item" v-if="currentProfile.contact_email">
                  <div class="info-icon">
                    <el-icon :size="20"><Message /></el-icon>
                  </div>
                  <div class="info-detail">
                    <label>联系邮箱</label>
                    <span>{{ currentProfile.contact_email }}</span>
                  </div>
                </div>
                <div class="info-item" v-if="currentProfile.contact_phone">
                  <div class="info-icon">
                    <el-icon :size="20"><Phone /></el-icon>
                  </div>
                  <div class="info-detail">
                    <label>联系电话</label>
                    <span>{{ currentProfile.contact_phone }}</span>
                  </div>
                </div>
              </div>

              <div class="section" v-if="currentProfile.introduction">
                <h4 class="section-title">
                  <el-icon><Document /></el-icon>
                  实验室简介
                </h4>
                <div class="section-content" v-html="formatText(currentProfile.introduction)"></div>
              </div>

              <div class="section" v-if="currentProfile.mission">
                <h4 class="section-title">
                  <el-icon><Aim /></el-icon>
                  使命
                </h4>
                <div class="section-content" v-html="formatText(currentProfile.mission)"></div>
              </div>

              <div class="section" v-if="currentProfile.vision">
                <h4 class="section-title">
                  <el-icon><Star /></el-icon>
                  愿景
                </h4>
                <div class="section-content" v-html="formatText(currentProfile.vision)"></div>
              </div>

              <div class="section" v-if="currentProfile.history">
                <h4 class="section-title">
                  <el-icon><Clock /></el-icon>
                  发展历程
                </h4>
                <div class="section-content" v-html="formatText(currentProfile.history)"></div>
              </div>

              <div class="section" v-if="currentProfile.facilities">
                <h4 class="section-title">
                  <el-icon><Cpu /></el-icon>
                  实验设施
                </h4>
                <div class="section-content" v-html="formatText(currentProfile.facilities)"></div>
              </div>
            </div>
          </el-card>
        </div>
        <el-empty v-else description="暂无实验室信息" />
      </el-tab-pane>

      <el-tab-pane label="教师团队" name="teachers">
        <div class="teachers-section">
          <el-row :gutter="20">
            <el-col :xs="24" :sm="12" :md="8" :lg="6" v-for="teacher in teachers" :key="teacher.id">
              <el-card class="teacher-card" shadow="hover">
                <div class="teacher-header">
                  <el-avatar :size="80" class="teacher-avatar">
                    <template v-if="teacher.avatar_url">
                      <img :src="teacher.avatar_url" :alt="teacher.name" />
                    </template>
                    <template v-else>
                      {{ teacher.name.charAt(0) }}
                    </template>
                  </el-avatar>
                </div>
                <div class="teacher-info">
                  <h3 class="teacher-name">{{ teacher.name }}</h3>
                  <p class="teacher-name-en" v-if="teacher.name_en">{{ teacher.name_en }}</p>
                  <el-tag type="primary" size="small" v-if="teacher.title">{{ teacher.title }}</el-tag>
                  <el-tag type="info" size="small" v-if="teacher.position" style="margin-left: 8px">{{ teacher.position }}</el-tag>
                </div>
                <div class="teacher-detail" v-if="teacher.research_interests">
                  <div class="detail-item">
                    <label>研究方向：</label>
                    <span>{{ teacher.research_interests }}</span>
                  </div>
                </div>
                <div class="teacher-detail" v-if="teacher.email || teacher.phone || teacher.office">
                  <div class="detail-item" v-if="teacher.email">
                    <el-icon><Message /></el-icon>
                    <span>{{ teacher.email }}</span>
                  </div>
                  <div class="detail-item" v-if="teacher.phone">
                    <el-icon><Phone /></el-icon>
                    <span>{{ teacher.phone }}</span>
                  </div>
                  <div class="detail-item" v-if="teacher.office">
                    <el-icon><Location /></el-icon>
                    <span>{{ teacher.office }}</span>
                  </div>
                </div>
                <el-button type="primary" text @click="showTeacherDetail(teacher)">
                  查看详情
                </el-button>
              </el-card>
            </el-col>
          </el-row>
          <el-empty v-if="teachers.length === 0" description="暂无教师信息" />
        </div>
      </el-tab-pane>

      <el-tab-pane label="研究方向" name="directions">
        <div class="directions-section">
          <el-row :gutter="20">
            <el-col :xs="24" :sm="12" :md="8" v-for="direction in researchDirections" :key="direction.id">
              <el-card class="direction-card" shadow="hover">
                <div class="direction-icon">
                  <el-icon :size="40" v-if="direction.icon">
                    <component :is="getIconComponent(direction.icon)" />
                  </el-icon>
                  <el-icon :size="40" v-else>
                    <MagicStick />
                  </el-icon>
                </div>
                <h3 class="direction-name">{{ direction.name }}</h3>
                <p class="direction-name-en" v-if="direction.name_en">{{ direction.name_en }}</p>
                <div class="direction-desc" v-if="direction.description">
                  {{ direction.description }}
                </div>
                <div class="direction-tags" v-if="direction.key_technologies">
                  <el-tag v-for="tech in splitTags(direction.key_technologies)" :key="tech" size="small" type="info" style="margin: 4px">
                    {{ tech }}
                  </el-tag>
                </div>
              </el-card>
            </el-col>
          </el-row>
          <el-empty v-if="researchDirections.length === 0" description="暂无研究方向信息" />
        </div>
      </el-tab-pane>

      <el-tab-pane label="研究成果" name="achievements">
        <div class="achievements-section">
          <template v-if="achievements.length > 0">
            <div v-for="(items, type) in groupedAchievements" :key="type" class="achievement-type-section">
              <el-divider>
                <el-tag :type="getAchievementType(type)" size="large">
                  {{ getAchievementTypeName(type) }} ({{ items.length }})
                </el-tag>
              </el-divider>
              
              <el-timeline>
                <el-timeline-item
                  v-for="achievement in items"
                  :key="achievement.id"
                  :type="getAchievementType(achievement.type)"
                  :timestamp="formatDate(achievement.publication_date)"
                  placement="top"
                >
                  <el-card class="achievement-card" shadow="hover">
                    <div class="achievement-header">
                      <h4 class="achievement-title">{{ achievement.title }}</h4>
                      <el-tag :type="getAchievementType(achievement.type)" size="small">
                        {{ getAchievementTypeName(achievement.type) }}
                      </el-tag>
                    </div>
                    <div class="achievement-authors" v-if="achievement.authors">
                      <el-icon><User /></el-icon>
                      <span>{{ achievement.authors }}</span>
                    </div>
                    <div class="achievement-publication" v-if="achievement.publication || achievement.journal">
                      <el-icon><Document /></el-icon>
                      <span>{{ achievement.publication || achievement.journal }}</span>
                      <span v-if="achievement.volume" class="detail">, Vol.{{ achievement.volume }}</span>
                      <span v-if="achievement.issue" class="detail">, No.{{ achievement.issue }}</span>
                      <span v-if="achievement.pages" class="detail">, pp.{{ achievement.pages }}</span>
                    </div>
                    <div class="achievement-citations" v-if="achievement.citations && achievement.citations > 0">
                      <el-icon><DataAnalysis /></el-icon>
                      <span>引用次数：<strong>{{ achievement.citations }}</strong> 次</span>
                    </div>
                    <div class="achievement-patent" v-if="achievement.type === 'patent' && achievement.patent_number">
                      <el-icon><Collection /></el-icon>
                      <span>专利号：{{ achievement.patent_number }}</span>
                    </div>
                    <div class="achievement-project" v-if="achievement.type === 'project' && (achievement.project_number || achievement.funding_amount || achievement.funding_source)">
                      <el-icon><Coin /></el-icon>
                      <span v-if="achievement.project_number">项目编号：{{ achievement.project_number }}</span>
                      <span v-if="achievement.funding_amount" style="margin-left: 16px">经费：{{ achievement.funding_amount }}万元</span>
                      <span v-if="achievement.funding_source" style="margin-left: 16px">来源：{{ achievement.funding_source }}</span>
                    </div>
                    <div class="achievement-abstract" v-if="achievement.abstract">
                      <label>摘要：</label>
                      <span>{{ achievement.abstract }}</span>
                    </div>
                    <div class="achievement-keywords" v-if="achievement.keywords">
                      <el-tag v-for="kw in splitTags(achievement.keywords)" :key="kw" size="small" type="info" style="margin: 2px">
                        {{ kw }}
                      </el-tag>
                    </div>
                    <div class="achievement-links">
                      <el-link v-if="achievement.google_scholar_url" :href="achievement.google_scholar_url" target="_blank" type="primary" style="margin-right: 16px">
                        <el-icon><Link /></el-icon>
                        谷歌学术
                      </el-link>
                      <el-link v-if="achievement.link_url" :href="achievement.link_url" target="_blank" type="primary">
                        <el-icon><Link /></el-icon>
                        查看原文
                      </el-link>
                    </div>
                  </el-card>
                </el-timeline-item>
              </el-timeline>
            </div>
          </template>
          <el-empty v-else description="暂无研究成果" />
        </div>
      </el-tab-pane>

      <el-tab-pane label="在校人员" name="members">
        <div class="members-section">
          <div class="filter-bar">
            <el-select v-model="memberDegree" placeholder="全部学历" clearable @change="fetchMembers">
              <el-option label="博士" value="博士" />
              <el-option label="硕士" value="硕士" />
              <el-option label="本科生" value="本科" />
            </el-select>
            <el-select v-model="memberStatus" placeholder="全部状态" clearable @change="fetchMembers" style="margin-left: 16px">
              <el-option label="在校" value="active" />
              <el-option label="已毕业" value="graduated" />
              <el-option label="休学" value="suspended" />
            </el-select>
          </div>

          <el-row :gutter="20">
            <el-col :xs="24" :sm="12" :md="8" :lg="6" v-for="member in members" :key="member.id">
              <el-card class="member-card" shadow="hover">
                <div class="member-header">
                  <el-avatar :size="64" class="member-avatar">
                    <template v-if="member.avatar_url">
                      <img :src="member.avatar_url" :alt="member.name" />
                    </template>
                    <template v-else>
                      {{ member.name.charAt(0) }}
                    </template>
                  </el-avatar>
                </div>
                <div class="member-info">
                  <h3 class="member-name">{{ member.name }}</h3>
                  <div class="member-tags">
                    <el-tag size="small" type="primary" v-if="member.degree">{{ member.degree }}</el-tag>
                    <el-tag size="small" type="info" v-if="member.grade" style="margin-left: 4px">{{ member.grade }}</el-tag>
                    <el-tag 
                      size="small" 
                      :type="memberStatusType(member.status)" 
                      style="margin-left: 4px"
                    >
                      {{ memberStatusText(member.status) }}
                    </el-tag>
                  </div>
                </div>
                <div class="member-detail">
                  <div class="detail-item" v-if="member.student_id">
                    <label>学号：</label>
                    <span>{{ member.student_id }}</span>
                  </div>
                  <div class="detail-item" v-if="member.major">
                    <label>专业：</label>
                    <span>{{ member.major }}</span>
                  </div>
                  <div class="detail-item" v-if="member.advisor">
                    <label>导师：</label>
                    <span>{{ member.advisor }}</span>
                  </div>
                  <div class="detail-item" v-if="member.research_topic">
                    <label>研究方向：</label>
                    <span>{{ member.research_topic }}</span>
                  </div>
                  <div class="detail-item" v-if="member.email">
                    <label>邮箱：</label>
                    <span>{{ member.email }}</span>
                  </div>
                  <div class="detail-item" v-if="member.enrollment_date">
                    <label>入学时间：</label>
                    <span>{{ formatDate(member.enrollment_date) }}</span>
                  </div>
                </div>
              </el-card>
            </el-col>
          </el-row>
          <el-empty v-if="members.length === 0" description="暂无在校人员信息" />
        </div>
      </el-tab-pane>

      <el-tab-pane label="团建活动" name="activities">
        <div class="activities-section">
          <el-row :gutter="20">
            <el-col :xs="24" :sm="12" :md="8" v-for="activity in teamActivities" :key="activity.id">
              <el-card class="activity-card" shadow="hover">
                <div class="activity-images" v-if="activity.image_urls">
                  <div class="image-grid">
                    <div class="image-item" v-for="(img, idx) in parseImageUrls(activity.image_urls).slice(0, 4)" :key="idx">
                      <img :src="img" :alt="activity.title" />
                    </div>
                  </div>
                </div>
                <div class="activity-placeholder" v-else>
                  <el-icon :size="48"><Picture /></el-icon>
                </div>
                <div class="activity-content">
                  <h3 class="activity-title">{{ activity.title }}</h3>
                  <div class="activity-meta">
                    <span class="meta-item" v-if="activity.activity_date">
                      <el-icon><Calendar /></el-icon>
                      {{ formatDate(activity.activity_date) }}
                    </span>
                    <span class="meta-item" v-if="activity.location">
                      <el-icon><Location /></el-icon>
                      {{ activity.location }}
                    </span>
                  </div>
                  <div class="activity-desc" v-if="activity.description">
                    {{ activity.description }}
                  </div>
                  <div class="activity-participants" v-if="activity.participants">
                    <label>参与人员：</label>
                    <span>{{ activity.participants }}</span>
                  </div>
                </div>
              </el-card>
            </el-col>
          </el-row>
          <el-empty v-if="teamActivities.length === 0" description="暂无团建活动" />
        </div>
      </el-tab-pane>
    </el-tabs>

    <el-dialog v-model="teacherDialogVisible" title="教师详情" width="700px">
      <div v-if="selectedTeacher" class="teacher-detail-dialog">
        <div class="teacher-basic">
          <el-avatar :size="100" class="teacher-avatar-large">
            <template v-if="selectedTeacher.avatar_url">
              <img :src="selectedTeacher.avatar_url" :alt="selectedTeacher.name" />
            </template>
            <template v-else>
              {{ selectedTeacher.name.charAt(0) }}
            </template>
          </el-avatar>
          <div class="teacher-info-large">
            <h2>{{ selectedTeacher.name }}</h2>
            <p v-if="selectedTeacher.name_en">{{ selectedTeacher.name_en }}</p>
            <div class="teacher-tags-large">
              <el-tag v-if="selectedTeacher.title" type="primary">{{ selectedTeacher.title }}</el-tag>
              <el-tag v-if="selectedTeacher.position" type="info" style="margin-left: 8px">{{ selectedTeacher.position }}</el-tag>
            </div>
            <div class="teacher-contact" v-if="selectedTeacher.email || selectedTeacher.phone || selectedTeacher.office">
              <span v-if="selectedTeacher.email">
                <el-icon><Message /></el-icon>
                {{ selectedTeacher.email }}
              </span>
              <span v-if="selectedTeacher.phone" style="margin-left: 16px">
                <el-icon><Phone /></el-icon>
                {{ selectedTeacher.phone }}
              </span>
              <span v-if="selectedTeacher.office" style="margin-left: 16px">
                <el-icon><Location /></el-icon>
                {{ selectedTeacher.office }}
              </span>
            </div>
          </div>
        </div>
        
        <el-divider />
        
        <div class="teacher-sections">
          <div class="section" v-if="selectedTeacher.research_interests">
            <h4>研究兴趣</h4>
            <p>{{ selectedTeacher.research_interests }}</p>
          </div>
          <div class="section" v-if="selectedTeacher.education">
            <h4>教育背景</h4>
            <p v-html="formatText(selectedTeacher.education)"></p>
          </div>
          <div class="section" v-if="selectedTeacher.experience">
            <h4>工作经历</h4>
            <p v-html="formatText(selectedTeacher.experience)"></p>
          </div>
          <div class="section" v-if="selectedTeacher.publications">
            <h4>代表性论文</h4>
            <p v-html="formatText(selectedTeacher.publications)"></p>
          </div>
          <div class="section" v-if="selectedTeacher.projects">
            <h4>在研项目</h4>
            <p v-html="formatText(selectedTeacher.projects)"></p>
          </div>
          <div class="section" v-if="selectedTeacher.honors">
            <h4>荣誉获奖</h4>
            <p v-html="formatText(selectedTeacher.honors)"></p>
          </div>
          <div class="section" v-if="selectedTeacher.personal_website">
            <h4>个人主页</h4>
            <el-link :href="selectedTeacher.personal_website" target="_blank">
              <el-icon><Link /></el-icon>
              {{ selectedTeacher.personal_website }}
            </el-link>
          </div>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  OfficeBuilding, Location, Message, Phone, Document, Aim, Star, Clock, Cpu,
  MagicStick, User, Collection, Coin, Link, Picture, Calendar, Setting, DataAnalysis,
  DataLine, Connection, Tools, Monitor, VideoCamera, Microphone, Headset, ChatDotRound,
  FolderOpened, Box, Wallet, Goods, Sell, ShoppingCart, Platform, DataBoard, TrendCharts,
  Promotion, Medal, Trophy
} from '@element-plus/icons-vue'
import { useUserStore } from '../../stores'
import {
  labProfileApi, teacherApi, researchDirectionApi, researchAchievementApi,
  labMemberApi, teamActivityApi
} from '../../api'
import type {
  LabProfile, Teacher, ResearchDirection, ResearchAchievement, LabMember, TeamActivity
} from '../../types'

const router = useRouter()
const userStore = useUserStore()

const activeTab = ref('overview')
const currentProfile = ref<LabProfile | null>(null)
const teachers = ref<Teacher[]>([])
const researchDirections = ref<ResearchDirection[]>([])
const achievements = ref<ResearchAchievement[]>([])
const members = ref<LabMember[]>([])
const teamActivities = ref<TeamActivity[]>([])

const achievementType = ref<string>('')
const memberDegree = ref<string>('')
const memberStatus = ref<string>('')

const teacherDialogVisible = ref(false)
const selectedTeacher = ref<Teacher | null>(null)

const achievementTypeOrder = ['paper', 'patent', 'project', 'award', 'software', 'other']

const iconMap: Record<string, any> = {
  Picture, Document, DataLine, DataAnalysis, TrendCharts, DataBoard,
  Setting, Tools, Aim, Connection, Monitor, VideoCamera,
  Microphone, Headset, ChatDotRound, Collection, FolderOpened,
  Box, Coin, Wallet, Goods, Sell, ShoppingCart,
  Platform, Location, Calendar, OfficeBuilding,
  Promotion, Medal, Trophy, Star, MagicStick, User
}

const getIconComponent = (iconName: string) => {
  return iconMap[iconName] || MagicStick
}

const groupedAchievements = computed(() => {
  const groups: Record<string, ResearchAchievement[]> = {}
  
  achievements.value.forEach(a => {
    if (!groups[a.type]) {
      groups[a.type] = []
    }
    groups[a.type].push(a)
  })
  
  const sortedGroups: Record<string, ResearchAchievement[]> = {}
  achievementTypeOrder.forEach(type => {
    if (groups[type] && groups[type].length > 0) {
      sortedGroups[type] = groups[type]
    }
  })
  
  Object.keys(groups).forEach(type => {
    if (!achievementTypeOrder.includes(type)) {
      sortedGroups[type] = groups[type]
    }
  })
  
  return sortedGroups
})

const formatText = (text: string) => {
  return text.replace(/\n/g, '<br/>')
}

const formatDate = (dateStr: string | undefined) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN')
}

const splitTags = (str: string) => {
  if (!str) return []
  return str.split(/[,，;；\s]+/).filter(t => t.trim())
}

const parseImageUrls = (urls: string) => {
  if (!urls) return []
  return urls.split(/[,，\n]+/).filter(u => u.trim())
}

const getAchievementType = (type: string) => {
  const map: Record<string, string> = {
    paper: 'primary',
    patent: 'success',
    project: 'warning',
    award: 'danger',
    software: 'info',
    other: ''
  }
  return map[type] || ''
}

const getAchievementTypeName = (type: string) => {
  const map: Record<string, string> = {
    paper: '论文',
    patent: '专利',
    project: '项目',
    award: '获奖',
    software: '软件',
    other: '其他'
  }
  return map[type] || type
}

const memberStatusType = (status: string) => {
  const map: Record<string, string> = {
    active: 'success',
    graduated: 'info',
    suspended: 'warning'
  }
  return map[status] || 'info'
}

const memberStatusText = (status: string) => {
  const map: Record<string, string> = {
    active: '在校',
    graduated: '已毕业',
    suspended: '休学'
  }
  return map[status] || status
}

const showTeacherDetail = (teacher: Teacher) => {
  selectedTeacher.value = teacher
  teacherDialogVisible.value = true
}

const handleManage = () => {
  const routeMap: Record<string, string> = {
    overview: '/lab-profiles',
    teachers: '/teachers-manage',
    directions: '/research-directions-manage',
    achievements: '/research-achievements-manage',
    members: '/lab-members-manage',
    activities: '/team-activities-manage'
  }
  const targetRoute = routeMap[activeTab.value]
  if (targetRoute) {
    router.push(targetRoute)
  }
}

const fetchLabProfile = async () => {
  try {
    const response = await labProfileApi.getLabProfiles({ is_active: true })
    if (response.data && response.data.length > 0) {
      currentProfile.value = response.data[0]
    }
  } catch {
    currentProfile.value = null
  }
}

const fetchTeachers = async () => {
  try {
    const params: any = { is_active: true }
    const response = await teacherApi.getTeachers(params)
    teachers.value = response.data
  } catch {
    teachers.value = []
  }
}

const fetchResearchDirections = async () => {
  try {
    const params: any = { is_active: true }
    const response = await researchDirectionApi.getResearchDirections(params)
    researchDirections.value = response.data
  } catch {
    researchDirections.value = []
  }
}

const fetchAchievements = async () => {
  try {
    const params: any = { is_active: true }
    const response = await researchAchievementApi.getAchievements(params)
    achievements.value = response.data
  } catch {
    achievements.value = []
  }
}

const fetchMembers = async () => {
  try {
    const params: any = {}
    if (memberDegree.value) {
      params.degree = memberDegree.value
    }
    if (memberStatus.value) {
      params.status = memberStatus.value
    }
    const response = await labMemberApi.getLabMembers(params)
    members.value = response.data
  } catch {
    members.value = []
  }
}

const fetchTeamActivities = async () => {
  try {
    const params: any = { is_active: true }
    const response = await teamActivityApi.getTeamActivities(params)
    teamActivities.value = response.data
  } catch {
    teamActivities.value = []
  }
}

const fetchAllData = () => {
  fetchLabProfile().then(() => {
    fetchTeachers()
    fetchResearchDirections()
    fetchAchievements()
    fetchMembers()
    fetchTeamActivities()
  })
}

onMounted(() => {
  fetchAllData()
})
</script>

<style scoped>
.lab-intro-container {
  max-width: 1400px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.page-title {
  margin: 0;
  font-size: 24px;
  color: #303133;
}

.intro-tabs {
  background: #fff;
  border-radius: 12px;
  padding: 0 20px;
}

.intro-tabs :deep(.el-tabs__header) {
  margin-bottom: 20px;
}

.intro-tabs :deep(.el-tabs__nav-wrap::after) {
  display: none;
}

.profile-card {
  border-radius: 12px;
  border: none;
}

.card-header {
  display: flex;
  align-items: center;
}

.lab-basic-info {
  display: flex;
  align-items: center;
  gap: 24px;
}

.lab-logo {
  width: 100px;
  height: 100px;
  border-radius: 12px;
  overflow: hidden;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
}

.lab-logo img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.lab-logo-placeholder {
  width: 100px;
  height: 100px;
  border-radius: 12px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
}

.lab-info-text {
  flex: 1;
}

.lab-name {
  margin: 0 0 8px 0;
  font-size: 28px;
  font-weight: 600;
  color: #303133;
}

.lab-name-en {
  margin: 0 0 12px 0;
  font-size: 14px;
  color: #909399;
}

.lab-tags {
  display: flex;
  gap: 12px;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 16px;
  margin-bottom: 24px;
  padding-bottom: 24px;
  border-bottom: 1px solid #ebeef5;
}

.info-item {
  display: flex;
  align-items: center;
  gap: 12px;
}

.info-icon {
  width: 40px;
  height: 40px;
  border-radius: 8px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
}

.info-detail {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.info-detail label {
  font-size: 12px;
  color: #909399;
}

.info-detail span {
  font-size: 14px;
  color: #303133;
}

.section {
  margin-bottom: 24px;
}

.section-title {
  margin: 0 0 12px 0;
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  display: flex;
  align-items: center;
  gap: 8px;
}

.section-content {
  font-size: 14px;
  line-height: 1.8;
  color: #606266;
}

.teachers-section,
.directions-section,
.members-section,
.activities-section {
  padding: 10px 0;
}

.filter-bar {
  margin-bottom: 20px;
}

.teacher-card,
.direction-card,
.member-card,
.activity-card {
  border-radius: 12px;
  border: none;
  transition: all 0.3s;
  margin-bottom: 20px;
}

.teacher-card:hover,
.direction-card:hover,
.member-card:hover,
.activity-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
}

.teacher-header,
.member-header {
  display: flex;
  justify-content: center;
  margin-bottom: 16px;
}

.teacher-avatar,
.member-avatar {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  font-size: 28px;
}

.teacher-info,
.member-info {
  text-align: center;
  margin-bottom: 16px;
}

.teacher-name,
.member-name {
  margin: 0 0 8px 0;
  font-size: 18px;
  font-weight: 600;
  color: #303133;
}

.teacher-name-en {
  margin: 0 0 12px 0;
  font-size: 12px;
  color: #909399;
}

.teacher-detail,
.member-detail {
  padding-top: 12px;
  border-top: 1px solid #ebeef5;
}

.detail-item {
  font-size: 13px;
  color: #606266;
  margin-bottom: 8px;
  display: flex;
  align-items: center;
  gap: 6px;
}

.detail-item label {
  color: #909399;
}

.direction-card {
  text-align: center;
  padding: 20px;
}

.direction-icon {
  width: 80px;
  height: 80px;
  margin: 0 auto 16px;
  border-radius: 16px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
}

.direction-name {
  margin: 0 0 8px 0;
  font-size: 18px;
  font-weight: 600;
  color: #303133;
}

.direction-name-en {
  margin: 0 0 12px 0;
  font-size: 12px;
  color: #909399;
}

.direction-desc {
  font-size: 13px;
  color: #606266;
  line-height: 1.6;
  margin-bottom: 12px;
}

.direction-tags {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 4px;
}

.achievement-card {
  border-radius: 8px;
  border: none;
}

.achievement-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 12px;
}

.achievement-title {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  flex: 1;
  margin-right: 16px;
}

.achievement-authors,
.achievement-publication,
.achievement-citations,
.achievement-patent,
.achievement-project {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: #606266;
  margin-bottom: 8px;
}

.achievement-citations strong {
  color: #409eff;
}

.achievement-publication .detail {
  color: #909399;
}

.achievement-abstract {
  font-size: 13px;
  color: #606266;
  line-height: 1.6;
  margin-bottom: 12px;
}

.achievement-abstract label {
  color: #909399;
}

.achievement-keywords {
  margin-bottom: 12px;
}

.achievement-links {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid #ebeef5;
}

.member-tags {
  display: flex;
  justify-content: center;
  flex-wrap: wrap;
  gap: 4px;
}

.activity-images {
  margin-bottom: 16px;
}

.image-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 4px;
  border-radius: 8px;
  overflow: hidden;
}

.image-item {
  aspect-ratio: 1;
  overflow: hidden;
}

.image-item img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s;
}

.image-item:hover img {
  transform: scale(1.05);
}

.activity-placeholder {
  height: 160px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f5f7fa;
  border-radius: 8px;
  margin-bottom: 16px;
  color: #c0c4cc;
}

.activity-content {
  padding: 0 8px;
}

.activity-title {
  margin: 0 0 12px 0;
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.activity-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  margin-bottom: 12px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 13px;
  color: #909399;
}

.activity-desc {
  font-size: 13px;
  color: #606266;
  line-height: 1.6;
  margin-bottom: 12px;
}

.activity-participants {
  font-size: 13px;
  color: #606266;
}

.activity-participants label {
  color: #909399;
}

.teacher-detail-dialog {
  padding: 10px;
}

.teacher-basic {
  display: flex;
  gap: 24px;
  align-items: center;
}

.teacher-avatar-large {
  width: 100px;
  height: 100px;
  font-size: 36px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.teacher-info-large {
  flex: 1;
}

.teacher-info-large h2 {
  margin: 0 0 8px 0;
  font-size: 24px;
  color: #303133;
}

.teacher-info-large p {
  margin: 0 0 12px 0;
  font-size: 14px;
  color: #909399;
}

.teacher-tags-large {
  margin-bottom: 12px;
}

.teacher-contact {
  display: flex;
  flex-wrap: wrap;
  font-size: 13px;
  color: #606266;
}

.teacher-contact span {
  display: flex;
  align-items: center;
  gap: 4px;
}

.teacher-sections {
  margin-top: 10px;
}

.teacher-sections .section {
  margin-bottom: 20px;
}

.teacher-sections .section h4 {
  margin: 0 0 10px 0;
  font-size: 15px;
  font-weight: 600;
  color: #303133;
}

.teacher-sections .section p {
  margin: 0;
  font-size: 14px;
  line-height: 1.8;
  color: #606266;
}
</style>
