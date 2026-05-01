export interface User {
  id: number
  username: string
  name: string
  email?: string
  phone?: string
  role: string
  student_id?: string
  major?: string
  grade?: string
  advisor?: string
  is_active: boolean
  created_at: string
  updated_at?: string
}

export interface Laboratory {
  id: number
  name: string
  code: string
  location?: string
  capacity: number
  manager?: string
  description?: string
  status: string
  created_at: string
  updated_at?: string
}

export interface Device {
  id: number
  name: string
  code: string
  type?: string
  model?: string
  brand?: string
  serial_number?: string
  purchase_date?: string
  price?: number
  status: string
  location?: string
  description?: string
  maintenance_cycle: number
  last_maintenance?: string
  laboratory_id?: number
  user_id?: number
  created_at: string
  updated_at?: string
  laboratory?: Laboratory
  user?: User
}

export interface Reservation {
  id: number
  title: string
  purpose?: string
  start_time: string
  end_time: string
  status: string
  remarks?: string
  user_id: number
  laboratory_id?: number
  device_id?: number
  created_at: string
  updated_at?: string
  user?: User
  laboratory?: Laboratory
  device?: Device
}

export interface Experiment {
  id: number
  title: string
  content?: string
  purpose?: string
  hypothesis?: string
  procedure?: string
  result?: string
  conclusion?: string
  status: string
  start_date?: string
  end_date?: string
  user_id: number
  laboratory_id?: number
  created_at: string
  updated_at?: string
  user?: User
  laboratory?: Laboratory
}

export interface WorkStation {
  id: number
  code: string
  name: string
  location?: string
  row?: number
  col?: number
  status: string
  description?: string
  current_user_id?: number
  is_active: boolean
  created_at: string
  updated_at?: string
  current_user?: User
  bound_user?: User
}

export interface Attendance {
  id: number
  check_in_time: string
  check_out_time?: string
  duration?: number
  date: string
  user_id: number
  workstation_id?: number
  created_at: string
  updated_at?: string
  user?: User
  workstation?: WorkStation
}

export interface DailyAttendanceStats {
  date: string
  total_users: number
  checked_in: number
  checked_out: number
  avg_duration: number
  total_duration: number
}

export interface UserAttendanceStats {
  user_id: number
  user_name: string
  total_days: number
  total_duration: number
  avg_duration: number
  late_days: number
  early_leave_days: number
}

export interface WorkStationUsageStats {
  workstation_id: number
  workstation_code: string
  workstation_name: string
  total_uses: number
  total_duration: number
  avg_duration: number
  current_user?: string
}

export interface Maintenance {
  id: number
  title: string
  description?: string
  type: string
  status: string
  scheduled_date?: string
  completed_date?: string
  cost?: number
  remarks?: string
  device_id: number
  created_at: string
  updated_at?: string
  device?: Device
}

export interface Notification {
  id: number
  title: string
  content?: string
  type: string
  source: string
  is_read: boolean
  priority: number
  expires_at?: string
  user_id?: number
  created_by?: number
  created_at: string
  updated_at?: string
}

export interface ConferenceDDL {
  id: number
  notification_id: number
  conference_name: string
  conference_name_en?: string
  level: string
  deadline_date: string
  notification_date?: string
  conference_date?: string
  location?: string
  link_url?: string
  description?: string
  keywords?: string
  source_url?: string
  source_name?: string
  last_updated?: string
  is_expired: boolean
  created_at: string
  updated_at?: string
}

export interface NotificationWithConferenceDDL extends Notification {
  conference_ddl?: ConferenceDDL
}

export interface NotificationTypeOption {
  value: string
  label: string
}

export interface NotificationSourceOption {
  value: string
  label: string
}

export interface NotificationTypesResponse {
  types: NotificationTypeOption[]
  sources: NotificationSourceOption[]
}

export interface ConferenceDDLCreate {
  notification_id: number
  conference_name: string
  conference_name_en?: string
  level?: string
  deadline_date: string
  notification_date?: string
  conference_date?: string
  location?: string
  link_url?: string
  description?: string
  keywords?: string
  source_url?: string
  source_name?: string
}

export interface DashboardStats {
  total_users: number
  total_laboratories: number
  total_devices: number
  total_experiments: number
  today_attendances: number
  pending_reservations: number
  active_devices: number
  maintenance_devices: number
}

export interface Token {
  access_token: string
  token_type: string
  user: User
}

export interface LoginForm {
  username: string
  password: string
}

export interface LabProfile {
  id: number
  name: string
  name_en?: string
  code: string
  logo_url?: string
  location?: string
  building?: string
  room?: string
  established_year?: number
  director?: string
  director_title?: string
  contact_email?: string
  contact_phone?: string
  introduction?: string
  mission?: string
  vision?: string
  history?: string
  facilities?: string
  achievements_overview?: string
  is_active: boolean
  sort_order: number
  created_at: string
  updated_at?: string
  teachers?: Teacher[]
  research_directions?: ResearchDirection[]
  achievements?: ResearchAchievement[]
  members?: LabMember[]
  team_activities?: TeamActivity[]
}

export interface Teacher {
  id: number
  name: string
  name_en?: string
  avatar_url?: string
  title?: string
  position?: string
  email?: string
  phone?: string
  office?: string
  research_interests?: string
  education?: string
  experience?: string
  publications?: string
  projects?: string
  honors?: string
  personal_website?: string
  lab_profile_id?: number
  sort_order: number
  is_active: boolean
  created_at: string
  updated_at?: string
}

export interface ResearchDirection {
  id: number
  name: string
  name_en?: string
  description?: string
  icon?: string
  key_technologies?: string
  applications?: string
  lab_profile_id?: number
  sort_order: number
  is_active: boolean
  created_at: string
  updated_at?: string
}

export interface ResearchAchievement {
  id: number
  title: string
  type: string
  authors?: string
  publication?: string
  publication_date?: string
  journal?: string
  volume?: string
  issue?: string
  pages?: string
  doi?: string
  patent_number?: string
  project_number?: string
  funding_amount?: number
  funding_source?: string
  abstract?: string
  keywords?: string
  link_url?: string
  google_scholar_url?: string
  citations?: number
  image_url?: string
  lab_profile_id?: number
  sort_order: number
  is_active: boolean
  created_at: string
  updated_at?: string
}

export interface LabMember {
  id: number
  user_id?: number
  name: string
  student_id?: string
  avatar_url?: string
  degree?: string
  grade?: string
  major?: string
  advisor?: string
  advisor_id?: number
  research_topic?: string
  bio?: string
  email?: string
  phone?: string
  enrollment_date?: string
  graduation_date?: string
  status: string
  lab_profile_id?: number
  sort_order: number
  created_at: string
  updated_at?: string
}

export interface TeamActivity {
  id: number
  title: string
  description?: string
  activity_date?: string
  location?: string
  participants?: string
  image_urls?: string
  lab_profile_id?: number
  sort_order: number
  is_active: boolean
  created_at: string
  updated_at?: string
}

export interface Server {
  id: number
  name: string
  code: string
  hostname?: string
  ip_address?: string
  ssh_port: number
  ssh_user?: string
  ssh_password?: string
  ssh_key_path?: string
  location?: string
  rack?: string
  model?: string
  brand?: string
  purchase_date?: string
  warranty_expiry?: string
  description?: string
  status: string
  is_monitored: boolean
  last_checked_at?: string
  created_at: string
  updated_at?: string
  resources?: ServerResource
}

export interface ServerResource {
  id: number
  server_id: number
  total_cpu_cores: number
  used_cpu_cores: number
  total_cpu_sockets: number
  cpu_model?: string
  cpu_frequency?: string
  total_memory_gb: number
  used_memory_gb: number
  total_storage_tb: number
  used_storage_tb: number
  storage_type?: string
  total_gpus: number
  used_gpus: number
  gpu_model?: string
  gpu_memory_gb: number
  network_bandwidth_gbps: number
  power_consumption_watts?: number
  cpu_usage_percent: number
  memory_usage_percent: number
  gpu_usage_percent: number
  disk_usage_percent: number
  uptime_seconds: number
  load_average?: string
  last_updated?: string
  created_at: string
  updated_at?: string
}

export interface ComputeTask {
  id: number
  name: string
  task_id?: string
  description?: string
  user_id: number
  server_id?: number
  priority: number
  required_cpu_cores: number
  required_memory_gb: number
  required_gpus: number
  required_storage_gpu_memory_gb: number
  estimated_duration_hours?: number
  workspace_path?: string
  script_path?: string
  command?: string
  environment?: string
  container_image?: string
  output_path?: string
  log_path?: string
  status: string
  progress: number
  queue_position?: number
  pid?: number
  submit_time?: string
  start_time?: string
  end_time?: string
  actual_duration_seconds?: number
  exit_code?: number
  error_message?: string
  result_summary?: string
  allocated_cpu_cores: number
  allocated_memory_gb: number
  allocated_gpus: number
  peak_cpu_usage_percent?: number
  peak_memory_usage_gb?: number
  gpu_usage?: string
  is_public: boolean
  parent_task_id?: number
  created_at: string
  updated_at?: string
  user?: User
  server?: Server
}

export interface UsageRecord {
  id: number
  server_id: number
  user_id?: number
  task_id?: number
  record_date: string
  cpu_usage_hours: number
  gpu_usage_hours: number
  memory_usage_gb_hours: number
  storage_usage_tb_hours: number
  network_upload_gb: number
  network_download_gb: number
  peak_cpu_percent?: number
  peak_memory_percent?: number
  peak_gpu_percent?: number
  cost_estimate?: number
  created_at: string
  updated_at?: string
  server?: Server
  user?: User
  task?: ComputeTask
}

export interface UsageStats {
  total_cpu_hours: number
  total_gpu_hours: number
  total_memory_gb_hours: number
  total_storage_tb_hours: number
  total_upload_gb: number
  total_download_gb: number
  total_records: number
  avg_cpu_percent: number
  avg_memory_percent: number
  avg_gpu_percent: number
}

export type FinanceRecordType = 'income' | 'expense'

export interface FinanceCategory {
  id: number
  name: string
  code: string
  type: FinanceRecordType
  description?: string
  parent_id?: number
  sort_order: number
  is_active: boolean
  created_at: string
  updated_at?: string
  parent?: FinanceCategory
  children: FinanceCategory[]
}

export interface FinanceCategoryCreate {
  name: string
  code: string
  type: FinanceRecordType
  description?: string
  parent_id?: number
  sort_order?: number
  is_active?: boolean
}

export interface FinanceCategoryUpdate {
  name?: string
  code?: string
  type?: FinanceRecordType
  description?: string
  parent_id?: number
  sort_order?: number
  is_active?: boolean
}

export interface FinanceRecord {
  id: number
  record_no: string
  type: FinanceRecordType
  amount: number
  balance: number
  category_id: number
  date: string
  description?: string
  operator?: string
  payment_method?: string
  invoice_no?: string
  remark?: string
  is_approved: boolean
  approved_by?: number
  approved_at?: string
  user_id: number
  laboratory_id?: number
  created_at: string
  updated_at?: string
  category?: FinanceCategory
  user?: User
  approved_user?: User
  laboratory?: Laboratory
}

export interface FinanceRecordCreate {
  type: FinanceRecordType
  amount: number
  category_id: number
  date: string
  description?: string
  operator?: string
  payment_method?: string
  invoice_no?: string
  remark?: string
  laboratory_id?: number
}

export interface FinanceRecordUpdate {
  type?: FinanceRecordType
  amount?: number
  category_id?: number
  date?: string
  description?: string
  operator?: string
  payment_method?: string
  invoice_no?: string
  remark?: string
  is_approved?: boolean
  laboratory_id?: number
}

export interface FinanceOperationLog {
  id: number
  record_id?: number
  action: string
  action_details?: string
  old_value?: string
  new_value?: string
  user_id: number
  user_name?: string
  user_role?: string
  ip_address?: string
  user_agent?: string
  created_at: string
  user?: User
  record?: FinanceRecord
}

export interface FinanceStats {
  total_income: number
  total_expense: number
  net_balance: number
  total_records: number
  income_count: number
  expense_count: number
}

export interface FinanceCategoryStats {
  category_id: number
  category_name: string
  category_code: string
  type: FinanceRecordType
  total_amount: number
  record_count: number
}

export interface FinanceMonthlyStats {
  month: string
  total_income: number
  total_expense: number
  net_balance: number
  record_count: number
}

export interface FinanceDailyStats {
  date: string
  total_income: number
  total_expense: number
  net_balance: number
  record_count: number
}

export type PaperType = 'thesis' | 'paper'

export type PaperStatus = 'draft' | 'submitted' | 'published' | 'rejected'

export interface PaperFile {
  id: number
  paper_id: number
  filename: string
  file_path: string
  file_size: number
  file_type?: string
  description?: string
  uploaded_by: number
  is_active: boolean
  created_at: string
  updated_at?: string
}

export interface Paper {
  id: number
  title: string
  authors?: string
  paper_type: PaperType
  abstract?: string
  keywords?: string
  publication?: string
  publication_date?: string
  journal?: string
  volume?: string
  issue?: string
  pages?: string
  doi?: string
  student_id?: number
  advisor_id?: number
  lab_profile_id?: number
  status: PaperStatus
  is_active: boolean
  created_by: number
  created_at: string
  updated_at?: string
  files?: PaperFile[]
  student?: User
  advisor?: User
  creator?: User
}

export interface PaperCreate {
  title: string
  authors?: string
  paper_type?: PaperType
  abstract?: string
  keywords?: string
  publication?: string
  publication_date?: string
  journal?: string
  volume?: string
  issue?: string
  pages?: string
  doi?: string
  student_id?: number
  advisor_id?: number
  lab_profile_id?: number
  status?: PaperStatus
}

export interface PaperUpdate {
  title?: string
  authors?: string
  paper_type?: PaperType
  abstract?: string
  keywords?: string
  publication?: string
  publication_date?: string
  journal?: string
  volume?: string
  issue?: string
  pages?: string
  doi?: string
  student_id?: number
  advisor_id?: number
  lab_profile_id?: number
  status?: PaperStatus
  is_active?: boolean
}

export interface PaperStats {
  total_papers: number
  thesis_count: number
  paper_count: number
  draft_count: number
  submitted_count: number
  published_count: number
}