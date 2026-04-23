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

export interface Attendance {
  id: number
  check_in_time: string
  check_out_time?: string
  duration?: number
  date: string
  user_id: number
  created_at: string
  updated_at?: string
  user?: User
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
  is_read: boolean
  user_id?: number
  created_at: string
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