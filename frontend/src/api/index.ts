import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 5000
})

export interface Item {
  id: number
  name: string
  description?: string
  created_at: string
  updated_at?: string
}

export interface ItemCreate {
  name: string
  description?: string
}

export interface ItemUpdate {
  name?: string
  description?: string
}

export const itemApi = {
  getItems: (skip = 0, limit = 100) => 
    api.get<Item[]>(`/items/?skip=${skip}&limit=${limit}`),
  
  getItem: (id: number) => 
    api.get<Item>(`/items/${id}`),
  
  createItem: (data: ItemCreate) => 
    api.post<Item>('/items/', data),
  
  updateItem: (id: number, data: ItemUpdate) => 
    api.put<Item>(`/items/${id}`, data),
  
  deleteItem: (id: number) => 
    api.delete(`/items/${id}`)
}

export default api